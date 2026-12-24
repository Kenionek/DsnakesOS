#!/usr/bin/env python3
"""Report a problem, and the one message about what's new.   test-report.py [SCREENSHOT_DIR]"""
import importlib.machinery
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")
ROOTFS = Path(__file__).parent.parent / "settings/rootfs"
CONTROL = ROOTFS / "usr/share/dsnakesos/control"
tmp = Path(tempfile.mkdtemp())
for name, body in {"notify-send": f'echo "$*" >> {tmp}/shown', "systemctl": "[ \"$1\" = --user ] || echo 'bad.service loaded failed failed Bad'",
                   "pacman": 'echo "$2 1.0-1"', "plasmashell": "echo plasmashell 6.5"}.items():
    (tmp / name).write_text("#!/bin/bash\n" + body + "\n")
    (tmp / name).chmod(0o755)
os.environ.update(PATH=f"{tmp}:{os.environ['PATH']}", XDG_CONFIG_HOME=str(tmp / "config"), DSNAKESOS_CONTROL=str(CONTROL), QT_QUICK_CONTROLS_STYLE="Basic", LC_ALL="C.UTF-8",
                  PYTHONPATH=str(CONTROL.parent.parent.parent / "lib/dsnakesos"))
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOTFS / "usr/lib/dsnakesos"))
import dsnakes_ui as ui  # noqa: E402
from PySide6.QtCore import QEventLoop, QObject, QTimer, QUrl  # noqa: E402
from PySide6.QtGui import QGuiApplication  # noqa: E402
from PySide6.QtQml import QQmlApplicationEngine  # noqa: E402

# --- what's new: nothing right after setting up, one message after an update, then silence
hello = str(ROOTFS / "usr/bin/dsnakesos-hello")
config = tmp / "config/dsnakesos"
config.mkdir(parents=True)
(config / "welcomed").touch()
newest = json.loads((CONTROL / "whatsnew.json").read_text())[0]["id"]


def sign_in():
    assert subprocess.run([sys.executable, hello, "--first-run"], check=False, timeout=20).returncode == 0
    return (tmp / "shown").read_text().count("something new") if (tmp / "shown").exists() else 0


(config / "seen-news").write_text(newest)
assert sign_in() == 0, "already seen"
(config / "seen-news").write_text("2026-01-01")
assert sign_in() == 1 and (config / "seen-news").read_text() == newest
assert sign_in() == 1, "must be shown once"

# --- the report leaves out who you are
loader = importlib.machinery.SourceFileLoader("report", str(ROOTFS / "usr/bin/dsnakesos-report"))
report = importlib.util.module_from_spec(importlib.util.spec_from_loader("report", loader))
loader.exec_module(report)
real = report.getpass.getuser
report.getpass.getuser = lambda: "robin"
report.socket.gethostname = lambda: "robins-pc"
hidden = report.private(f"{os.path.expanduser('~')}/x robin on robins-pc 192.168.1.20 aa:bb:cc:dd:ee:ff robinson")
assert hidden == "~/x <user> on <this-pc> <address> <address> robinson", hidden
report.getpass.getuser = real

app = QGuiApplication([])
backend = report.Report()
assert "bad.service" in backend.facts and "Kernel: " in backend.facts, backend.facts
errors = []
engine = QQmlApplicationEngine()
engine.warnings.connect(lambda w: errors.extend(x.toString() for x in w))
engine.addImageProvider("icon", ui.Icons())
engine.setInitialProperties({"backend": backend})
engine.load(QUrl.fromLocalFile(str(CONTROL / "Report.qml")))
assert engine.rootObjects(), errors
win = engine.rootObjects()[0]
win.findChild(QObject, "story").setProperty("text", "The sound stops")
loop = QEventLoop()
QTimer.singleShot(400, loop.quit)
loop.exec()
if len(sys.argv) > 1:
    win.grabWindow().save(f"{sys.argv[1]}/report.png")
win.findChild(QObject, "copy").clicked.emit()
assert app.clipboard().text() == "The sound stops\n\n" + backend.facts
assert not errors, errors
print("report and what's new OK")
