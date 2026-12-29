#!/usr/bin/env python3
"""The screensaver: it draws, uses the theme, and the first touch closes it.
Needs PySide6.   test-saver.py [SCREENSHOT]"""
import importlib.machinery
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path

os.environ.update(QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software")
ROOTFS = Path(__file__).resolve().parent.parent / "settings/rootfs/usr"
tmp = Path(tempfile.mkdtemp())
(tmp / "dsnakesos").mkdir()
os.environ.update(XDG_CONFIG_HOME=str(tmp), XDG_RUNTIME_DIR=str(tmp), DSNAKESOS_CONTROL=str(ROOTFS / "share/dsnakesos/control"),
                  DSNAKESOS_RIBBONS=str(ROOTFS / "share/plasma/wallpapers/com.dsnakes.live/contents/ui"))
sys.dont_write_bytecode = True
loader = importlib.machinery.SourceFileLoader("saver", str(ROOTFS / "bin/dsnakesos-saver"))
saver = importlib.util.module_from_spec(importlib.util.spec_from_loader("saver", loader))
loader.exec_module(saver)
assert saver.colours() == "green"
(tmp / "dsnakesos/look.json").write_text(json.dumps({"theme": "gaming"}))
assert saver.colours() == "neon"

from PySide6.QtCore import QPoint, Qt, QTimer  # noqa: E402
from PySide6.QtGui import QGuiApplication  # noqa: E402
from PySide6.QtQuick import QQuickWindow  # noqa: E402, F401  grabWindow
from PySide6.QtTest import QTest  # noqa: E402

seen = {}


def arrive():
    QTest.mouseMove(next(w for w in QGuiApplication.allWindows() if w.title() == "DSnakes"), QPoint(100, 100))


def look():
    QTimer.singleShot(5000, lambda: os._exit(3))  # it did not close, or the test failed
    win = next(w for w in QGuiApplication.allWindows() if w.title() == "DSnakes")
    seen["picture"] = win.grabWindow()
    QTest.mouseMove(win, QPoint(103, 102))
    QTest.qWait(100)
    seen["still there"] = win.isVisible()
    QTest.keyClick(win, Qt.Key.Key_Space)


original = QGuiApplication.exec
QGuiApplication.exec = lambda *_: (QTimer.singleShot(200, arrive), QTimer.singleShot(2500, look), original())[2]
assert saver.show() == 0 and seen["still there"]
picture = seen["picture"]
if len(sys.argv) > 1:
    picture.save(sys.argv[1])
colours = {picture.pixelColor(x, y).name() for x in range(0, picture.width(), 9) for y in range(0, picture.height(), 9)}
assert len(colours) > 60, f"an empty picture: {len(colours)} colours"
print("screensaver OK")
