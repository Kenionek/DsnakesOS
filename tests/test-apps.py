#!/usr/bin/env python3
"""The themes, moving wallpaper, sign-in splash, hidden Snake and music player,
without Plasma, sound or internet. Needs PySide6.   test-apps.py [SCREENSHOT_DIR]"""
import configparser
import http.server
import importlib.machinery
import importlib.util
import json
import os
import sys
import tempfile
import threading
import time
import types
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")
os.environ["QT_QUICK_CONTROLS_STYLE"] = "Basic"
from PySide6.QtCore import QEventLoop, Property, QObject, QTimer, Qt, QUrl, Signal, Slot  # noqa: E402
from PySide6.QtGui import QColor, QGuiApplication, QPalette  # noqa: E402
from PySide6.QtQml import QQmlApplicationEngine, QQmlProperty  # noqa: E402
from PySide6.QtQuick import QQuickView  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

SHARE = Path(__file__).parent.parent / "settings/rootfs/usr/share"
ROOTFS = SHARE.parent.parent
CONTROL = SHARE / "dsnakesos/control"
tmp = Path(tempfile.mkdtemp())
os.environ.update(XDG_STATE_HOME=str(tmp), XDG_CONFIG_HOME=str(tmp / "config"), DSNAKESOS_CONTROL=str(CONTROL))
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOTFS / "usr/lib/dsnakesos"))


class Social(http.server.BaseHTTPRequestHandler):
    blocked = False

    def log_message(self, *a):
        pass

    def do_GET(self):
        row = lambda n: {"id": n, "title": f"Song {n}", "artist_display": "Kenionek" if n % 2 else None, "author_name": "Someone", "duration_seconds": 60 + n,  # noqa: E731
                         "file_url": f"/uploads/music/{n}.mp3" if n != 3 else "https://evil.example/uploads/music/3.mp3", "cover_url": None}
        body = {"error": "no"} if Social.blocked else {"tracks": [row(n) for n in (range(1, 21) if "next" not in self.path else range(20, 24))], "next": "c 1" if "next" not in self.path else None}
        data = json.dumps(body).encode()
        self.send_response(403 if Social.blocked else 200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Social)
threading.Thread(target=server.serve_forever, daemon=True).start()
os.environ["DSNAKES_SOCIAL_API"] = f"http://127.0.0.1:{server.server_port}/api/v1"


# --- a player that makes no sound, with the real one's names
class FakePlayer(QObject):
    playbackStateChanged, positionChanged, durationChanged, mediaStatusChanged = Signal(object), Signal(int), Signal(int), Signal(object)
    PlaybackState = types.SimpleNamespace(PlayingState=1)
    MediaStatus = types.SimpleNamespace(EndOfMedia=7)
    state, url, at = 0, "", 0

    def setAudioOutput(self, _): pass
    def setSource(self, url): self.url = url.toString()
    def play(self): self.state = 1; self.playbackStateChanged.emit(1); self.durationChanged.emit(1)
    def pause(self): self.state = 2; self.playbackStateChanged.emit(2)
    def playbackState(self): return self.state
    def position(self): return self.at
    def duration(self): return 61000
    def setPosition(self, ms): self.at = ms; self.positionChanged.emit(ms)


class FakeOutput(QObject):
    level = .8
    def volume(self): return self.level
    def setVolume(self, v): self.level = v


sys.modules["PySide6.QtMultimedia"] = types.SimpleNamespace(QMediaPlayer=FakePlayer, QAudioOutput=FakeOutput)
import dsnakes_ui as ui  # noqa: E402

app = QGuiApplication([])
errors, alive = [], []


def program(name):
    loader = importlib.machinery.SourceFileLoader(name.replace("-", "_"), str(ROOTFS / "usr/bin" / name))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(module)
    return module


def wait(ms=200):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def until(done, what):
    for _ in range(100):
        if done():
            return
        wait(50)
    raise AssertionError(what)


def wear(scheme):
    """The colours of one of our themes, as Plasma would hand them to a window."""
    c = configparser.ConfigParser(strict=False)
    c.optionxform = str
    c.read(SHARE / f"color-schemes/{scheme}.colors")
    p = QPalette()
    for role, group, key in ((QPalette.ColorRole.Window, "Window", "BackgroundNormal"), (QPalette.ColorRole.WindowText, "Window", "ForegroundNormal"),
                             (QPalette.ColorRole.Highlight, "Selection", "BackgroundNormal")):
        p.setColor(role, QColor(*map(int, c[f"Colors:{group}"][key].split(","))))
    app.setPalette(p)


def contrast(a, b):
    def light(c):
        v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in (c.redF(), c.greenF(), c.blueF())]
        return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
    x, y = sorted((light(a), light(b)), reverse=True)
    return (x + .05) / (y + .05)


def window(qml, backend, **properties):
    alive.append(backend)
    engine = QQmlApplicationEngine()
    engine.warnings.connect(lambda w: errors.extend(x.toString() for x in w if not any(t in x.toString() for t in ("image://icon/", "/usr/share/wallpapers/"))))
    engine.addImageProvider("icon", ui.Icons())
    engine.setInitialProperties({"backend": backend, **properties})
    engine.load(QUrl.fromLocalFile(str(CONTROL / qml)))
    assert engine.rootObjects(), errors
    return engine, engine.rootObjects()[0]


def shot(win, name):
    wait()
    if len(sys.argv) > 1:
        win.grabWindow().save(f"{sys.argv[1]}/{name}.png")


def item(root, name):
    for child in root.childItems():
        found = child if child.objectName() == name and child.isVisible() else item(child, name)
        if found:
            return found
    return None


# Every theme: its parts exist, and its text can be read
looks = ui.load("looks.json")
schemes = {"dsnakes": "windowsmode", "gaming": "neon", "social": "ocean", "network": "diamond", "light": "light"}
look_script = (ROOTFS / "usr/bin/dsnakesos-look").read_text()
for option in looks["theme"]:
    folder = SHARE / f"plasma/look-and-feel/org.dsnakes.{schemes[option['value']]}"
    assert json.loads((folder / "metadata.json").read_text())["KPlugin"]["Id"] == folder.name
    defaults = (folder / "contents/defaults").read_text()
    scheme, glass, wall = (defaults.split(f"\n{k}=")[1].split("\n")[0] for k in ("ColorScheme", "name", "Image"))
    assert (SHARE / f"plasma/desktoptheme/{glass}/dialogs/background.svg").exists() and (SHARE / f"wallpapers/{wall}/contents/images/3840x2160.jpg").exists()
    assert wall == option["picture"] and f'"theme {option["value"]}") theme {folder.name} ' in look_script
    c = configparser.ConfigParser(strict=False)
    c.read(SHARE / f"color-schemes/{scheme}.colors")
    colour = lambda g, k: QColor(*map(int, c[g][k].split(",")))  # noqa: E731
    for group in ("Colors:Window", "Colors:View", "Colors:Button", "Colors:Tooltip", "Colors:Selection"):
        ratio = contrast(colour(group, "BackgroundNormal"), colour(group, "ForegroundNormal"))
        assert ratio >= 4, f"{scheme} {group}: contrast {ratio:.1f}"
for option in looks["wallpaper"]:
    assert (SHARE / f"wallpapers/{option['value']}/contents/screenshot.jpg").exists(), option

for scheme in ("DsnakesOSLight", "DsnakesOSNeon"):
    wear(scheme)
    engine, win = window("Hello.qml", ui.Backend(ui.load("pages.json"), ui.load("apps.json"), looks), page="look")
    shot(win, f"hello-{scheme}")
    if scheme == "DsnakesOSLight":
        win.go("home")
        shot(win, "hello-light-home")
    win.close()
wear("DsnakesOSDark")

# Moving wallpaper: moves, and stops when told
view = QQuickView()
view.setResizeMode(QQuickView.ResizeMode.SizeRootObjectToView)
view.setSource(QUrl.fromLocalFile(str(SHARE / "plasma/wallpapers/com.dsnakes.live/contents/ui/Ribbons.qml")))
assert view.status() == QQuickView.Status.Ready, view.errors()
view.resize(1280, 720)
view.show()
ribbons = view.rootObject()
until(lambda: ribbons.property("time") > .2, "the ribbons don't move")
for kind in ("green", "neon", "ocean", "ice", "light"):
    ribbons.setProperty("colours", kind)
    ribbons.setProperty("time", 200)
    shot(view, f"live-{kind}")
ribbons.setProperty("moving", False)
still = ribbons.property("time")
wait(300)
assert ribbons.property("time") == still, "still moving"
view.close()

# Sign-in splash
splash = QQuickView()
splash.setResizeMode(QQuickView.ResizeMode.SizeRootObjectToView)
splash.setSource(QUrl.fromLocalFile(str(SHARE / "plasma/look-and-feel/org.dsnakes.windowsmode/contents/splash/Splash.qml")))
assert splash.status() == QQuickView.Status.Ready, splash.errors()
splash.resize(1280, 720)
splash.show()
splash.rootObject().setProperty("stage", 1)
wait(700)
shot(splash, "splash")
assert max(splash.grabWindow().pixelColor(640, 330).getRgb()[:3]) > 90, "no snake on the splash"
splash.close()

# Hidden Snake: start, eat, crash, keep the record
snake = program("dsnakesos-snake")
score = snake.Score()
engine, win = window("Snake.qml", score)
shot(win, "snake-found")
QTest.keyClick(win, Qt.Key.Key_Space)
assert win.property("state") == "play"
win.setProperty("food", {"x": 8, "y": 8})
win.step()
assert win.property("score") == 1 and len(win.property("body").toVariant()) == 5
QTest.keyClick(win, Qt.Key.Key_Left)  # straight back: ignored
win.step()
assert win.property("state") == "play"
shot(win, "snake")
win.setProperty("body", [{"x": x, "y": 5} for x in range(9, 2, -1)])
win.setProperty("way", win.property("way"))
for key in (Qt.Key.Key_Down, Qt.Key.Key_Left):
    if win.property("state") == "play":
        QTest.keyClick(win, key)
        win.step()
QTest.keyClick(win, Qt.Key.Key_Up)
win.step()
assert win.property("state") == "over" and score.best >= 1, (win.property("state"), score.best)
win.close()

# Music
music = program("dsnakesos-music")
player = music.Player()
until(lambda: player.tracks, "no songs")
ids = [t["id"] for t in player.tracks]
assert ids == [n for n in range(1, 21) if n != 3], "a song from another site was accepted"
engine, win = window("Music.qml", player)
player.play(1)
assert player.playing and player._player.url.endswith("/uploads/music/1.mp3") and player.current["artist"] == "Kenionek"
player.step(1)
assert player.current["id"] == 2
player.more()
until(lambda: len(player.tracks) == 22, "second page")
assert player.current["id"] == 2 and player.tracks[-1]["id"] == 23
player._player.mediaStatusChanged.emit(7)
assert player.current["id"] == 4
player.seek(20)
shot(win, "music")
win.setProperty("words", "song 12")
wait()
assert len(win.property("shown").toVariant()) == 1
player.toggle()
assert not player.playing
Social.blocked = True
player.reload()
until(lambda: player.problem and not player.busy, "no message")
assert "browser" in player.problem
win.close()
if "--mpris" in sys.argv or os.environ.get("DBUS_SESSION_BUS_ADDRESS"):
    try:
        import dbus  # noqa: F401
        service = music.media_controls(player)
        assert service.values("org.mpris.MediaPlayer2.Player")["PlaybackStatus"] == "Paused"
        service.Next()
        assert player.playing
    except ImportError:
        pass
assert not errors, errors
class Timers(QObject):
    changed = Signal()
    log = []
    ends = Property("QVariant", lambda self: {"focus": time.time() * 1000 + 754000}, notify=changed)

    @Slot(str, int)
    def begin(self, kind, minutes):
        self.log.append((kind, minutes))

    @Slot(str)
    def stop(self, kind):
        self.log.append((kind, 0))


# --- Timer: one counts down, the others can be started
timers = Timers()
engine, win = window("Timer.qml", timers)


def named(item, name):
    for child in item.childItems():
        found = child if child.objectName() == name and child.isVisible() else named(child, name)
        if found:
            return found
    return None


wait()
assert named(win.contentItem(), "stop-focus") and not named(win.contentItem(), "focus25")
named(win.contentItem(), "off30").clicked.emit()
named(win.contentItem(), "stop-focus").clicked.emit()
assert timers.log == [("off", 30), ("focus", 0)], timers.log
if len(sys.argv) > 1:
    win.grabWindow().save(f"{sys.argv[1]}/timer.png")
win.close()

print("themes, wallpaper, Snake, music and timer OK")
