#!/usr/bin/env python3
"""Friends, sharing, profile and look sync against a stand-in for the DSnakes
servers that answers like games' and social's own routes.   test-network.py [SCREENSHOT_DIR]"""
import http.server
import importlib.machinery
import importlib.util
import json
import os
import sys
import tempfile
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")
from PySide6.QtCore import QEventLoop, QPoint, QPointF, Qt, QTimer, QUrl  # noqa: E402
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPalette  # noqa: E402
from PySide6.QtQml import QQmlApplicationEngine  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

ROOTFS = Path(__file__).parent.parent / "settings/rootfs"
CONTROL = ROOTFS / "usr/share/dsnakesos/control"
tmp = Path(tempfile.mkdtemp())
for name, body in {"secret-tool": f'case $1 in lookup) cat {tmp}/secret 2>/dev/null;; store) cat > {tmp}/secret;; clear) rm -f {tmp}/secret;; esac',
                   "xdg-open": f'echo "open $*" >> {tmp}/log', "dsnakesos-look": f'echo "look $*" >> {tmp}/log', "dsnakesos-account": f'echo account >> {tmp}/log',
                   "dsnakesos-hello": f'echo "hello $*" >> {tmp}/log', "xdg-mime": f'cat {tmp}/handler 2>/dev/null',
                   "busctl": f"""case "$*" in *readConfig*) printf '{{"type":"s","data":["[\\\\"preferred://browser\\\\",\\\\"applications:dsnakes-games.desktop\\\\"]"]}}';; *) echo "plasma ${{@: -1}}" >> {tmp}/log; echo '{{"data":[""]}}';; esac"""}.items():
    (tmp / name).write_text("#!/bin/bash\n" + body + "\n")
    (tmp / name).chmod(0o755)
os.environ.update(PATH=f"{tmp}:{os.environ['PATH']}", XDG_CONFIG_HOME=str(tmp / "config"), XDG_CACHE_HOME=str(tmp / "cache"), XDG_RUNTIME_DIR=str(tmp),
                  DSNAKESOS_CONTROL=str(CONTROL), QT_QUICK_CONTROLS_STYLE="Basic")


FACE = bytes.fromhex("89504e470d0a1a0a0000000d4948445200000001000000010802000000907753de0000000c49444154789c63d0df1a0a000250013a318a06420000000049454e44ae426082")  # one green dot


class S:
    said = [{"id": 1, "sender_uuid": "u-friend", "sender_name": "Robin", "body": "Game tonight?", "media_url": None, "deleted": False, "type": "text"},
            {"id": 2, "sender_uuid": "u-me", "sender_name": "Me", "body": "Yes! Eight o'clock, I'll be on TeamSpeak a bit earlier", "deleted": False, "type": "text"},
            {"id": 3, "sender_uuid": "u-friend", "sender_name": "Robin", "body": None, "media_url": "/uploads/chat/x.png", "deleted": False, "type": "text",
             "reactions": [{"reaction": "love", "uuids": ["u-friend", "u-me"], "names": ["Robin", "Me"]}, {"reaction": "../evil", "uuids": ["u-friend"], "names": ["Robin"]}]},
            {"id": 4, "sender_uuid": "u-friend", "sender_name": "Robin", "body": None, "media_url": "/uploads/voice/ab-1.m4a", "media_seconds": 7, "deleted": False, "type": "text"},
            {"id": 5, "sender_uuid": "u-friend", "sender_name": "Robin", "body": None, "media_url": "https://evil.example/uploads/chat/x.png", "deleted": False, "type": "text"}]
    face, agents = "https://evil.example/a.png", []
    read, posts, uploads, asks, look, version, has_sync, wall, first_day = 0, [], [], [{"id": 5, "uuid": "u5", "username": "sam", "display_name": "Sam", "avatar_url": None}], None, 0, True, False, False


class Server(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def reply(self, body, code=200):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def handle_any(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        site, _, path = self.path.lstrip("/").partition("/api/v1")
        S.agents.append((path or site, self.headers.get("User-Agent")))
        if self.path == "/away.png":
            self.send_response(302)
            self.send_header("Location", "/face.png")
            return self.end_headers()
        if self.path == "/uploads/chat/x.png":
            return self.reply(FACE)
        if self.path == "/uploads/voice/ab-1.m4a" and "VOICE" in os.environ:
            return self.reply(Path(os.environ["VOICE"]).read_bytes())
        if self.path in ("/face.png", "/page.png"):
            return self.reply(FACE if "face" in self.path else b"<html>")
        if S.wall:
            return self.reply(b"<html>Just a moment...</html>", 403)
        if path == "/auth/refresh":
            return self.reply({"accessToken": "good", "refreshToken": "r2"})
        if self.headers.get("Authorization") != "Bearer good":
            return self.reply({"error": "Unauthorized"}, 401)
        body = json.loads(raw) if raw and "json" in self.headers.get("Content-Type", "") else {}
        route = (self.command, site, path)
        if route == ("GET", "games", "/auth/me"):
            return self.reply({"id": "u-me", "username": "kenionek", "displayName": "Kenionek", "avatarUrl": S.face, "totalXp": 12840, "level": 9})
        if route == ("GET", "social", "/chats"):
            return self.reply({"chats": [{"id": 8, "is_group": 0, "name": None, "last_message": "Game tonight?", "unread_count": 2, "is_request": False, "other": {"uuid": "u-friend", "username": "robin", "display_name": "Robin", "avatar_url": None}},
                                         {"id": 9, "is_group": 1, "name": "Minecraft evening", "photo_url": None, "last_message": None, "last_media": "voice", "muted": True, "unread_count": 3, "is_request": False},
                                         {"id": 10, "is_group": 0, "name": None, "last_message": "hi", "unread_count": 1, "is_request": True, "other": {"display_name": "A stranger", "username": "x"}}]})
        if route == ("GET", "social", "/chats/8/messages"):
            return self.reply({"messages": S.said, "hasMore": False})
        if route == ("POST", "social", "/chats/8/messages"):
            S.said = [*S.said, {"id": len(S.said) + 1, "sender_uuid": "u-me", "sender_name": "Me", "body": body["body"], "deleted": False, "type": "text"}]
            return self.reply({"id": len(S.said)}, 201)
        if route == ("PUT", "social", "/chats/8/messages/1/reaction"):
            S.said[0]["reactions"] = [{"reaction": body["reaction"], "uuids": ["u-me"], "names": ["Me"]}] if body["reaction"] else []
            return self.reply({"reactions": S.said[0]["reactions"]})
        if route == ("PATCH", "social", "/chats/8/read"):
            S.read += 1
            return self.reply({"ok": True})
        if route == ("GET", "social", "/friends"):
            return self.reply({"friends": [{"uuid": "u-friend", "username": "robin", "display_name": "Robin", "avatar_url": base + "/face.png", "custom_status": "Playing DSnake", "lat": 1}]})
        if route == ("GET", "social", "/friends/requests"):
            return self.reply({"requests": S.asks})
        if route == ("POST", "social", "/friends/requests/5/accept"):
            S.asks = []
            return self.reply({"ok": True})
        if route == ("GET", "games", "/daily-puzzle/status"):
            return self.reply({"guest": False, "streak": 6, "maxStreak": 9, "completedToday": False, "solvedToday": False, "attemptsToday": None})
        if route == ("GET", "social", "/live/browse"):
            return self.reply({"streams": [{"id": 1, "title": "Building DSnakes", "username": "robin", "displayName": "Robin", "avatarUrl": None, "viewerCount": 1},
                                           {"id": 2, "title": "x", "username": "../../evil", "displayName": "Evil", "avatarUrl": None, "viewerCount": 0}]})
        if route == ("GET", "social", "/teamspeak/status"):
            return self.reply({"configured": True, "online": True, "count": 2, "slots": 64, "nicknames": ["Robin", "Sam"], "host": "ts.dsnakes.com", "voicePort": 9987, "todayPeak": 6})
        if route == ("POST", "social", "/uploads/post"):
            assert self.headers["Content-Type"].startswith("multipart/form-data; boundary=") and b'name="file"' in raw
            S.uploads.append(raw)
            return self.reply({"success": True, "url": "/uploads/posts/new.png"})
        if route == ("POST", "social", "/posts"):
            S.posts.append(body)
            if not body["imageUrl"].startswith("https://social.dsnakes.com/uploads/"):  # as the real one does
                return self.reply({"error": "Invalid value"}, 400)
            return self.reply({"id": 1, "limitedReach": S.first_day and body["audience"] == "public"}, 201)
        if path == "/desktop/look" and S.has_sync:
            if self.command == "PUT":
                S.look, S.version = body["look"], S.version + 1
                return self.reply({"version": S.version})
            return self.reply({"version": S.version, "look": S.look})
        return self.reply({"error": "Not found"}, 404)

    do_GET = do_POST = do_PATCH = do_PUT = handle_any


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Server)
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}"
os.environ.update(DSNAKES_API=base + "/games/api/v1", DSNAKES_SOCIAL_API=base + "/social/api/v1")
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOTFS / "usr/lib/dsnakesos"))
import dsnakes_account as account  # noqa: E402
import dsnakes_network as network  # noqa: E402
import dsnakes_ui as ui  # noqa: E402

app = QGuiApplication([])
palette = QPalette()
for role, colour in ((QPalette.ColorRole.Window, "#161a18"), (QPalette.ColorRole.WindowText, "#ecefed"), (QPalette.ColorRole.Highlight, "#4caf50")):
    palette.setColor(role, QColor(colour))
app.setPalette(palette)
errors, names = [], []


def program(name):
    loader = importlib.machinery.SourceFileLoader(name.replace("-", "_"), str(ROOTFS / "usr/bin" / name))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(module)
    return module


def wait(ms=60):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def until(done, what):
    for _ in range(100):
        if done():
            return
        wait()
    raise AssertionError(what)


def logged(text):
    return text in ((tmp / "log").read_text() if (tmp / "log").exists() else "")


def window(qml, backend, **properties):
    engine = QQmlApplicationEngine()
    engine.warnings.connect(lambda w: errors.extend(x.toString() for x in w if "image://icon/" not in x.toString()))
    engine.addImageProvider("icon", ui.Icons())
    names.append(ui.Names())
    engine.setNetworkAccessManagerFactory(names[-1])
    engine.setInitialProperties({"backend": backend, **properties})
    engine.load(QUrl.fromLocalFile(str(CONTROL / qml)))
    assert engine.rootObjects(), errors
    return engine, engine.rootObjects()[0]


def find(root, name):
    for child in root.childItems():
        found = child if child.objectName() == name and child.isVisible() else find(child, name)
        if found:
            return found
    return None


def press(win, name):
    until(lambda: find(win.contentItem(), name), f"no {name}")
    thing = find(win.contentItem(), name)
    at = thing.mapToScene(QPointF(thing.width() / 2, thing.height() / 2))
    QTest.mouseClick(win, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, QPoint(round(at.x()), round(at.y())))


def shot(win, name):
    wait(250)
    if len(sys.argv) > 1:
        win.grabWindow().save(f"{sys.argv[1]}/{name}.png")


# --- signed out: a way in, nothing else
friends = program("dsnakesos-friends")
people = friends.Friends()
engine, win = window("Friends.qml", people, page="chats")
until(lambda: not people.signedIn, "should be signed out")
shot(win, "friends-out")

# --- profile
(tmp / "secret").write_text("r1")
me = network.refresh_profile()
assert me["level"] == 9 and me["xp"] == 12840 and me["picture"] == "", "a picture from another site was accepted"
assert oct(os.stat(network.PROFILE).st_mode & 0o777) == "0o600"

assert me["streak"] == 6 and me["played"] is False
evening = datetime(2026, 12, 23, 19, 0, tzinfo=timezone(timedelta(hours=1)))
assert network.streak_reminder(evening.replace(hour=12), me) is None, "only in the evening"
assert network.streak_reminder(evening, {**me, "played": True}) is None and network.streak_reminder(evening, {}) is None
assert "6 days" in network.streak_reminder(evening, me)
assert network.streak_reminder(evening + timedelta(hours=1), me) is None, "once a day"
switch = program("dsnakesos-notify-sync").reminder_switch
tomorrow = evening + timedelta(days=1)
assert switch("status") == 0 and switch("off") == 0 and switch("status") == 1
assert network.streak_reminder(tomorrow, me) is None, "switched off"
assert switch("on") == 0 and network.streak_reminder(tomorrow, me)

for wrong in ("/away.png", "/page.png"):
    S.face = base + wrong
    assert network.refresh_profile()["picture"] == "", wrong
S.face = base + "/face.png"
mine = network.refresh_profile()["picture"]
assert mine.startswith("file://") and Path(mine[7:]).read_bytes() == FACE and oct(os.stat(mine[7:]).st_mode & 0o777) == "0o600"
asked = len([a for a in S.agents if "face" in a[0]])
assert network.refresh_profile()["picture"] == mine and len([a for a in S.agents if "face" in a[0]]) == asked, "asked again for the same picture"

# --- messages
win.go("chats")
until(lambda: len(people.chats) == 3 and people.signedIn, "no chats")
shot(win, "friends-chats")
press(win, "chat")
until(lambda: len(people.messages) == 5 and S.read > 0, "no conversation")
assert [m["mine"] for m in people.messages] == [False, True, False, False, False]
assert [m["kind"] for m in people.messages] == ["", "", "photo", "voice", ""] and people.messages[3]["seconds"] == 7
assert people.messages[2]["reactions"] == [{"name": "love", "count": 2, "mine": True, "who": "Robin, Me"}] and not people.messages[4]["media"]
assert win.property("waiting") == 2, "a muted chat doesn't count"
people.react(1, "snake")
until(lambda: [r["name"] for r in people.messages[0]["reactions"]] == ["snake"], "no reaction")
people.react(1, "snake")
until(lambda: not people.messages[0]["reactions"], "reaction not taken back")
people.react(1, "../evil")
people.show("https://evil.example/")
people.show(people.messages[2]["media"])
until(lambda: logged("uploads/chat/x.png"), "photo not opened")
assert not logged("evil.example")
people.react(1, "fire")
assert win.property("chat")["name"] == "Robin"
write = find(win.contentItem(), "write")
write.setProperty("text", "On my way <b>now</b>")
write.forceActiveFocus()
QTest.keyClick(win, Qt.Key.Key_Return)
until(lambda: len(people.messages) == 6, "message not sent")
assert {k: people.messages[-1][k] for k in ("id", "mine", "text", "plain", "kind")} == {"id": 6, "mine": True, "text": "On my way <b>now</b>", "plain": True, "kind": ""} and write.property("text") == ""
shot(win, "friends-chat")
press(win, "react")
until(lambda: find(win.contentItem(), "feel-snake"), "nothing to choose from")
shot(win, "friends-react")
press(win, "feel-snake")
until(lambda: any(r["name"] == "snake" for r in people.messages[0]["reactions"]), "chosen reaction not sent")
if "VOICE" in os.environ:  # needs Qt's sound parts
    press(win, "voice")
    until(lambda: win.property("speaking") == 4, "voice message doesn't play")
    wait(1500)
    shot(win, "friends-voice")

# --- requests
win.go("friends")
until(lambda: people.requests and people.friends, "no friends")
shot(win, "friends-friends")
press(win, "accept")
until(lambda: not S.asks and not people.requests, "request not accepted")

# --- who is live; a made-up name never becomes an address
win.go("live")
until(lambda: people.live, "no streams")
assert [s["username"] for s in people.live] == ["robin"]
shot(win, "friends-live")
press(win, "stream")
until(lambda: logged("open https://social.dsnakes.com/live/robin"), "stream not opened")
people.watchLive("../evil")
assert not logged("evil")

# --- TeamSpeak: join, or how to get it
win.go("teamspeak")
until(lambda: people.teamspeak, "no TeamSpeak")
shot(win, "friends-teamspeak")
people.message.connect(lambda t: None)
press(win, "join")
until(lambda: logged("hello apps"), "no help to install TeamSpeak")
(tmp / "handler").write_text("com.teamspeak.TeamSpeak.desktop")
people.join()
until(lambda: logged("open ts3server://ts.dsnakes.com?port=9987"), "TeamSpeak not opened")

# --- a human check in the way: a clear message, and still signed in
S.wall = True
people.load("chats")
until(lambda: people.problem, "no message")
assert "browser" in people.problem and people.signedIn and (tmp / "secret").exists()
S.wall = False
win.close()

# --- sharing: hidden details are gone, too large gets smaller
photo = QImage(640, 400, QImage.Format.Format_RGB32)
photo.fill(QColor("#2e7d32"))
photo.setText("GPSPosition", "52.0 5.1 secret place")
photo.save(str(tmp / "photo.png"))
assert b"secret place" in (tmp / "photo.png").read_bytes()
share = program("dsnakesos-share")
sharing = share.Share([str(tmp / "photo.png")])
engine2, win2 = window("Share.qml", sharing)
find(win2.contentItem(), "words").setProperty("text", "My new desktop")
shot(win2, "share")
press(win2, "send")
until(lambda: sharing.done, "not shared: " + sharing.state)
assert S.posts == [{"body": "My new desktop", "imageUrl": "https://social.dsnakes.com/uploads/posts/new.png", "audience": "friends"}]
assert b"secret place" not in S.uploads[0] and b"\x89PNG" in S.uploads[0]
win2.close()
many = share.Share([str(tmp / "photo.png")] * 8)
assert len(many.property("pictures")) == 6 and "left out" in many.property("state")
engine2, win2 = window("Share.qml", many)
shot(win2, "share-six")
many.drop(5)
many.drop(0)
press(win2, "send")
until(lambda: many.done, "not shared: " + many.state)
assert len(S.posts[-1]["images"]) == 4 and S.posts[-1]["imageUrl"] == S.posts[-1]["images"][0], S.posts[-1]
win2.close()
S.first_day = True
assert network.share([str(tmp / "photo.png")], "", "public") is False, "should say that only friends see it"
noise = QImage(os.urandom(3000 * 2000 * 4), 3000, 2000, QImage.Format.Format_RGB32)
noise.save(str(tmp / "noise.png"))
name, kind, data = network.prepare(str(tmp / "noise.png"))
assert len(data) <= network.MAX_PICTURE and kind == "image/jpeg", (len(data), kind)
(tmp / "not.png").write_text("hello")
try:
    network.prepare(str(tmp / "not.png"))
    raise SystemExit("a text file was accepted as a picture")
except account.ApiError:
    pass

# --- the same look on every PC
assert network.sync() is False, "must do nothing until it is switched on"
os.makedirs(os.path.dirname(network.LOOK), exist_ok=True)
Path(network.LOOK).write_text(json.dumps({"theme": "gaming", "accent": "#3b82f6"}))
network.sync(start=True)
pins = ["preferred://browser", "applications:dsnakes-games.desktop"]
assert S.look == {"theme": "gaming", "accent": "#3b82f6", "pins": pins} and S.version == 1, (S.look, S.version)
network.sync()
assert S.version == 1, "nothing changed, nothing to send"
S.look, S.version = {"theme": "light", "wallpaper": "x; rm -rf ~", "pins": ["applications:org.kde.konsole.desktop", "file:///tmp/evil.desktop"], "other": "?"}, 2
network.sync()
assert logged("look theme light") and not logged("rm -rf") and not logged("evil") and logged("org.kde.konsole.desktop")
(tmp / "log").write_text("")
network.wear({"wallpaper": "DsnakesOS-Gaming", "live": "off", "accent": "#3b82f6", "theme": "social"})
order = [line.split()[1] for line in (tmp / "log").read_text().splitlines() if line.startswith("look ")]
assert order == ["theme", "live", "wallpaper", "accent"], f"a later step would undo an earlier one: {order}"
S.has_sync = False
try:
    network.sync()
    raise SystemExit("a missing server part went unnoticed")
except account.ApiError as e:
    assert e.status == 404
until(lambda: len([a for a in S.agents if "face" in a[0]]) > asked, "the friend's picture was not loaded")
# The sound player can't say our name; /uploads/ is open for everyone
assert {a for path, a in S.agents if "/voice/" not in path} == {account.USER_AGENT} and account.USER_AGENT.startswith("DsnakesOS/"), {a for a in S.agents if a[1] != account.USER_AGENT}
network.forget()
assert not list(Path(network.CACHE).glob("picture-*"))
assert network.profile() == {} and network.sync() is False
assert not errors, errors
print("friends, sharing, profile and look OK")
