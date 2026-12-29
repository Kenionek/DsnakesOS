#!/usr/bin/env python3
"""Uses the Settings and Hello windows with stand-in programs, so nothing on this PC
changes. Needs PySide6.   test-control.py [SCREENSHOT_DIR]"""
import json
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")
os.environ["QT_QUICK_CONTROLS_STYLE"] = "Basic"
from PySide6.QtCore import QEventLoop, QObject, QPoint, QPointF, Qt, QTimer, QUrl  # noqa: E402
from PySide6.QtGui import QGuiApplication  # noqa: E402
from PySide6.QtQml import QQmlApplicationEngine  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

ROOTFS = Path(__file__).parent.parent / "settings/rootfs"
tmp = Path(tempfile.mkdtemp())
for name in ("kcmshell6", "systemsettings", "konsole", "pkexec", "xdg-open", "plasma-discover", "dsnakesos-look", "dsnakesos-control", "dsnakesos-instead", "dsnakesos-account"):
    (tmp / name).write_text(f'#!/bin/bash\nprintf "%s\\n" "{name} $*" >> {tmp}/log\n' + (f'case $3 in *-on) touch {tmp}/$3;; *-off) rm -f {tmp}/${{3%-off}}-on;; esac; case $2 in *-on) touch {tmp}/$2;; *-off) rm -f {tmp}/${{2%-off}}-on;; esac\n' if name == "pkexec" else ""))
    (tmp / name).chmod(0o755)
(tmp / "dsnakesos-webapps").write_text(f'#!/bin/bash\n[ "$1" = add ] && echo "$2 $3" >> {tmp}/web\n[ "$1" = add ]\n')
(tmp / "dsnakesos-webapps").chmod(0o755)
os.environ["PATH"] = f"{tmp}:{os.environ['PATH']}"

sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOTFS / "usr/lib/dsnakesos"))
os.environ["XDG_CONFIG_HOME"] = str(tmp / "config")
import dsnakes_ui as control  # noqa: E402

HOME = ROOTFS / "usr/share/dsnakesos/control"


def control_data(name):
    return json.loads((HOME / name).read_text())


pages = control_data("pages.json")
for page in pages:
    for item in page["items"]:
        if item.get("title") in ("Firewall", "Remote access (SSH)"):
            item["check"] = ["test", "-e", f"{tmp}/{item['on'][2]}"]

qt = QGuiApplication([])
backend = control.Backend(pages, control_data("apps.json"), control_data("looks.json"), control_data("packs.json"))
errors = []


def open_window(qml, **properties):
    engine = QQmlApplicationEngine()
    engine.warnings.connect(lambda w: errors.extend(x.toString() for x in w if not any(  # no icon theme or wallpapers here
        t in x.toString() for t in ("image://icon/", "/usr/share/wallpapers/"))))
    engine.addImageProvider("icon", control.Icons())
    engine.setInitialProperties({"backend": backend, **properties})
    engine.load(QUrl.fromLocalFile(str(HOME / qml)))
    assert engine.rootObjects(), errors
    return engine, engine.rootObjects()[0]


engine, win = open_window("Control.qml", page="home")


def wait(ms=300):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def shot(name):
    wait()
    if len(sys.argv) > 1:
        win.grabWindow().save(f"{sys.argv[1]}/{name}.png")


def click(x, y):
    QTest.mouseClick(win, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, QPoint(x, y))
    wait()


def visible(item, name):
    """The first shown item with this objectName; fonts move things around."""
    if item.isVisible():
        if item.objectName() == name:
            return item
        for child in item.childItems():
            if found := visible(child, name):
                return found
    return None


def press(name):
    item = visible(win.contentItem(), name)
    assert item, f"no {name} on screen"
    middle = item.mapToScene(QPointF(item.width() / 2, item.height() / 2))
    if middle.y() > win.height() - 20:  # further down the page: scroll to it, like people do
        page = item.parentItem()
        while page and page.property("contentY") is None:
            page = page.parentItem()
        assert page, f"{name} is off the screen and nothing scrolls"
        page.setProperty("contentY", min(page.property("contentHeight") - page.height(), page.property("contentY") + middle.y() - win.height() / 2))
        wait()
        middle = item.mapToScene(QPointF(item.width() / 2, item.height() / 2))
    click(round(middle.x()), round(middle.y()))


def until(done):
    for _ in range(50):
        if done():
            return
        wait(100)
    raise AssertionError("nothing happened within 5 seconds")


def logged(text):
    p = tmp / "log"
    until(lambda: p.exists() and text in p.read_text())
    wait()  # let the window pick up the answer
    p.unlink()


def log():
    p = tmp / "log"
    text = p.read_text() if p.exists() else ""
    p.unlink(missing_ok=True)
    return text


def find(word):
    win.findChild(QObject, "search").setProperty("text", word)
    wait()


shot("control-home")
press("card")
logged("kcmshell6 kcm_kscreen\n")
find("bluetooth")
press("card")
logged("kcmshell6 kcm_bluetooth\n")
find("firewall outside")  # a switch: asks for the password through pkexec
press("switch")
logged("pkexec /usr/lib/dsnakesos/admin firewall-on")
assert (tmp / "firewall-on").exists()
press("switch")
logged("firewall-off")
find("ssh")  # risky: must warn first, and do nothing until agreed
press("switch")
assert log() == "" and win.findChild(QObject, "confirm").property("opened")
shot("control-ask")
find("")
win.setProperty("page", "advanced")
win.findChild(QObject, "confirm").setProperty("visible", False)
shot("control-advanced")
win.setProperty("page", "system")
shot("control-system")
win.close()

control.checkup = lambda: [{"title": "Updates", "good": True, "text": "Everything is up to date", "fix": ""},
                           {"title": "Firewall", "good": False, "text": "Off. Other devices on your network can reach this PC", "fix": "Firewall"}]
backend.news = control_data("whatsnew.json")
engine2, win = open_window("Hello.qml", page="home")
shot("hello-home")
press("tour")
for n in range(6):
    if n == 3:
        shot("hello-tour")
        press("try")
        logged("dsnakesos-instead")
    press("tour-next")
assert visible(win.contentItem(), "tour"), "the tour ends on the first page"
press("tab-about")
shot("hello-about")
press("tab-new")
assert visible(win.contentItem(), "news")
shot("hello-new")
press("tab-look")
shot("hello-look")
press("accent")
logged("dsnakesos-look accent #4caf50")
assert backend.worn["theme"] == "dsnakes" and backend.worn["wallpaper"] == "DsnakesOS", backend.worn
press("tab-packs")
shot("hello-packs")
press("pack-streamers")
press("level2")
shot("hello-pack")
packs = control_data("packs.json")
offered = backend.offered
for pack in packs["packs"]:
    for level in pack["levels"]:
        for part in level["parts"]:
            assert part["apps"] and set(part["recommended"]) <= set(part["apps"]) <= set(offered), part
assert all(a["packages"] or a.get("flatpaks") or a.get("web") or a.get("setup") for a in offered.values())
assert "discord" not in json.dumps(packs).lower()
picked = lambda: sorted(n for n, on in win.property("picked").toVariant().items() if on)
size = packs["packs"][1]["levels"][2]["parts"]
press("all")
assert picked() == sorted(a for p in size for a in p["apps"])
press("recommended")
assert picked() == sorted(a for p in size for a in p["recommended"])
press("install")
logged("com.obsproject.Studio.Plugin.AitumMultistream")
assert picked() == []
assert "DSnakes Social https://social.dsnakes.com/" in (tmp / "web").read_text()
press("back")
press("pack-vibecoders")
shot("hello-vibecoders")
backend.install(["Codex"])  # not by clicking: this PC may have it already
logged("openai-codex")
press("tab-apps")
press("app")
shot("hello-apps")
press("install")
logged("flatpak install flathub com.teamspeak.TeamSpeak")
for page in ("games", "windows", "network", "help"):
    press("tab-" + page)
    shot("hello-" + page)
    assert visible(win.contentItem(), "card"), page
press("tab-check")
until(lambda: visible(win.contentItem(), "check"))
shot("hello-check")
press("fix")
logged("dsnakesos-control --find Firewall")
assert backend.greets
press("greet")
assert not backend.greets and Path(control.GREETED).exists()
assert not errors, errors
print("Settings and Hello OK")
os._exit(0)
