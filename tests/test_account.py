"""Sign-in, token renewal and notifications against a mock DSnakes server that
follows games.dsnakes.com's backend/routes/auth.js and notifications.js."""
import http.server
import json
import os
import stat
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

ROOTFS = Path(__file__).parent.parent / "settings/rootfs"
sys.path.insert(0, str(ROOTFS / "usr/lib/dsnakesos"))


class Server(http.server.BaseHTTPRequestHandler):
    refresh, access, count, twofa, down, items = set(), set(), 0, False, False, []

    def log_message(self, *a):
        pass

    def reply(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def tokens(self):
        S = Server
        S.count += 1
        a, r = f"access{S.count}", f"refresh{S.count}"
        S.access = {a}
        S.refresh.add(r)
        self.reply(200, {"accessToken": a, "refreshToken": r, "user": {"id": 1}})

    def do_POST(self):
        S = Server
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if S.down:
            return self.reply(500, {"error": "Token refresh failed"})
        if self.path == "/auth/login":
            if body["password"] != "right":
                return self.reply(401, {"error": "Invalid credentials"})
            if S.twofa:
                return self.reply(200, {"twoFactorRequired": True, "methods": ["totp"], "pendingToken": "p"})
            return self.tokens()
        if self.path == "/auth/2fa/verify":
            return self.tokens() if body == {"pendingToken": "p", "code": "123456"} else \
                self.reply(401, {"error": "Invalid or expired code"})
        if self.path == "/auth/refresh":
            if body["refreshToken"] not in S.refresh:
                return self.reply(401, {"error": "Invalid or expired refresh token"})
            S.refresh.discard(body["refreshToken"])  # single use, like the real one
            return self.tokens()
        if self.path == "/auth/logout":
            S.refresh.discard(body["refreshToken"])
            return self.reply(200, {"ok": True})
        return self.reply(404, {})

    def do_GET(self):
        if self.headers.get("Authorization", "").removeprefix("Bearer ") not in Server.access:
            return self.reply(401, {"error": "Unauthorized"})
        return self.reply(200, {"notifications": Server.items, "unreadCount": 0})


def fake(directory, name, script):
    path = Path(directory) / name
    path.write_text("#!/bin/bash\n" + script)
    path.chmod(0o755)


class AccountTest(unittest.TestCase):
    def setUp(self):
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Server)
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        Server.refresh, Server.access, Server.count, Server.twofa, Server.down, Server.items = set(), set(), 0, False, False, []
        self.tmp = tempfile.TemporaryDirectory()
        t = self.tmp.name
        (Path(t) / "bin").mkdir()
        fake(f"{t}/bin", "secret-tool", f'case $1 in store) cat > {t}/secret;; clear) rm -f {t}/secret;; lookup) cat {t}/secret 2>/dev/null;; esac')
        fake(f"{t}/bin", "notify-send", f'printf "%s\\n" "$*" >> {t}/shown; case "$*" in *action*) echo default;; esac')
        fake(f"{t}/bin", "xdg-open", f'echo "$1" >> {t}/opened')
        self.env = {"PATH": f"{t}/bin:{os.environ['PATH']}", "HOME": t, "XDG_RUNTIME_DIR": f"{t}/run",
                    "XDG_CONFIG_HOME": f"{t}/config", "XDG_STATE_HOME": f"{t}/state",
                    "DSNAKES_API": f"http://127.0.0.1:{self.httpd.server_port}"}
        (Path(t) / "run").mkdir()
        self.saved = dict(os.environ)
        os.environ.update(self.env)
        sys.modules.pop("dsnakes_account", None)
        import dsnakes_account
        self.a = dsnakes_account

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self.saved)
        self.httpd.shutdown()
        self.httpd.server_close()
        self.tmp.cleanup()

    def read(self, name):
        p = Path(self.tmp.name) / name
        return p.read_text() if p.exists() else ""

    def sync(self):
        script = (ROOTFS / "usr/bin/dsnakesos-notify-sync").read_text().replace("/usr/lib/dsnakesos", str(ROOTFS / "usr/lib/dsnakesos"))
        subprocess.run([sys.executable, "-c", script], check=True, env=dict(os.environ))

    def test_login_keeps_no_password_and_private_files(self):
        self.assertIsNone(self.a.login("a@b.c", "right"))
        self.assertEqual(self.read("secret"), "refresh1")
        self.assertEqual(stat.S_IMODE(os.stat(f"{self.tmp.name}/run/dsnakes-access").st_mode), 0o600)
        for p in Path(self.tmp.name).rglob("*"):
            if p.is_file() and "bin" not in p.parts:
                self.assertNotIn("right", p.read_text())

    def test_wrong_password_shows_server_message(self):
        with self.assertRaisesRegex(self.a.ApiError, "Invalid credentials"):
            self.a.login("a@b.c", "nope")

    def test_two_factor(self):
        Server.twofa = True
        challenge = self.a.login("a@b.c", "right")
        with self.assertRaisesRegex(self.a.ApiError, "Invalid or expired code"):
            self.a.verify(challenge, "000000")
        self.a.verify(challenge, "123456")
        self.assertEqual(self.a.access_token(), "access1")

    def test_expired_access_token_is_renewed(self):
        self.a.login("a@b.c", "right")
        Server.access = set()
        self.assertIn("notifications", self.a.get("/notifications"))
        self.assertEqual(self.read("secret"), "refresh2")

    def test_parallel_renewals_do_not_break_the_session(self):
        self.a.login("a@b.c", "right")
        threads = [threading.Thread(target=self.a.access_token, args=(True,)) for _ in range(6)]
        [t.start() for t in threads]
        [t.join() for t in threads]
        self.assertIn(self.read("secret"), Server.refresh)

    def test_server_trouble_keeps_you_signed_in_but_revocation_does_not(self):
        self.a.login("a@b.c", "right")
        Server.down = True
        with self.assertRaises(self.a.ApiError):
            self.a.access_token(True)
        self.assertEqual(self.read("secret"), "refresh1")
        Server.down, Server.refresh = False, set()
        with self.assertRaises(self.a.SignedOut):
            self.a.access_token(True)
        self.assertEqual(self.read("secret"), "")

    def test_logout(self):
        self.a.login("a@b.c", "right")
        self.a.logout()
        self.assertEqual((Server.refresh, self.read("secret")), (set(), ""))

    def test_notifications(self):
        def item(i, **k):
            return {"id": i, "title": f"T{i}", "body": "b", "url": "https://social.dsnakes.com/p", "is_read": 0, **k}
        self.sync()  # signed out: nothing happens
        self.a.login("a@b.c", "right")
        Server.items = [item(1)]
        self.sync()
        self.assertEqual(self.read("shown"), "", "old notifications must not be replayed")
        Server.items = [item(4, url="https://evil.example/"), item(3, is_read=1), item(2, title="-x"), item(1)]
        self.sync()
        self.assertEqual(len(self.read("shown").splitlines()), 2)
        self.assertEqual(self.read("opened").split(), ["https://social.dsnakes.com/p"])
        self.sync()
        self.assertEqual(len(self.read("shown").splitlines()), 2, "each one is shown once")
        Server.items = [item(i) for i in range(20, 10, -1)]
        self.sync()
        self.assertIn("10 new notifications", self.read("shown"))


if __name__ == "__main__":
    unittest.main()
