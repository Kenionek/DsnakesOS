#!/usr/bin/env python3
"""My Games with made-up libraries of Steam, Heroic and Lutris. Needs PySide6.   test-games.py [SCREENSHOT_DIR]"""
import importlib.machinery
import importlib.util
import json
import os
import sqlite3
import sys
import tempfile
import time
from hashlib import sha256
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")
sys.dont_write_bytecode = True
ROOTFS = Path(__file__).resolve().parent.parent / "settings/rootfs"
CONTROL = ROOTFS / "usr/share/dsnakesos/control"
SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
tmp = Path(tempfile.mkdtemp())
home, disk = tmp / "home", tmp / "second disk"
(tmp / "bin").mkdir()
for name, code in {"steam": 0, "xdg-open": 0, "kioclient": 0, "dsnakesos-wine-launch": 0, "dsnakesos-gamemode": 0, "dsnakesos-hello": 0, "dsnakesos-stream": 0, "systemctl": 3}.items():
    (tmp / "bin" / name).write_text(f'#!/bin/bash\necho "{name} $*" >> {tmp}/log\nexit {code}\n')
    (tmp / "bin" / name).chmod(0o755)


def put(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text) if isinstance(text, bytes) else path.write_text(text)


now = int(time.time())
steam = home / ".local/share/Steam"


def manifest(app, name, flags=4):
    return f'"AppState"\n{{\n\t"appid"\t\t"{app}"\n\t"name"\t\t"{name}"\n\t"StateFlags"\t\t"{flags}"\n\t"UserConfig"\n\t{{\n\t\t"language"\t"dutch"\n\t}}\n}}\n'


put(steam / "steamapps/libraryfolders.vdf", f'"libraryfolders"\n{{\n"0"\n{{\n"path" "{steam}"\n}}\n"1"\n{{\n"path" "{disk}"\n"apps" {{ "620" "1" }}\n}}\n}}\n')
put(steam / "steamapps/appmanifest_400.acf", manifest(400, "Hidden \\\"Portal\\\""))
put(steam / "steamapps/appmanifest_1493710.acf", manifest(1493710, "Proton Experimental"))
put(steam / "steamapps/appmanifest_500.acf", manifest(500, "Still downloading", 1026))
put(steam / "steamapps/appmanifest_9.acf", '"AppState" { "appid" "9')  # cut off halfway
put(disk / "steamapps/appmanifest_620.acf", manifest(620, "Castle Builder"))
put(steam / "userdata/77/config/localconfig.vdf", f'"UserLocalConfigStore" {{ "Software" {{ "Valve" {{ "Steam" {{ "apps" {{ "620" {{ "LastPlayed" "{now - 3 * 86400}" "Playtime" "754" }} }} }} }} }} }}')
put(steam / "appcache/librarycache/620/abc/library_600x900.jpg", (CONTROL / "diamond.png").read_bytes())
(home / ".steam").mkdir()
(home / ".steam/steam").symlink_to(steam)  # the same library, not a second one
heroic, art = home / ".config/heroic", "https://cdn.example/a.jpg"
put(heroic / "legendaryConfig/legendary/installed.json", json.dumps({"Fox": {"title": "Fox Racing", "is_dlc": False}, "FoxCar": {"title": "A car", "is_dlc": True}, "bad&x=1": {"title": "Trick"}}))
put(heroic / "store_cache/legendary_library.json", json.dumps({"library": [{"app_name": "Fox", "title": "Fox Racing", "art_square": art}]}))
put(heroic / "images-cache" / sha256(art.encode()).hexdigest(), (CONTROL / "diamond.png").read_bytes())
put(heroic / "gog_store/installed.json", json.dumps({"installed": [{"appName": "1207", "is_dlc": False}]}))
put(heroic / "store_cache/gog_library.json", json.dumps({"games": [{"app_name": "1207", "title": "Old Dungeon"}]}))
put(heroic / "nile_config/nile/installed.json", "not json at all")
put(heroic / "store/timestamp.json", json.dumps({"Fox": {"lastPlayed": "2026-12-01T10:00:00.000Z", "totalPlayed": 45}}))
(home / ".local/share/lutris").mkdir(parents=True)
base = sqlite3.connect(home / ".local/share/lutris/pga.db")
base.execute("CREATE TABLE games (id INTEGER, name TEXT, slug TEXT, lastplayed INTEGER, playtime REAL, runner TEXT, installed INTEGER)")
base.executemany("INSERT INTO games VALUES (?,?,?,?,?,?,?)", [(5, "Space Trader", "space", None, 1.5, "wine", 1), (6, "Gone", "gone", 0, 0, "wine", 0), (7, "Castle Builder", "castle", 0, 0, "steam", 1)])
base.commit()
apps = tmp / "share/applications"
put(apps / "org.kde.kpat.desktop", "[Desktop Entry]\nType=Application\nName=Patience\nExec=kpat %U\nIcon=kpat\nCategories=Qt;KDE;Game;CardGame;\n")
put(apps / "steam.desktop", "[Desktop Entry]\nName=Steam\nExec=steam\nCategories=Game;\n")
put(apps / "Castle Builder.desktop", "[Desktop Entry]\nName=Castle Builder\nExec=steam steam://rungameid/620\nCategories=Game;\n")
put(apps / "calc.desktop", "[Desktop Entry]\nName=Calculator\nExec=kcalc\nCategories=Utility;\n")
put(apps / "broken.desktop", "Name=No header\n")
put(home / "Games/Snake.exe", "MZ")
os.environ.update(HOME=str(home), PATH=f"{tmp}/bin:{os.environ['PATH']}", XDG_CONFIG_HOME=str(tmp / "config"), XDG_DATA_DIRS=str(tmp / "share"), DSNAKESOS_CONTROL=str(CONTROL), QT_QUICK_CONTROLS_STYLE="Basic", LANG="C.UTF-8", LANGUAGE="")
from PySide6.QtCore import QEventLoop, Qt, QTimer, QUrl  # noqa: E402
from PySide6.QtGui import QColor, QGuiApplication, QPalette  # noqa: E402
from PySide6.QtQml import QQmlApplicationEngine  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
sys.path.insert(0, str(ROOTFS / "usr/lib/dsnakesos"))
import dsnakes_ui as ui  # noqa: E402

app = QGuiApplication([])
app.setPalette(QPalette(QColor("#141a17")))
loader = importlib.machinery.SourceFileLoader("dsnakesos_games", str(ROOTFS / "usr/bin/dsnakesos-games"))
module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
loader.exec_module(module)


def until(true, why=""):
    end = time.monotonic() + 8
    while not true():
        assert time.monotonic() < end, "waited too long: " + why
        loop = QEventLoop()
        QTimer.singleShot(40, loop.quit)
        loop.exec()


def find(item, name):
    for child in item.childItems():
        if child.objectName() == name and child.isVisible():
            return child
        found = find(child, name)
        if found:
            return found
    return None


def press(name):
    item = find(win.contentItem(), name)
    assert item, f"no {name}"
    QTest.mouseClick(win, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, item.mapToScene(item.boundingRect().center()).toPoint())


def ran(words):
    until(lambda: (tmp / "log").exists() and words in (tmp / "log").read_text(), words)


def shot(name):
    if SHOTS:
        until(lambda: True)
        win.grabWindow().save(str(SHOTS / f"{name}.png"))


backend = module.Games()
until(lambda: backend.list, "the games")
known = {g["id"]: g for g in backend.list}
mine = {k: v["name"] for k, v in known.items() if not k.startswith("dsnakes:")}
assert mine == {"steam:400": 'Hidden "Portal"', "steam:620": "Castle Builder", "legendary:Fox": "Fox Racing", "gog:1207": "Old Dungeon", "lutris:5": "Space Trader", "app:org.kde.kpat.desktop": "Patience"}, mine
assert len(known) - len(mine) == len(json.loads((CONTROL / "games.json").read_text()))
assert all((ROOTFS / f"usr/share/icons/hicolor/scalable/apps/{g['icon']}.svg").is_file() for k, g in known.items() if k.startswith("dsnakes:")), "every game has its picture"
castle, fox = known["steam:620"], known["legendary:Fox"]
assert castle["minutes"] == 754 and castle["days"] == 3 and castle["picture"].endswith("library_600x900.jpg"), castle
assert fox["minutes"] == 45 and fox["from"] == "Epic" and fox["picture"].startswith("file://") and known["lutris:5"]["minutes"] == 90, fox

engine = QQmlApplicationEngine()
engine.addImageProvider("icon", ui.Icons())
ui.speak(engine)
warnings = []
engine.warnings.connect(lambda found: warnings.extend(w.toString() for w in found))
engine.setInitialProperties({"backend": backend})
engine.load(QUrl.fromLocalFile(str(CONTROL / "Games.qml")))
assert engine.rootObjects(), "the window"
win = engine.rootObjects()[0]
until(lambda: find(win.contentItem(), "grid").property("count") == len(known))
time.sleep(0.3)
shot("games")
# Type and Enter plays the first one found
for letter in "castle":
    QTest.keyClick(win, letter)
until(lambda: find(win.contentItem(), "grid").property("count") == 1)
QTest.keyClick(win, Qt.Key.Key_Return)
ran("steam steam://rungameid/620")
QTest.keyClick(win, Qt.Key.Key_Escape)
press("group-Epic")
press("game-legendary:Fox")
ran("xdg-open heroic://launch?appName=Fox&runner=legendary")
backend.play("lutris:5")
ran("xdg-open lutris:rungameid/5")
backend.play("app:org.kde.kpat.desktop")
ran(f"kioclient exec {apps}/org.kde.kpat.desktop")
press("mode")
ran("dsnakesos-gamemode")
# Favourites, hidden ones and a Windows game of your own are there next time
backend.like("steam:400")
backend.hide("gog:1207")
backend.add(QUrl.fromLocalFile(str(home / "Games/Snake.exe")))
backend.add(QUrl.fromLocalFile(str(home / "Games/notes.txt")))
until(lambda: any(g["own"] for g in backend.list), "your own game")
again = module.Games()
until(lambda: again.list)
kept = {g["id"]: g for g in again.list}
own = f"own:{home}/Games/Snake.exe"
assert kept["steam:400"]["liked"] and kept["gog:1207"]["hidden"] and kept[own]["name"] == "Snake" and kept["steam:620"]["days"] == 0 and not any("notes" in k for k in kept)
press("group-all")
shot("games-mine")
again.play(own)
ran(f"dsnakesos-wine-launch {home}/Games/Snake.exe")
again.forget(own)
until(lambda: not any(g["own"] for g in again.list))
assert (home / "Games/Snake.exe").exists(), "only the list forgets it"
# Damaged memory is no reason not to start
(tmp / "config/dsnakesos/games.json").write_text('{"favourites": 5, "played": [1]')
assert module.games.memory()["favourites"] == []
bad = [w for w in warnings if "icon" not in w and "Dialogs" not in w]
assert not bad, bad
print("my games OK")
os._exit(0)
