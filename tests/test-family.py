#!/usr/bin/env python3
"""DSnakes Family with a stand-in child. Needs PySide6.   test-family.py [SCREENSHOT_DIR]"""
import datetime
import importlib.machinery
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")
ROOTFS = Path(__file__).resolve().parent.parent / "settings/rootfs"
sys.dont_write_bytecode = True
tmp = Path(tempfile.mkdtemp())
(tmp / "bin").mkdir()
for path in ("usr/bin/steam", "usr/bin/firefox"):
    (tmp / "root" / path).parent.mkdir(parents=True, exist_ok=True)
    (tmp / "root" / path).write_text("app")


def stub(name, text):
    (tmp / "bin" / name).write_text(f'#!/bin/bash\necho "{name} $*" >> {tmp}/log\n{text}\n')
    (tmp / "bin" / name).chmod(0o755)


for name in ("runuser", "systemctl", "setfacl", "kcmshell6", "notify-send"):
    stub(name, "")
stub("loginctl", f'case "$1" in list-sessions) echo "3 1001 kid seat0";; show-session) echo Name=kid; echo Active=yes; echo Class=user; echo LockedHint=$(cat {tmp}/locked 2>/dev/null || echo no);; esac')
os.environ.update(PATH=f"{tmp}/bin:{os.environ['PATH']}", DSNAKESOS_TEST="1", DSNAKESOS_FAMILY_ROOT=str(tmp / "root"), XDG_CONFIG_HOME=str(tmp / "config"), LC_ALL="C.UTF-8",
                  DSNAKESOS_CONTROL=str(ROOTFS / "usr/share/dsnakesos/control"), QT_QUICK_CONTROLS_STYLE="Basic")
sys.path.insert(0, str(ROOTFS / "usr/lib/dsnakesos"))


def program(path):
    loader = importlib.machinery.SourceFileLoader(path.name.replace("-", "_"), str(path))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(module)
    return module


family = program(ROOTFS / "usr/lib/dsnakesos/family")
family.children = lambda: [{"user": "kid", "name": "Sam", "uid": 1001}]


def log():
    text = (tmp / "log").read_text() if (tmp / "log").exists() else ""
    (tmp / "log").write_text("")
    return text


def refused(call, *args):
    try:
        call(*args)
    except (SystemExit, ValueError):
        return True
    return False


rule = {"school": 3, "weekend": 120, "from": 7, "until": 20, "block": ["games"]}
thursday = datetime.datetime(2026, 12, 24, 16, 0)
# --- how much is left ------------------------------------------------------------
assert family.left(rule, {"used": 1}, thursday) == 2
assert family.left(rule, {}, thursday.replace(day=26)) == 120, "the weekend has its own time"
assert family.left(rule, {}, thursday.replace(day=26, hour=19, minute=50)) == 10, "bedtime comes first"
assert family.left(rule, {}, thursday.replace(hour=21)) == 0 == family.left(rule, {}, thursday.replace(hour=6))
assert family.left(rule, {"free_until": thursday.replace(hour=21, minute=10).timestamp()}, thursday.replace(hour=21)) == 11
assert family.left({**rule, "school": -1, "from": 0, "until": 24}, {"used": 900}, thursday) is None
# --- only sensible rules, and only for a child ---------------------------------------
for bad in ({"school": 99999}, {"from": 20, "until": 8}, {"weekend": "60"}, {"until": None}, {"school": True}):
    assert refused(family.clean, {**rule, **bad}), bad
assert family.clean({**rule, "block": ["games", "../x"], "more": 1}) == rule
assert refused(family.change, ["set", "root", json.dumps(rule)]) and refused(family.change, ["set"])
family.change(["set", "kid", json.dumps(rule)])
said = log()
assert f"setfacl -m u:kid:--- {tmp}/root/usr/bin/steam" in said and "firefox" not in said and "enable --now dsnakesos-family.timer" in said, said
assert family.read(family.STATE)["people"]["kid"]["used"] == 0, "changing the rules isn't using the PC"
# --- the minutes go by --------------------------------------------------------------
minute = lambda n: thursday + datetime.timedelta(minutes=n)  # noqa: E731
family.tick(minute(1))
assert "tell 2" in (said := log()) and "lock-session" not in said and "setfacl" not in said, said
(tmp / "locked").write_text("yes")
family.tick(minute(2))
assert family.read(family.STATE)["people"]["kid"]["used"] == 1, "a locked screen doesn't count"
(tmp / "locked").unlink()
log()
family.tick(minute(3))
assert "tell 1" in log()
for n in range(4, 7):
    family.tick(minute(n))
    assert "lock-session 3" in (said := log()) and "terminate" not in said, said
family.tick(minute(7))
assert "terminate-session 3" in log(), "who keeps unlocking is signed out"
family.tick(minute(60 * 24))
assert family.read(family.STATE)["people"]["kid"]["used"] == 1 and "lock-session" not in log(), "a new day"
# --- an update replaces the program: closed again ----------------------------------------
steam = tmp / "root/usr/bin/steam"
steam.unlink()
steam.write_text("newer")
family.tick(minute(60 * 24 + 1))
assert "setfacl -m u:kid:---" in log()
family.change(["more", "kid"])
assert family.read(family.STATE)["people"]["kid"]["free_until"] > time.time() + 1700
family.change(["off", "kid"])
said = log()
assert "setfacl -x u:kid" in said and "disable --now dsnakesos-family.timer" in said and not family.read(family.RULES), said
# --- the window ------------------------------------------------------------------------
window = program(ROOTFS / "usr/bin/dsnakesos-family")
window.family.children = family.children
stub("pkexec", "")
ui = window.ui
from PySide6.QtCore import QEventLoop, QObject, QTimer, QUrl  # noqa: E402
from PySide6.QtGui import QGuiApplication  # noqa: E402
from PySide6.QtQml import QQmlApplicationEngine  # noqa: E402

app = QGuiApplication([])
words = ui.Words(os.environ.get("SHOW", "en"))
app.installTranslator(words)


def wait(ms=300):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def find(item, name):
    for i in item.childItems():
        if i.objectName() == name and i.isVisible():
            return i
        if (found := find(i, name)) is not None:
            return found
    return None


warnings = []


def opened():
    backend, engine = window.Family(), QQmlApplicationEngine()
    engine.warnings.connect(lambda w: warnings.extend(x.toString() for x in w))
    engine.addImageProvider("icon", ui.Icons())
    engine.setInitialProperties({"backend": backend})
    engine.load(QUrl.fromLocalFile(str(ROOTFS / "usr/share/dsnakesos/control/Family.qml")))
    assert engine.rootObjects(), warnings
    wait()
    return backend, engine, engine.rootObjects()[0]


def shot(win, name):
    if len(sys.argv) > 1:
        Path(sys.argv[1]).mkdir(parents=True, exist_ok=True)
        win.grabWindow().save(f"{sys.argv[1]}/{name}.png")


backend, engine, win = opened()
root = win.contentItem()
find(find(root, "school"), "extra").clicked.emit()
find(find(root, "until"), "less").clicked.emit()
flip = find(find(root, "block-games"), "flip")
flip.toggle()
flip.toggled.emit()
wait()
shot(win, "family-new")
find(root, "save").clicked.emit()
wait(600)
said = log()
assert '/family set kid {"school": 75, "weekend": 120, "from": 7, "until": 19, "block": ["games"]}' in said, said
assert win.findChild(QObject, "said").property("visible")
win.findChild(QObject, "said").close()
family.write(family.RULES, {"kid": {**rule, "school": 90, "until": 24, "from": 0, "weekend": 90}})
family.write(family.STATE, {"people": {"kid": {"day": datetime.date.today().isoformat(), "used": 34}}})
backend.changed.emit()
wait()
assert find(root, "today").property("text").endswith("34 min") and find(root, "save") is None
shot(win, "family")
find(root, "more").clicked.emit()
wait(600)
assert "/family more kid" in log()
backend.setFilter(True)
wait(600)
assert "/admin family-dns-on" in log()
win.close()
window.family.children = lambda: []
backend2, engine2, win2 = opened()
find(win2.contentItem(), "accounts").clicked.emit()
wait()
assert "kcm_users" in log()
shot(win2, "family-none")
bad = [w for w in warnings if "image://" not in w and "QQuickImage" not in w]
assert not bad, bad
shutil.rmtree(tmp)
print("family OK")
sys.stdout.flush()
os._exit(0)
