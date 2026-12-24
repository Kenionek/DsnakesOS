#!/usr/bin/env python3
"""The Update window: what it says in every situation.   test-update.py [SCREENSHOT_DIR]"""
import importlib.machinery
import importlib.util
import os
import re
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")
ROOTFS = Path(__file__).parent.parent / "settings/rootfs"
CONTROL = ROOTFS / "usr/share/dsnakesos/control"
tmp = Path(tempfile.mkdtemp())
for name, body in {"checkupdates": f"cat {tmp}/news 2>/dev/null; exit $(cat {tmp}/code 2>/dev/null || echo 0)", "flatpak": f"cat {tmp}/apps 2>/dev/null",
                   "pkexec": f'echo "pkexec $*" >> {tmp}/log; exit $(cat {tmp}/password)', "busctl": f'echo "busctl $*" >> {tmp}/log', "dsnakesos-control": f'echo "control $*" >> {tmp}/log',
                   "systemctl": f"cat {tmp}/unit 2>/dev/null || echo activating", "notify-send": f'echo "notify $*" >> {tmp}/log; echo default'}.items():
    (tmp / name).write_text("#!/bin/bash\n" + body + "\n")
    (tmp / name).chmod(0o755)
os.environ.update(PATH=f"{tmp}:{os.environ['PATH']}", XDG_STATE_HOME=str(tmp / "told"), DSNAKESOS_UPDATE_STATE=str(tmp / "state"), DSNAKESOS_CONTROL=str(CONTROL), QT_QUICK_CONTROLS_STYLE="Basic")
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOTFS / "usr/lib/dsnakesos"))
import dsnakes_ui as ui  # noqa: E402
from PySide6.QtCore import QEventLoop, QObject, QTimer, QUrl  # noqa: E402
from PySide6.QtGui import QGuiApplication  # noqa: E402
from PySide6.QtQml import QQmlApplicationEngine  # noqa: E402

path = ROOTFS / "usr/bin/dsnakesos-update"
loader = importlib.machinery.SourceFileLoader("update", str(path))
update = importlib.util.module_from_spec(importlib.util.spec_from_loader("update", loader))
loader.exec_module(update)

# --- the message: once per version, only about ours
(tmp / "news").write_text("mesa 1-1 -> 2-1\n")
assert not update.look() and not (tmp / "log").exists(), "other updates wait for the weekly check-up"
(tmp / "news").write_text("mesa 1-1 -> 2-1\ndsnakes-browse 0.1.1-1 -> 0.1.2-1\n")
assert update.look() and "New version of DSnakes Browse" in (tmp / "log").read_text()
assert not update.look(), "told twice"
(tmp / "news").write_text("dsnakes-browse 0.1.1-1 -> 0.1.3-1\n")
assert update.look()
(tmp / "log").write_text("")

app = QGuiApplication([])


def wait(ms):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


(tmp / "news").write_text("linux-cachyos 7.0-1 -> 7.1-1\nlinux-cachyos-headers 7.0-1 -> 7.1-1\ndsnakes-browse 0.1.1-1 -> 0.1.2-1\ndsnakesos-settings 0.2.0-1 -> 0.2.0-2\nmesa 1-1 -> 2-1\n")
(tmp / "apps").write_text("TeamSpeak\n")
backend = update.Update()
assert backend.view["title"] == "Looking for updates…"
errors = []
engine = QQmlApplicationEngine()
engine.warnings.connect(lambda w: errors.extend(x.toString() for x in w if "image://icon" not in x.toString()))
engine.addImageProvider("icon", ui.Icons())
engine.setInitialProperties({"backend": backend})
engine.load(QUrl.fromLocalFile(str(CONTROL / "Update.qml")))
assert engine.rootObjects(), errors
win = engine.rootObjects()[0]
part = lambda name: win.findChild(QObject, name)  # noqa: E731
shots = sys.argv[1] if len(sys.argv) > 1 else None


def seen(name, title, main="", side=""):
    wait(700)
    got = part("title").property("text"), part("main").property("text"), part("side").property("text")
    assert got == (title, main, side), got
    assert part("text").property("y") + part("text").property("height") < 330, "text runs into the buttons"
    if shots:
        win.grabWindow().save(f"{shots}/update-{name}.png")


seen("ready", "6 updates are ready", "Update now")
assert backend.view["names"] == ["DSnakes Browse", "DsnakesOS", "Linux", "3 system parts", "TeamSpeak"], backend.view["names"]
(tmp / "password").write_text("126")  # the question was closed
part("main").clicked.emit()
wait(400)
assert "needs the password" in part("text").property("text")
(tmp / "password").write_text("0")
(tmp / "state").write_text("running check 0 0\n")
part("main").clicked.emit()
wait(300)
part("main").clicked.emit()  # a second click does nothing
seen("check", "Updating this PC")
assert (tmp / "log").read_text().count("pkexec /usr/lib/dsnakesos/update start") == 2, (tmp / "log").read_text()
(tmp / "state").write_text("running download 3 6\n")
seen("download", "Updating this PC")
assert abs(backend.view["progress"] - 0.275) < 0.001 and "Downloading 3 of 6" in backend.view["text"] and part("bar").property("visible")
(tmp / "state").write_text("running install 6 6\n")
seen("install", "Updating this PC")
(tmp / "state").write_text("done restart\n")
seen("restart", "Restart to finish", "Restart now", "Look again")
part("main").clicked.emit()
wait(300)
assert "logoutAndReboot" in (tmp / "log").read_text()

# --- every problem the worker can report has its own words, and the other way round
worker = (ROOTFS / "usr/lib/dsnakesos/update").read_text()
reported = set(re.findall(r"(?:\bfailed |then echo |else echo )(full|[a-z]+)(?=[;\n }]|\"; exit)", re.sub(r"#.*|\bhas '.*?'|grep .*", "", worker)))
assert reported == set(update.PROBLEMS), reported ^ set(update.PROBLEMS)
for reason, (title, _, button, command) in update.PROBLEMS.items():
    backend._state = ["running", "check", "0", "0"]
    (tmp / "state").write_text(f"failed {reason}\n")
    seen(reason, title, "Try again", button)
    assert part("details").property("visible") and bool(button) == bool(command)
for flags, title, main, side, words in (("", "Updated", "", "Look again", "up to date"), (" no-dsnakes restart", "Restart to finish", "Restart now", "Look again", "were skipped"),
                                        (" warning restart", "Updated", "", "Report a problem", "Don't restart yet"), (" no-apps", "Updated", "", "Look again", "store apps")):
    backend._state = ["running", "check", "0", "0"]
    (tmp / "state").write_text(f"done{flags}\n")
    seen("done" + flags.replace(" ", "-"), title, main, side)
    assert words in part("text").property("text")

# --- the service disappears without a word
(tmp / "unit").write_text("failed")
(tmp / "state").write_text("running install 2 6\n")
backend._state, backend._quiet = ["running", "install", "2", "6"], 18
wait(1300)
seen("gone", "The update stopped halfway", "Try again", "Report a problem")

# --- a stale result from before doesn't stop a new look
(tmp / "news").write_text("")
(tmp / "apps").write_text("")
(tmp / "code").write_text("2")
backend.look()
seen("nothing", "Everything is up to date")
(tmp / "code").write_text("1")
backend.look()
seen("offline-look", "Couldn't look for updates", "Update now")
assert not errors, errors
print("update window OK")
