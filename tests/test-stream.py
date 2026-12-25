#!/usr/bin/env python3
"""DSnakes Live, Watch and calls against a stand-in for DSnakes Social that
answers like its own routes. The stream itself is really made and really sent,
to ffmpeg as the receiving server.   test-stream.py [SCREENSHOT_DIR]
Needs PySide6, ffmpeg, and for the stream GStreamer with python3-gi."""
import http.server
import importlib.machinery
import importlib.util
import json
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")
ROOTFS = Path(__file__).resolve().parent.parent / "settings/rootfs"
CONTROL = ROOTFS / "usr/share/dsnakesos/control"
SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
KEY = "k" * 64
tmp = Path(tempfile.mkdtemp())
for name, body in {"secret-tool": 'case $1 in lookup) echo r1;; esac', "xdg-open": f'echo "open $*" >> {tmp}/log', "pw-play": f'echo ring >> {tmp}/log; sleep 0.2',
                   "busctl": "echo 'b false'", "notify-send": f'echo "popup $*" >> {tmp}/log; for i in $(seq 60); do [ -e {tmp}/press ] && {{ cat {tmp}/press; rm {tmp}/press; exit; }}; sleep 0.1; done'}.items():
    (tmp / name).write_text("#!/bin/bash\n" + body + "\n")
    (tmp / name).chmod(0o755)
(tmp / "log").touch()
# The PC's own Python has the parts for GStreamer; the one with PySide6 may be another
engine = tmp / "engine"
engine.write_text(f"#!/bin/sh\nexec {os.environ.get('RUNNER_PYTHON', '/usr/bin/python3')} -B {ROOTFS}/usr/lib/dsnakesos/stream-engine \"$@\"\n")
engine.chmod(0o755)
os.environ.update(PATH=f"{tmp}:{os.environ['PATH']}", XDG_CONFIG_HOME=str(tmp / "config"), XDG_CACHE_HOME=str(tmp / "cache"), XDG_RUNTIME_DIR=str(tmp), DSNAKESOS_CONTROL=str(CONTROL),
                  QT_QUICK_CONTROLS_STYLE="Basic", DSNAKES_LIVE_TEST="1", DSNAKES_LIVE_PROCESSOR="1", DSNAKES_STREAM_ENGINE=str(engine), LANG="C.UTF-8", LANGUAGE="")
from PySide6.QtCore import QEventLoop, QPoint, Qt, QTimer, QUrl  # noqa: E402
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPalette  # noqa: E402
from PySide6.QtQml import QQmlApplicationEngine  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402


class S:
    stream, asked, socket, port = None, [], [], 0
    said = threading.Event()
    adult = {"id": 9, "slug_suffix": "vadult", "title": "Not for everyone", "video_url": "/uploads/videos/9.mp4", "is_mature": 1}


def video(n, **more):
    return {"id": n, "slug_suffix": f"v{n}abc", "title": f"Building a castle, part {n}", "description": "x", "video_url": f"/uploads/videos/{n}.mp4", "thumbnail_url": "/uploads/posts/a.png",
            "duration_seconds": 754, "views_count": 3, "author_name": "Kenionek", "is_mature": 0, "status": "ready", **more}


GUIDE = {"id": 4, "slug_suffix": "t4abc", "title": "Your first Minecraft server", "excerpt": "In ten minutes", "author_name": "Robin", "reading_minutes": 6, "cover_url": "https://evil.example/x.png",
         "body": "<h2>Start</h2><p>Open the <b>console</b> &amp; type:</p><pre>start 1 &lt; 2</pre><script>bad()</script><select><option>dark</option></select><p onclick='bad()'><a href='https://minecraft.net'>Site</a> "
                 "<a href='javascript:bad()'>trap</a><img src='https://evil.example/track.png'><img src='/uploads/posts/a.png'></p>"}


class Server(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def reply(self, body, code=200):
        data = body if isinstance(body, bytes) else body.encode() if isinstance(body, str) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def handle_any(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode()
        path, _, query = self.path.partition("?")
        S.asked.append((self.command, self.path, raw))
        assert self.headers["User-Agent"].startswith("DsnakesOS/"), self.path
        if path == "/socket.io/":
            if "sid=" not in query:
                return self.reply('0{"sid":"abc","pingInterval":25000,"pingTimeout":20000}')
            if raw:
                return self.reply("ok")
            for _ in range(100):
                if S.socket:
                    return self.reply(S.socket.pop(0))
                time.sleep(0.05)
            return self.reply("2")
        if path == "/uploads/posts/a.png":
            return self.reply((CONTROL / "diamond.png").read_bytes())
        path = path.removeprefix("/api/v1")
        signed = self.headers.get("Authorization") == "Bearer good"
        if path == "/auth/refresh":
            return self.reply({"accessToken": "good", "refreshToken": "r1"})
        if path.startswith("/live/me"):
            assert signed
            if self.command == "POST" and path == "/live/me":
                S.stream = {"stream_key": KEY, "title": "Untitled Stream", "category": "other", "status": "offline", "rtmpUrl": f"rtmp://127.0.0.1:{S.port}/live", "ffmpegAvailable": True, "save_vod": 0, "viewerCount": 0}
            elif self.command == "PATCH":
                S.stream.update(json.loads(raw))
            return self.reply({"stream": S.stream})
        assert not signed, "public pages are asked without your account: " + path
        if path == "/videos":
            return self.reply({"videos": [video(7)], "next": None} if "next=" in query else {"videos": [S.adult, *(video(n) for n in range(1, 7)), video(8, video_url="https://evil.example/8.mp4")], "next": "p2"})
        if path == "/tutorials/categories":
            return self.reply({"categories": [{"id": 1, "name": "Minecraft", "slug": "minecraft"}, {"id": 2, "name": "Linux", "slug": "linux"}]})
        if path == "/tutorials/t4abc":
            return self.reply(GUIDE)
        if path == "/tutorials":
            return self.reply({"tutorials": [GUIDE], "hasMore": False} if "q=" in query or "category=" in query else {"top": GUIDE, "categories": {"minecraft": {"tutorials": [GUIDE, {**GUIDE, "id": 5, "slug_suffix": "t5abc", "title": "Backups"}]}}})
        return self.reply({"error": "Not found"}, 404)

    do_GET = do_POST = do_PATCH = handle_any


web = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Server)
threading.Thread(target=web.serve_forever, daemon=True).start()
os.environ["DSNAKES_API"] = os.environ["DSNAKES_SOCIAL_API"] = f"http://127.0.0.1:{web.server_port}/api/v1"
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOTFS / "usr/lib/dsnakesos"))
import dsnakes_ui as ui  # noqa: E402
import dsnakes_network as network  # noqa: E402
app = QGuiApplication([])
app.setPalette(QPalette(QColor("#141a17")))


def program(name):
    loader = importlib.machinery.SourceFileLoader(name.replace("-", "_"), str(ROOTFS / f"usr/bin/{name}"))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(module)
    return module


def until(true, seconds=8, why=""):
    end = time.monotonic() + seconds
    while not true():
        assert time.monotonic() < end, "waited too long: " + why
        loop = QEventLoop()
        QTimer.singleShot(40, loop.quit)
        loop.exec()


def window(backend, qml, providers=None, **more):
    engine = QQmlApplicationEngine()
    engine.addImageProvider("icon", ui.Icons())
    for name, provider in (providers or {}).items():
        engine.addImageProvider(name, provider)
    names = ui.Names()
    engine.setNetworkAccessManagerFactory(names)
    ui.speak(engine)
    warnings = []
    engine.warnings.connect(lambda found: warnings.extend(w.toString() for w in found))
    engine.setInitialProperties({"backend": backend, **more})
    engine.load(QUrl.fromLocalFile(str(CONTROL / qml)))
    assert engine.rootObjects(), qml
    win = engine.rootObjects()[0]
    win.keep = (engine, names, warnings)
    return win


def part(win, name):
    def look(item):
        for child in item.childItems():
            if child.objectName() == name and child.isVisible():
                return child
            found = look(child)
            if found:
                return found
        return None
    return look(win.contentItem())


def press(win, name, button=Qt.MouseButton.LeftButton):
    item = part(win, name)
    assert item, f"no {name} to press"
    QTest.mouseClick(win, button, Qt.KeyboardModifier.NoModifier, item.mapToScene(item.boundingRect().center()).toPoint())


def type_in(win, text):
    for letter in text:
        QTest.keyClick(win, letter)


def shot(win, name):
    if SHOTS:
        until(lambda: True)
        win.grabWindow().save(str(SHOTS / f"{name}.png"))


def quiet(win):
    bad = [w for w in win.keep[2] if "icon" not in w and "Dialogs" not in w and "Multimedia" not in w and "Player.qml" not in w]
    assert not bad, bad


def watch():
    module = program("dsnakesos-watch")
    backend = module.Watch()
    win = window(backend, "Watch.qml", page="videos")
    until(lambda: len(backend.items) >= 6)
    until(lambda: len(backend.items) in (6, 7), why="videos")
    titles = [v["title"] for v in backend.items]
    assert "Not for everyone" not in titles and not any("evil" in v["url"] for v in backend.items)
    backend.more()
    until(lambda: len(backend.items) == 7, why="the next page")
    shot(win, "watch")
    press(win, "page-tutorials")
    until(lambda: len(backend.items) == 2 and backend.topics, why="tutorials")
    assert backend.items[0]["picture"] == "", "a cover from elsewhere"
    shot(win, "tutorials")
    press(win, "card")
    until(lambda: backend.reading, why="a tutorial")
    body = backend.reading["body"]
    assert "bad()" not in body and "evil" not in body and "dark" not in body and "onclick" not in body and "javascript" not in body, body
    assert "start 1 &lt; 2" in body and 'href="https://minecraft.net"' in body and "/uploads/posts/a.png" in body and "trap" in body
    until(lambda: part(win, "story") and "console" in part(win, "story").property("text"))
    shot(win, "reading")
    press(win, "back")
    press(win, "find")
    type_in(win, "50% off")
    until(lambda: any("q=50%25+off" in a[1] for a in S.asked), why="searching")
    backend.site("tutorials", "t4abc")
    backend.site("live", "robin;rm")
    until(lambda: "tutorials/desktop/t4abc" in (tmp / "log").read_text())
    assert "rm" not in (tmp / "log").read_text()
    quiet(win)
    win.close()
    print("ok   DSnakes Watch: videos, tutorials, nothing for adults, nothing from elsewhere")


def stream():
    module = program("dsnakesos-stream")
    S.port = 1936
    live = module.Live()
    win = window(live, "Stream.qml", {"frames": live.frames})
    until(lambda: live.state["ready"], why="the engine")
    until(lambda: S.stream, why="your place on DSnakes")
    until(lambda: live.frames.latest.width() == 854, why="the preview")
    assert not live.state["problem"], live.state
    press(win, "go")
    assert live.state["phase"] == "off", "nothing in the picture yet"
    press(win, "add-screen")
    until(lambda: any(s["shown"] for s in live.sources), why="the screen")
    press(win, "add-text")
    until(lambda: part(win, "say") and part(win, "say").hasActiveFocus(), why="the text field")
    type_in(win, "Robin plays")
    shot(win, "stream-text")
    QTest.keyClick(win, Qt.Key.Key_Return)
    assert len(live.sources) == 2, live.sources
    until(lambda: len([s for s in live.sources if s["shown"]]) == 2, why="the text")
    live.addPicture(QUrl.fromLocalFile(str(CONTROL / "diamond.png")))
    until(lambda: len([s for s in live.sources if s["shown"]]) == 3, why="a picture")
    text = next(s for s in live.sources if s["kind"] == "text")
    before = dict(text)
    box = part(win, "box-text")
    at = box.mapToScene(box.boundingRect().center()).toPoint()
    QTest.mousePress(win, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, at)
    QTest.mouseMove(win, at + QPoint(120, -100))
    until(lambda: text["x"] > before["x"] + 0.05 and text["y"] < before["y"] - 0.05, why="dragging")
    QTest.mouseRelease(win, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, at + QPoint(120, -100))
    until(lambda: part(win, "grip"), why="its corner")
    until(lambda: live.level > 0.3, why="sound")
    press(win, "title")
    QTest.keyClick(win, Qt.Key.Key_End)
    type_in(win, " with friends")
    shot(win, "stream-ready")

    got = tmp / "got.mkv"
    receiver = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-listen", "1", "-i", f"rtmp://127.0.0.1:{S.port}/live/{KEY}", "-c", "copy", str(got)], stdin=subprocess.DEVNULL)
    time.sleep(0.6)
    press(win, "go")
    until(lambda: live.state["kbits"] > 100, 12, "sending")
    assert S.stream["title"] == "Untitled Stream with friends" and S.stream["saveVod"] is False, S.stream
    assert live.state["phase"] == "starting", "only DSnakes says when you are live"
    S.stream.update(status="live", viewerCount=3)
    until(lambda: live.state["phase"] == "live" and live.state["viewers"] == 3, 8, "being live")
    shot(win, "stream-live")
    command = Path(f"/proc/{live._engine.pid}/cmdline").read_bytes() + Path(f"/proc/{live._engine.pid}/environ").read_bytes()
    assert KEY.encode() not in command, "the key can be read by other programs"
    assert KEY not in json.dumps(live.state) and not any(KEY in p.read_text(errors="replace") for p in tmp.rglob("*") if p.is_file() and p != got)
    press(win, "break")
    until(lambda: live.state["away"] and live.level < 0.1, 8, "a silent break")
    shot(win, "stream-break")
    press(win, "break")
    until(lambda: live.level > 0.3, 8, "sound after the break")
    win.close()
    until(lambda: True)
    assert win.isVisible() and live.state["phase"] == "live", "closing asks first"
    # The connection drops: it comes back by itself
    receiver.kill()
    receiver.wait()
    until(lambda: live.state["phase"] == "again", 10, "noticing a lost connection")
    receiver = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-listen", "1", "-i", f"rtmp://127.0.0.1:{S.port}/live/{KEY}", "-c", "copy", str(got)], stdin=subprocess.DEVNULL)
    until(lambda: live.state["phase"] == "live" and got.exists() and got.stat().st_size > 60000, 14, "connecting again")
    live.end()
    receiver.send_signal(signal.SIGINT)  # it would wait for a next stream
    receiver.wait(10)
    until(lambda: any(a[:2] == ("POST", "/api/v1/live/me/end") for a in S.asked), why="telling DSnakes it ended")
    assert live.state["phase"] == "off"
    kinds = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,has_b_frames,sample_rate", "-of", "csv=p=0", str(got)], capture_output=True, text=True, check=True).stdout.split()
    assert kinds[0].startswith("h264,1280,720,0") and kinds[1].startswith("aac,48000"), kinds
    engine = live._engine
    live.quality("1080p")
    assert live.state["quality"] == "720p", "not while something is in the picture"
    for s in list(live.sources):
        live.remove(s["name"])
    live.quality("480p")
    until(lambda: live.level > 0.3, 8, "sound at another quality")
    engine.kill()  # a driver that crashes
    until(lambda: not live.state["ready"], why="noticing")
    until(lambda: live.state["ready"] and live._engine is not engine, 8, "starting again")
    second = live._engine
    live.close()
    assert second.poll() is not None, "the engine goes on without its window"
    quiet(win)
    print("ok   DSnakes Live: made, sent, received, a break, a lost connection, a crash; the key stays secret")


def calls():
    env = {**os.environ, "PYTHONPATH": str(ROOTFS / "usr/lib/dsnakesos"), "PYTHONDONTWRITEBYTECODE": "1"}
    phone = subprocess.Popen([sys.executable, str(ROOTFS / "usr/bin/dsnakesos-calls")], env=env)
    log = tmp / "log"
    try:
        until(lambda: any('40{"token": "good", "ringOnly": true}' in a[2] for a in S.asked), why="signing in to the line")
        S.socket.append('40{"sid":"x"}')
        S.socket.append('2\x1e42["call:incoming",{"chatId":5,"video":true,"fromName":"--Robin"}]')
        until(lambda: "ring" in log.read_text() and "-- Video call --Robin" in log.read_text(), why="ringing")
        assert any(a[2] == '42["call:pending"]' for a in S.asked), "asks whether it rings already"
        assert any(a[2] == "3" for a in S.asked), "answers the server's question whether we are there"
        (tmp / "press").write_text("decline\n")
        until(lambda: any(a[2] == '42["call:decline", {"chatId": 5}]' for a in S.asked), why="declining")
        S.socket.append('42["call:incoming",{"chatId":6,"video":false,"fromName":"Sam"}]')
        until(lambda: "-- Voice call Sam" in log.read_text(), why="the second call")
        (tmp / "press").write_text("answer\n")
        until(lambda: "open https://social.dsnakes.com/\n" in log.read_text(), why="answering")
        S.socket.append('42["call:incoming",{"chatId":7,"fromName":"Kim"}]')
        until(lambda: "-- Voice call Kim" in log.read_text(), why="the third call")
        S.socket.append('42["call:handled-elsewhere",{"chatId":7,"how":"answered"}]')
        until(lambda: not S.socket)
        time.sleep(1.6)
        rings = log.read_text().count("ring\n")
        time.sleep(1.5)
        assert log.read_text().count("ring\n") == rings, "still rings after you answered on your phone"
    finally:
        phone.kill()
    print("ok   calls: ring, decline, answer, and quiet when answered elsewhere")


def small():
    words = "first\nsecond <b>\n\nthird"
    S_body, GUIDE["body"] = GUIDE["body"], words
    assert network.read_tutorial("t4abc", "en")["body"] == "<p>first<br>second &lt;b&gt;</p><p>third</p>"
    GUIDE["body"] = S_body
    for bad in ("//evil.example/uploads/a", "https://evil.example/uploads/a.mp4", "/uploads/../api/x", "/other/a", None):
        assert network.uploaded(bad) == "", bad


parts = {"small": small, "watch": watch, "calls": calls, "stream": stream}
for job in os.environ.get("PARTS", " ".join(parts)).split():
    parts[job]()
print("stream, watch and calls OK")
os._exit(0)
