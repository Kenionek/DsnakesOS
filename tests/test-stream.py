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
(tmp / "home").mkdir()
(tmp / "config").mkdir()
(tmp / "config/user-dirs.dirs").write_text('XDG_VIDEOS_DIR="$HOME/Videos"\n')
# The PC's own Python has the parts for GStreamer; the one with PySide6 may be another
engine = tmp / "engine"
engine.write_text(f"#!/bin/sh\nexec {os.environ.get('RUNNER_PYTHON', '/usr/bin/python3')} -B {ROOTFS}/usr/lib/dsnakesos/stream-engine \"$@\"\n")
engine.chmod(0o755)
HOME = os.environ["HOME"]
os.environ.update(PATH=f"{tmp}:{os.environ['PATH']}", XDG_CONFIG_HOME=str(tmp / "config"), XDG_CACHE_HOME=str(tmp / "cache"), XDG_RUNTIME_DIR=str(tmp), XDG_DATA_HOME=str(tmp / "data"), HOME=str(tmp / "home"), DSNAKESOS_CONTROL=str(CONTROL),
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
                S.stream = {"id": 31, "stream_key": KEY, "title": "Untitled Stream", "category": "other", "status": "offline", "rtmpUrl": f"rtmp://127.0.0.1:{S.port}/live", "ffmpegAvailable": True, "save_vod": 0, "viewerCount": 0}
            elif self.command == "PATCH":
                S.stream.update(json.loads(raw))
            return self.reply({"stream": S.stream})
        if path.endswith("/chat/moderate"):
            assert signed
            return self.reply({"ok": True})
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


def wait(seconds):
    end = time.monotonic() + seconds
    until(lambda: time.monotonic() >= end, seconds + 5)


receivers = []


def receive(to):
    receivers.append(subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-listen", "1", "-i", f"rtmp://127.0.0.1:{S.port}/live/{KEY}", "-c", "copy", str(to)], stdin=subprocess.DEVNULL))
    port = f":{S.port:04X} 00000000:0000 0A"  # listening
    until(lambda: port in "".join(p.read_text() for p in Path("/proc/net").glob("tcp*")), why="the receiving server")
    return receivers[-1]


def probe(path):
    return subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,has_b_frames,sample_rate", "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True).stdout.split()


def begin():
    module = program("dsnakesos-stream")
    module.CLIP = 3
    live = module.Live()
    win = window(live, "Stream.qml", {"frames": live.frames})
    until(lambda: live.state["ready"], why="the engine")
    until(lambda: live.frames.latest.width() == 960, why="the preview")
    assert not live.state["problem"], live.state
    return module, live, win


def colour(live, x, y):
    image = live.frames.latest
    c = image.pixelColor(int(x * image.width()), int(y * image.height()))
    return c.red(), c.green(), c.blue()


def studio():
    """Scenes and everything in them; nothing is sent."""
    module, live, win = begin()
    shot(win, "live-begin")
    press(win, "begin-gaming")
    assert [live.scenes[i]["name"] for i in live.order] == ["Starting soon", "Game", "Chatting", "Break"] and live.current == live.order[1]
    until(lambda: part(win, "start-screen") and part(win, "start-camera"), why="places to fill")
    press(win, "start-screen")
    press(win, "start-camera")
    until(lambda: sum(i["shown"] for i in live.items.values()) == 2, why="screen and camera")
    camera = live.names[1]
    wait(0.4)
    a = live.items[camera]
    assert abs(a["w"] * 16 / 9 - a["h"]) < 0.02, ("a circle is round", a)
    assert max(colour(live, a["x"] + 0.004, a["y"] + 0.008)) < 40 < max(colour(live, a["x"] + a["w"] / 2, a["y"] + a["h"] / 3)), "the corners of a round camera"

    # A long drag stays with what you took, and sticks to the middle
    box = part(win, "box-camera")
    at = box.mapToScene(box.boundingRect().center()).toPoint()
    stage = part(win, "stage")
    QTest.mousePress(win, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, at)
    for n in range(1, 21):
        QTest.mouseMove(win, at - QPoint(int(stage.width() * 0.02 * n), int(stage.height() * 0.01 * n)))
        wait(0.03)
    assert part(win, "box-camera") is box or live.items[camera]["x"] < a["x"] - 0.3, "the drag let go halfway"
    b = live.items[camera]
    assert abs(b["x"] - (a["x"] - 0.4)) < 0.02 and abs(b["y"] + b["h"] / 2 - (a["y"] + a["h"] / 2 - 0.2)) < 0.03, (a, b)
    QTest.mouseMove(win, stage.mapToScene(stage.boundingRect().center()).toPoint() + QPoint(3, 3))
    QTest.mouseRelease(win, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, stage.mapToScene(stage.boundingRect().center()).toPoint() + QPoint(3, 3))
    until(lambda: abs(live.items[camera]["x"] + b["w"] / 2 - 0.5) < 0.003, why="sticking to the middle")
    until(lambda: part(win, "grip"), why="its corner")
    shot(win, "live-camera")
    QTest.keyClick(win, Qt.Key.Key_Left)
    until(lambda: live.items[camera]["x"] + b["w"] / 2 < 0.497, why="the arrow keys")
    press(win, "layout-side")
    until(lambda: live.items[camera]["x"] > 0.69 and live.items[live.names[0]]["w"] < 0.67, why="next to each other")
    QTest.keyClick(win, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
    until(lambda: live.items[live.names[0]]["w"] > 0.99, why="undo")
    press(win, "shape-square")
    until(lambda: live.items[camera]["shown"] and live.items[camera]["shape"] == "square", why="another shape")
    wait(0.4)
    a = live.items[camera]
    assert max(colour(live, a["x"] + 0.01, a["y"] + 0.02)) > 60, "a square has corners"
    live.change(camera, "colour", 0.0)
    wait(0.4)
    c = colour(live, a["x"] + a["w"] * 0.6, a["y"] + a["h"] * 0.3)
    assert max(c) - min(c) < 12, ("without colour", c)

    # Text in the picture, changed while you type
    press(win, "tab-add")
    press(win, "add-text")
    until(lambda: part(win, "say"), why="the text field")
    press(win, "say")
    QTest.keyClick(win, Qt.Key.Key_A, Qt.KeyboardModifier.ControlModifier)
    type_in(win, "Robin plays 2")
    assert live.items[live.names[-1]]["text"] == "Robin plays 2" and live.current == live.order[1], "numbers in a text are not a scene"
    press(win, "style-neon")
    until(lambda: live.items[live.names[-1]]["shown"], why="the text")
    live.addPicture(QUrl.fromLocalFile(str(CONTROL / "diamond.png")))
    until(lambda: len(live.names) == 4 and live.items[live.names[-1]]["shown"], why="a picture")
    live.addPicture(QUrl.fromLocalFile(str(CONTROL / "looks.json")))
    assert len(live.names) == 4, "a file that is no picture"
    shot(win, "live-text")

    # Another scene, with a key and with our own colours
    part(win, "stage").forceActiveFocus()
    QTest.keyClick(win, "1")
    until(lambda: live.current == live.order[0] and all(i["shown"] for i in live.items.values()), why="the first scene")
    wait(0.8)
    timer = next(i for i in live.items.values() if i["kind"] == "countdown")
    assert abs(timer["w"] - 0.28) < 0.01, timer
    r, g, b_ = colour(live, 0.5, 0.35)
    assert g > r + 20 and g > b_ + 10, ("our green", r, g, b_)
    press(win, "theme-pink")
    until(lambda: colour(live, 0.5, 0.35)[0] > colour(live, 0.5, 0.35)[1] + 30, why="pink")
    shot(win, "live-soon")
    live.change(timer["name"], "next", True)
    live._until[timer["name"]] = time.monotonic() + 1
    until(lambda: live.current == live.order[1], why="going on by itself at 0:00")
    press(win, "scene-2")
    wait(1.4)
    assert set(live._on) >= set(live.names) and len(live._on) == 4, ("cards of other scenes are gone, screens stay ready", live._on)
    shot(win, "live-chatting")

    # The words for shortcuts in a game go to the studio that is open
    def tell(*words):
        subprocess.Popen([sys.executable, "-B", str(ROOTFS / "usr/bin/dsnakesos-stream"), *words], env={**os.environ, "HOME": HOME, "PYTHONPATH": str(ROOTFS / "usr/lib/dsnakesos")})
    tell("break")
    until(lambda: live.state["away"] and live.current == live.order[3] and live.levels.get("all", 1) < 0.1, why="a silent break")
    tell("mute")
    until(lambda: not live.state["mic"], why="mute")
    tell("break")
    until(lambda: live.current == live.order[2] and live.levels.get("all", 0) > 0.3, why="back again")
    live.addScene()
    live.nameScene(live.current, "Mine")
    assert len(live.order) == 5
    live.away(True)
    live.removeScene(live.order[3])
    live.undo()
    assert len(live.order) == 5
    live.quality("480p")
    until(lambda: live.levels.get("all", 0) > 0.3 and live.state["quality"] == "480p", 8, "sound at another quality")
    live.scene(live.order[1])
    until(lambda: all(i["shown"] for i in live.items.values()), 8, "the same scene at another quality")

    # A driver that crashes: everything comes back
    engine = live._engine
    engine.kill()
    until(lambda: not live.state["ready"], why="noticing")
    until(lambda: live.state["ready"] and live._engine is not engine and all(i["shown"] for i in live.items.values()), 10, "everything back after a crash")
    was = [live.scenes[i]["name"] for i in live.order]
    last = live._engine
    quiet(win)
    win.close()
    live.close()
    assert last.poll() is not None, "the engine goes on without its window"
    live = module.Live()
    until(lambda: live.state["ready"], why="starting again")
    assert [live.scenes[i]["name"] for i in live.order] == was and live.look == "pink" and live.items[live.names[0]]["off"], "the studio of last time; a screen is asked for first"
    live.close()
    (tmp / "config/dsnakesos/studio.json").write_text('{"scenes": [{"items": [{"source": "x"}, 3]}], "sources": {"camera-1": 5}}')
    assert module.studio.load() is None
    print("ok   the studio: scenes, camera, drag, layouts, text, colours, countdown, shortcuts, a crash, next time")


def stream():
    S.port = 1936
    for file in ("studio.json", "live.json"):
        (tmp / "config/dsnakesos" / file).unlink(missing_ok=True)
    cache = tmp / "cache/dsnakesos"
    cache.mkdir(parents=True, exist_ok=True)
    (cache / "profile.json").write_text('{"id": "u-me", "username": "Robin"}')
    _module, live, win = begin()
    until(lambda: S.stream, why="your place on DSnakes")
    press(win, "go")
    assert live.state["phase"] == "off", "nothing in the picture yet"
    live.addScreen()
    until(lambda: all(i["shown"] for i in live.items.values()), why="the screen")
    live.addCard("chat")
    press(win, "tab-stream")
    press(win, "title")
    QTest.keyClick(win, Qt.Key.Key_End)
    type_in(win, " with friends")
    got = tmp / "got.mkv"
    receiver = receive(got)
    press(win, "go")
    until(lambda: live.state["kbits"] > 100, 12, "sending")
    assert S.stream["title"] == "Untitled Stream with friends" and S.stream["saveVod"] is False, S.stream
    assert live.state["phase"] == "starting", "only DSnakes says when you are live"
    S.stream.update(status="live", viewerCount=3)
    until(lambda: live.state["phase"] == "live", 8, "being live")

    # The chat, and what the server says about it
    until(lambda: any(a[2] == '40/live,{"token": "good"}' for a in S.asked), why="opening the chat")
    S.socket.append('40/live,{"sid":"x"}')
    until(lambda: any(a[2] == '42/live,["live_chat:join", {"streamId": 31}]' for a in S.asked), why="joining the chat")
    until(lambda: live.state["chat"], why="being able to write first, before anybody else did")

    def says(n, who, text):
        return "42/live," + json.dumps(["live_chat:message", {"streamId": 31, "message": {"id": f"m{n}-x", "uuid": who, "displayName": who, "body": text, "at": 1}}])
    S.socket.append("\x1e".join([says(1, "Kim", "<b>Hello</b>"), says(2, "Troll", "bad"), says(3, "Troll", "worse"), says(4, "Sam", "wrong"), says(4, "Sam", "twice")]))
    until(lambda: len(live.chat) == 4, why="messages")
    S.socket.append('42/live,["live_chat:user_cleared",{"streamId":31,"uuid":"Troll"}]\x1e42/live,["live_chat:message_removed",{"streamId":31,"messageId":"m4-x"}]')
    until(lambda: [m["name"] for m in live.chat] == ["Kim"], why="taking messages away")
    until(lambda: live.state["viewers"] == 2, 8, "viewers without ourselves")
    live.moderate("m1-x", "Kim", 10)
    until(lambda: any("/live/Robin/chat/moderate" in a[1] and '"minutes": 10' in a[2] for a in S.asked), why="moderating")
    press(win, "tab-chat")
    press(win, "write")
    type_in(win, "Hi Kim")
    QTest.keyClick(win, Qt.Key.Key_Return)
    until(lambda: any(a[2] == '42/live,["live_chat:send", {"streamId": 31, "body": "Hi Kim"}]' for a in S.asked), why="answering")
    shot(win, "live-chat")

    # Recording and a clip, next to the stream
    press(win, "clip")
    assert live.state["replay"]
    press(win, "record")
    until(lambda: live.state["recording"] and live.recorded >= 4, 10, "recording")
    press(win, "clip")
    films = tmp / "home/Videos/DSnakes Live"
    until(lambda: any(films.glob("Clip *.mp4")), why="a clip")
    press(win, "record")
    until(lambda: not live.state["recording"], why="the end of the recording")
    time.sleep(0.3)
    for film in films.iterdir():
        kinds = probe(film)
        assert kinds[0].startswith("h264,1280,720") and kinds[1].startswith("aac"), (film, kinds)
    assert len(list(films.iterdir())) == 2 and live.state["phase"] == "live"

    command = Path(f"/proc/{live._engine.pid}/cmdline").read_bytes() + Path(f"/proc/{live._engine.pid}/environ").read_bytes()
    assert KEY.encode() not in command, "the key can be read by other programs"
    assert KEY not in json.dumps(live.state) and not any(KEY in p.read_text(errors="replace") for p in tmp.rglob("*") if p.is_file() and p != got)
    win.close()
    until(lambda: True)
    assert win.isVisible() and live.state["phase"] == "live", "closing asks first"
    # The connection drops: it comes back by itself
    receiver.kill()
    receiver.wait()
    until(lambda: live.state["phase"] == "again", 10, "noticing a lost connection")
    receiver = receive(got)
    until(lambda: live.state["phase"] == "live" and got.exists() and got.stat().st_size > 60000, 14, "connecting again")
    live.end()
    receiver.send_signal(signal.SIGINT)  # it would wait for a next stream
    receiver.wait(10)
    until(lambda: any(a[:2] == ("POST", "/api/v1/live/me/end") for a in S.asked), why="telling DSnakes it ended")
    until(lambda: any(a[2] == "41/live,\x1e1" for a in S.asked), why="leaving the chat")
    assert live.state["phase"] == "off"
    kinds = probe(got)
    assert kinds[0].startswith("h264,1280,720,0") and kinds[1].startswith("aac,48000"), kinds
    quiet(win)
    live.close()
    print("ok   DSnakes Live: sent, received, chat, recording, a clip, a lost connection; the key stays secret")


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


parts = {"small": small, "watch": watch, "calls": calls, "studio": studio, "stream": stream}
try:
    for job in os.environ.get("PARTS", " ".join(parts)).split():
        parts[job]()
finally:
    for one in receivers:
        one.kill()
print("stream, watch and calls OK")
os._exit(0)
