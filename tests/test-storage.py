#!/usr/bin/env python3
"""DSnakes Storage on a made-up home folder.   Needs PySide6.   test-storage.py [SCREENSHOT_DIR]"""
import atexit
import importlib.machinery
import importlib.util
import os
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOTFS = Path(__file__).resolve().parent.parent / "settings/rootfs"
CONTROL = ROOTFS / "usr/share/dsnakesos/control"
sys.dont_write_bytecode = True
tmp = Path(tempfile.mkdtemp())
home = tmp / "home"
atexit.register(shutil.rmtree, tmp, ignore_errors=True)  # almost 1 GB
(tmp / "bin").mkdir()
os.environ.update(QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software", DSNAKESOS_CONTROL=str(CONTROL), HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"),
                  PATH=f"{tmp}/bin:{os.environ['PATH']}", LC_ALL="C.UTF-8", LANG="C.UTF-8")
sys.path.insert(0, str(ROOTFS / "usr/lib/dsnakesos"))
# Stand-ins that do what the real ones do, and write down how they were asked
(tmp / "bin/kioclient").write_text(f'''#!{sys.executable}
import os, sys, urllib.parse
open("{tmp}/asked", "a").write(" ".join(sys.argv[1:]) + "\\n")
source = urllib.parse.unquote(sys.argv[3].removeprefix("file:"))
os.rename(source, "{home}/.local/share/Trash/files/" + os.path.basename(source))
''')
(tmp / "bin/ktrash6").write_text(f'#!/bin/sh\n[ "$1" = --empty ] && rm -rf "{home}/.local/share/Trash/files" && mkdir "{home}/.local/share/Trash/files"\n')
for name in ("dolphin", "dsnakesos-control"):
    (tmp / "bin" / name).write_text(f'#!/bin/sh\necho "{name} $*" >> "{tmp}/asked"\n')
for f in (tmp / "bin").iterdir():
    f.chmod(0o755)


def put(path, megabytes, days=0):
    path = home / path
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        if megabytes:
            os.posix_fallocate(f.fileno(), 0, megabytes * 10**6)
    os.utime(path, (time.time() - days * 86400,) * 2)
    return str(path)


put(".config/user-dirs.dirs", 0)
(home / ".config/user-dirs.dirs").write_text('# x\nXDG_DOWNLOAD_DIR="$HOME/Pobrane"\nXDG_VIDEOS_DIR="$HOME/Videos"\nXDG_DESKTOP_DIR="$HOME/"\n')
film = put("Videos/A holiday # 100%.mp4", 300, 400)
setup = put("Pobrane/setup.exe", 80, 200)
put("Pobrane/new.zip", 20)
put("Projects/disk.img", 60, 3)
put(".local/share/Steam/steamapps/game.pak", 400)
put(".local/share/app/data", 30)
put(".local/share/Trash/files/gone", 10)
put(".cache/thumbnails/large/a.png", 5)
os.link(film, home / "Videos/again.mp4")
(home / "Videos/link").symlink_to("/usr/bin/env")
(home / "loop").symlink_to(home)

loader = importlib.machinery.SourceFileLoader("storage", str(ROOTFS / "usr/bin/dsnakesos-storage"))
storage = importlib.util.module_from_spec(importlib.util.spec_from_loader("storage", loader))
loader.exec_module(storage)

import dsnakes_ui as ui  # noqa: E402
from PySide6.QtCore import QEventLoop, QTimer, QUrl  # noqa: E402
from PySide6.QtGui import QColor, QGuiApplication, QPalette  # noqa: E402
from PySide6.QtQml import QQmlApplicationEngine  # noqa: E402
from PySide6.QtQuick import QQuickItem  # noqa: E402, F401

app = QGuiApplication([])
palette = QPalette()
for role, colour in ((QPalette.ColorRole.Window, "#161a18"), (QPalette.ColorRole.WindowText, "#eceff0"), (QPalette.ColorRole.Highlight, "#4caf50")):
    palette.setColor(role, QColor(colour))
app.setPalette(palette)


def wait(ms):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def until(true, what):
    for _ in range(100):
        if true():
            return
        wait(50)
    raise SystemExit(f"never happened: {what}")


# A real old download has an old change time too; a test can't set that one
storage.OLD = -1
real = storage.measure
storage.measure = lambda *a: (lambda s, b, o: (s, b, [r for r in o if r["days"] > 90]))(*real(*a))
backend = storage.Storage()
until(lambda: not backend.busy, "the first look")
size = {p["name"]: round(p["size"] / 10**6) for p in backend.parts}
assert abs(size["Videos"] - 300) < 3, f"a file with two names counts once, a link not at all: {size}"
assert abs(size["Downloads"] - 100) < 3 and abs(size["Games"] - 400) < 3 and abs(size["Trash"] - 10) < 2, size
assert abs(size["Other files"] - 60) < 3 and abs(size["Apps and settings"] - 35) < 3 and "Desktop" not in size, size
assert [r["name"] for r in backend.big][1:] == ["setup.exe", "disk.img"] and backend.big[0]["size"] > 299e6, backend.big
assert [r["name"] for r in backend.old] == ["setup.exe"] and backend.old[0]["folder"] == "~/Pobrane"

errors = []
engine = QQmlApplicationEngine()
engine.warnings.connect(lambda found: errors.extend(e.toString() for e in found))
engine.addImageProvider("icon", ui.Icons())
engine.setInitialProperties({"backend": backend, "page": "disk"})
engine.load(QUrl.fromLocalFile(str(CONTROL / "Storage.qml")))
assert engine.rootObjects(), errors
win = engine.rootObjects()[0]


def item(name):
    todo = [win.contentItem()]
    while todo:
        found = todo.pop()
        if found.objectName() == name and found.isVisible():
            return found
        todo += found.childItems()
    raise SystemExit(f"not on the page: {name}")


def shot(name):
    wait(250)
    if len(sys.argv) > 1:
        win.grabWindow().save(f"{sys.argv[1]}/{name}.png")


shot("storage")
win.setProperty("page", "files")
shot("storage-files")
# Only what is ticked goes, and to the trash
assert not item("trash").property("enabled")
picture = backend.big[0]["path"]
backend.trash([str(home / ".config/user-dirs.dirs"), "/etc/passwd"])
wait(200)
assert not (tmp / "asked").exists() and (home / ".config/user-dirs.dirs").exists(), "only files from the lists"
item("file-" + Path(picture).name).clicked.emit()
shot("storage-chosen")
item("trash").clicked.emit()
until(lambda: len(backend.big) == 2, "the file moves")
assert not os.path.exists(picture) and "%20" in (tmp / "asked").read_text() or "again" in picture, (tmp / "asked").read_text()
assert backend.inTrash > 300e6 and win.property("picked").toVariant() == []
win.setProperty("page", "old")
wait(100)
item("file-setup.exe")
shot("storage-old")
win.setProperty("page", "clean")
shot("storage-clean")
# Emptying asks first
item("clean-empty").clicked.emit()
wait(300)
ask = win.findChild(object, "ask")
assert ask.property("opened") and backend.inTrash > 300e6
ask.close()
backend.emptyTrash()
until(lambda: backend.inTrash == 0 and not backend.busy, "the trash is empty")
assert os.path.exists(setup) and backend.thumbs > 4e6
item("clean-thumbs").clicked.emit()
until(lambda: backend.thumbs == 0 and not backend.busy, "the previews are gone")
item("clean-packages").clicked.emit()
backend.open("Downloads")
until(lambda: "Pobrane" in (tmp / "asked").read_text() and "--find Clean up" in (tmp / "asked").read_text(), "other windows open")
# When a tool is missing it says so
said = []
backend.message.connect(said.append)
(tmp / "bin/ktrash6").write_text("#!/bin/sh\nexit 1\n")
backend.emptyTrash()
until(lambda: said and not backend.busy, "a message")
win.close()
errors = [e for e in errors if "image://" not in e]
assert not errors, errors
page = (CONTROL / "Storage.qml").read_text()
for name in {p[2] for p in storage.places()} | {"settings", "folder", "chip"} | set(re.findall(r'id: "(?:empty|thumbs|packages)", icon: "([a-z-]+)"', page)):
    assert (ROOTFS / f"usr/share/icons/hicolor/scalable/actions/dsnakes-sym-{name}.svg").is_file(), name
print("storage OK")
