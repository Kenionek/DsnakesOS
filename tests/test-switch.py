#!/usr/bin/env python3
"""For people who come from Windows: better answers for installers, Office files,
websites as apps and cloud drives.   test-switch.py [SCREENSHOT_DIR]"""
import importlib.machinery
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")
ROOTFS = Path(__file__).parent.parent / "settings/rootfs"
BIN, CONTROL = ROOTFS / "usr/bin", ROOTFS / "usr/share/dsnakesos/control"
tmp = Path(tempfile.mkdtemp())
(tmp / "bin").mkdir()
home = tmp / "home"
home.mkdir()


def fake(name, body):
    (tmp / "bin" / name).write_text("#!/bin/bash\n" + body + "\n")
    (tmp / "bin" / name).chmod(0o755)


for name in ("wine", "wineboot", "xdg-open", "konsole", "notify-send", "dsnakesos-control", "systemctl", "ark", "sudo"):
    fake(name, f'echo "{name} $*" >> {tmp}/log')
fake("pacman", "echo gimp")
fake("flatpak", "exit 1")
fake("fusermount3", "true")
fake("dsnakesos-instead", f'[ "$1" = --known ] && exec {sys.executable} {BIN}/dsnakesos-instead "$@"; echo "instead $*" >> {tmp}/log')
fake("dsnakesos-wine-launch", f'echo "launch $*" >> {tmp}/log')
fake("rclone", f"""echo "rclone $*" >> {tmp}/log
case "$1 $2" in
  "listremotes "*) cat {tmp}/remotes 2>/dev/null;;
  "config create") [ -e {tmp}/refuse ] && exit 1; echo "$3:" >> {tmp}/remotes;;
  "config delete") sed -i "/^$3:/d" {tmp}/remotes 2>/dev/null; true;;
  "config file") touch {tmp}/rclone.conf; echo "Configuration file is stored at:"; echo {tmp}/rclone.conf;;
esac""")
os.environ.update(PATH=f"{tmp}/bin:/usr/bin:/bin", HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"), XDG_DATA_HOME=str(home / ".local/share"),
                  DSNAKESOS_CONTROL=str(CONTROL), QT_QUICK_CONTROLS_STYLE="Basic", DSNAKESOS_CLOUD_WAIT="0")
os.environ.pop("WINEPREFIX", None)
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOTFS / "usr/lib/dsnakesos"))
import dsnakes_ui as ui  # noqa: E402
from PySide6.QtCore import QEventLoop, QPoint, QPointF, Qt, QTimer, QUrl  # noqa: E402
from PySide6.QtGui import QColor, QGuiApplication, QPalette  # noqa: E402
from PySide6.QtQml import QQmlApplicationEngine  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402


def log():
    text = (tmp / "log").read_text() if (tmp / "log").exists() else ""
    (tmp / "log").unlink(missing_ok=True)
    return text


def program(name):
    loader = importlib.machinery.SourceFileLoader(name.replace("-", "_"), str(BIN / name))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(module)
    return module


# --- the data: every answer leads somewhere, every offered app exists in Hello's list
known = json.loads((CONTROL / "known.json").read_text())
offered = {a["name"] for g in json.loads((CONTROL / "apps.json").read_text()) for a in g["apps"]}
for k in known:
    re.compile(k["match"])
    assert k["text"] and any(x in k for x in ("get", "own", "web", "run")), k
    assert k.get("get") is None or k["get"] in offered, k
    assert k.get("web", "https://").startswith("https://"), k
assert "discord" not in json.dumps(known).lower()

shots = sys.argv[1] if len(sys.argv) > 1 else None
sys.argv = sys.argv[:1]
instead = program("dsnakesos-instead")
for file, want in {"ChromeSetup.exe": "Google Chrome", "SteamSetup.exe": "Steam", "OfficeSetup.exe": "Microsoft Office: Word, Excel, PowerPoint", "SpotifySetup.exe": "Spotify", "7z2408-x64.exe": "WinRAR and 7-Zip",
                   "npp.8.7.Installer.x64.exe": "Notepad and Notepad++", "EpicInstaller-17.2.0.msi": "Epic Games, GOG and Amazon Games", "Install VALORANT.exe": "Valorant", "OBS-Studio-31.0-Windows-Installer.exe": "OBS Studio",
                   "Photoshop_Set-Up.exe": "Adobe Photoshop", "vlc-3.0.21-win64.exe": "VLC", "566.36-desktop-win10-win11-64bit-international-dch-whql.exe": "GeForce Experience and NVIDIA drivers",
                   "MyGame.exe": None, "setup.exe": None, "game-installer.exe": None, "Steam.exe": None, "obsession.exe": None, "chrome.exe": None}.items():
    got = instead.match("/downloads/" + file)
    assert (got and got["windows"]) == want, (file, got)
assert instead.match("/home/x/.wine/drive_c/users/x/SteamSetup.exe") is None

# --- double-click
(home / ".wine").mkdir()
(home / ".wine/system.reg").touch()
for file in ("SteamSetup.exe", "My Game.exe", "tool.msi"):
    (tmp / file).touch()


def click(*args):
    subprocess.run(["sh", str(BIN / "dsnakesos-wine-launch"), *args], check=True, timeout=20)
    return log()


assert click(str(tmp / "SteamSetup.exe")) == f"instead {tmp}/SteamSetup.exe\n"
assert click("--anyway", str(tmp / "SteamSetup.exe")) == "wine ./SteamSetup.exe\n"
assert click(str(tmp / "My Game.exe")) == "wine ./My Game.exe\n"
assert click(str(tmp / "tool.msi")) == "wine msiexec /i tool.msi\n"

# --- Office files
everything, os.environ["PATH"] = os.environ["PATH"], f"{tmp}/bin"  # this PC may have LibreOffice itself
assert instead.open_document(["/x/a.docx"]) is False
os.environ["PATH"] = everything
fake("libreoffice", f'echo "libreoffice $*" >> {tmp}/log')
subprocess.run([sys.executable, str(BIN / "dsnakesos-instead"), "--document", str(tmp / "a b.docx")], check=True, timeout=20)

app = QGuiApplication([])
palette = QPalette()
for role, colour in ((QPalette.ColorRole.Window, "#161a18"), (QPalette.ColorRole.WindowText, "#ecefed"), (QPalette.ColorRole.Highlight, "#4caf50")):
    palette.setColor(role, QColor(colour))
app.setPalette(palette)
errors = []


def wait(ms=80):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def until(done, what):
    for _ in range(60):
        if done():
            return
        wait()
    raise AssertionError(what)


until(lambda: (tmp / "log").exists(), "document not opened")
assert log() == f"libreoffice {tmp}/a b.docx\n"


def window(qml, backend):
    engine = QQmlApplicationEngine()
    engine.warnings.connect(lambda w: errors.extend(x.toString() for x in w if "image://icon/" not in x.toString()))
    engine.addImageProvider("icon", ui.Icons())
    engine.setInitialProperties({"backend": backend})
    engine.load(QUrl.fromLocalFile(str(CONTROL / qml)))
    assert engine.rootObjects(), errors
    wait(200)
    return engine, engine.rootObjects()[0]


def find(root, name):
    for child in root.childItems():
        found = child if child.objectName() == name and child.isVisible() else find(child, name)
        if found:
            return found
    return None


def press(win, name):
    until(lambda: find(win.contentItem(), name), f"no {name}")
    thing = find(win.contentItem(), name)
    at = thing.mapToScene(QPointF(thing.width() / 2, thing.height() / 2))
    QTest.mouseClick(win, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, QPoint(round(at.x()), round(at.y())))
    wait()


def shot(win, name):
    wait(200)
    if shots:
        win.grabWindow().save(f"{shots}/{name}.png")


def answers(text):
    until(lambda: (tmp / "log").exists() and text in (tmp / "log").read_text(), f"never: {text}")
    log()


path = str(tmp / "Photoshop_Set-Up.exe")
one = instead.Instead(path, instead.match(path))
engine, win = window("Instead.qml", one)
until(lambda: "GIMP" in one.installed, "installed apps not found")
assert not find(win.contentItem(), "get").isEnabled()
shot(win, "instead-one")
press(win, "web")
answers("xdg-open https://photoshop.adobe.com/")
press(win, "anyway")
answers(f"launch --anyway {path}")

whole = instead.Instead()
engine2, win2 = window("Instead.qml", whole)
shot(win2, "instead-list")
find(win2.contentItem(), "find").setProperty("text", "chrome")
wait()
press(win2, "get")
answers("flatpak install flathub com.google.Chrome")
find(win2.contentItem(), "find").setProperty("text", "7-zip")
wait()
press(win2, "have")
answers("ark")
find(win2.contentItem(), "find").setProperty("text", "nothing like this")
shot(win2, "instead-none")

# --- websites as apps
webapps = program("dsnakesos-webapps")
assert webapps.address("www.example.com") == "https://www.example.com/"
for bad in ("http://example.com", "file:///etc/passwd", "javascript:alert(1)", "https://a.com/$(id)", "https://a.com/%f", "https://user@a.com", "example", "https://a.com/x y", "https://a.com/\nExec=evil"):
    assert webapps.address(bad) is None, bad
sites = webapps.Webapps()
engine3, win3 = window("Webapps.qml", sites)
press(win3, "ready")
apps = home / ".local/share/applications"
social = (apps / "dsnakes-web-social-dsnakes-com.desktop").read_text()
assert "Icon=dsnakes-social\n" in social and "Exec=dsnakesos-webapps open https://social.dsnakes.com/\n" in social
find(win3.contentItem(), "name").setProperty("text", "My\nExec=evil")
find(win3.contentItem(), "url").setProperty("text", "www.example.com/app")
press(win3, "add")
mine = (apps / "dsnakes-web-www-example-com-app.desktop").read_text()
assert mine.count("\nExec=") == 1 and "Exec=dsnakesos-webapps open https://www.example.com/app\n" in mine, mine
assert (home / ".local/share/dsnakesos-webapps/www-example-com-app.png").stat().st_size > 500
shot(win3, "webapps")
os.environ["PATH"] = f"{tmp}/bin"  # this PC may have a browser itself
assert webapps.open_site("https://www.example.com/") == 0
os.environ["PATH"] = everything
answers("xdg-open https://www.example.com/")
fake("chromium", f'echo "chromium $*" >> {tmp}/log')
webapps.open_site("https://www.example.com/")
answers("chromium --app=https://www.example.com/")
def command(*args):
    done = subprocess.run([sys.executable, str(BIN / "dsnakesos-webapps"), *args], capture_output=True, check=False, timeout=20, env={**os.environ, "PYTHONPATH": os.pathsep.join([str(ROOTFS / "usr/lib/dsnakesos"), *sys.path])})
    return done.returncode


assert command("has", "https://restream.io/") == 1 and command("add", "Restream", "https://restream.io/") == 0 and command("has", "https://restream.io/") == 0
assert command("add", "Bad", "file:///etc/passwd") == 1 and command("has", "nonsense") == 1
sites.remove("dsnakes-web-restream-io.desktop")
(apps / "other.desktop").write_text("keep")
sites.remove("../../evil")
sites.remove("other.desktop")
sites.remove("dsnakes-web-www-example-com-app.desktop")
assert sorted(p.name for p in apps.iterdir()) == ["dsnakes-web-social-dsnakes-com.desktop", "other.desktop"]
assert not list((home / ".local/share/dsnakesos-webapps").iterdir())


# --- cloud drives
def cloud(*args, say=""):
    done = subprocess.run(["bash", str(BIN / "dsnakesos-cloud"), *args], input=say, capture_output=True, text=True, check=False, timeout=20)
    return done.returncode, done.stdout, log()


(tmp / "refuse").touch()
code, said, did = cloud("add", "onedrive")
assert code == 1 and "Nothing was changed" in said and "systemctl" not in did and not (home / "OneDrive").exists()
(tmp / "refuse").unlink()
(home / "OneDrive").mkdir()
(home / "OneDrive/mine.txt").touch()
code, said, did = cloud("add", "onedrive")
assert code == 1 and "already a folder" in said and "config create" not in did
(home / "OneDrive/mine.txt").unlink()
code, said, did = cloud("add", "onedrive")
assert code == 0 and "enable --now dsnakesos-cloud@OneDrive.service" in did and "rclone config create OneDrive onedrive" in did, (said, did)
assert oct((tmp / "rclone.conf").stat().st_mode & 0o777) == "0o600"
assert cloud("add", "drive")[0] == 0 and (home / "GoogleDrive").is_dir()
code, said, did = cloud("remove", say="n\ny\n")
assert "disable --now dsnakesos-cloud@GoogleDrive.service" in did and "delete OneDrive" not in did and (home / "OneDrive").is_dir() and not (home / "GoogleDrive").exists(), did
assert not errors, errors
print("switching from Windows OK")
