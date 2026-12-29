#!/usr/bin/env python3
"""Quick settings: the helper with stand-in tools, and the panel. Needs PySide6.
   test-quick.py [SCREENSHOT_DIR]"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

os.environ.update(QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software")
ROOTFS = Path(__file__).resolve().parent.parent / "settings/rootfs"
tmp = Path(tempfile.mkdtemp())
(tmp / "bin").mkdir()
tools = {
    "wpctl": 'case "$1 $2" in "get-volume @DEFAULT_AUDIO_SINK@") echo "Volume: 0.45 [MUTED]";; "get-volume "*) echo "Volume: 0.80";; esac',
    "nmcli": 'case "$*" in *device*) printf "wifi:connected:Home\\\\\\\\: 5G\\nethernet:unavailable:\\nloopback:connected (externally):lo\\n";; *radio) echo enabled;; esac',
    "kreadconfig6": 'case "$*" in *Until*) echo "2099,1,1,0,0,0";; *ColorScheme*) echo DsnakesOSDark;; esac',
    "kwriteconfig6": "", "powerprofilesctl": "echo balanced", "systemctl": "exit 3", "dsnakesos-gamemode": "", "dsnakesos-look": "", "rfkill": ""}
for name, code in tools.items():
    (tmp / "bin" / name).write_text(f'#!/bin/sh\necho "{name} $*" >> {tmp}/log\n{code}\n')
    (tmp / "bin" / name).chmod(0o755)
for name, value in (("BAT0/type", "Battery"), ("BAT0/capacity", "83"), ("BAT0/status", "Discharging"), ("mouse/type", "Battery"), ("mouse/scope", "Device"), ("mouse/capacity", "10")):
    path = tmp / "sys/class/power_supply" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value + "\n")
env = {**os.environ, "PATH": f"{tmp}/bin:{os.environ['PATH']}", "DSNAKESOS_SYS": str(tmp / "sys"), "DBUS_SESSION_BUS_ADDRESS": "unix:path=/none", "DBUS_SYSTEM_BUS_ADDRESS": "unix:path=/none"}


def quick(*args):
    return subprocess.run([sys.executable, "-B", str(ROOTFS / "usr/bin/dsnakesos-quick"), *args], env=env, capture_output=True, text=True, check=False, timeout=20)


now = json.loads(quick("state").stdout)
assert now["volume"] == {"value": 45, "muted": True} and now["microphone"] == {"value": 80, "muted": False}, now
assert now["network"] == {"cable": False, "wifi": {"on": True, "name": "Home: 5G"}}, now["network"]
assert now["battery"] == {"value": 83, "charging": False} and now["quiet"] and not now["game"] and not now["light"] and now["saver"] is False and now["night"] is False
assert now["music"] is None and now["bluetooth"] is None and now["brightness"] is None, "what this PC doesn't have stays away"
(tmp / "log").write_text("")
for args, expected in ((("volume", "150"), "wpctl set-volume @DEFAULT_AUDIO_SINK@ 1.00"), (("sound", "on"), "wpctl set-mute @DEFAULT_AUDIO_SINK@ 0"),
                       (("wifi", "off"), "nmcli radio wifi off"), (("quiet", "off"), "kwriteconfig6 --notify --file plasmanotifyrc --group DoNotDisturb --key Until --delete "),
                       (("saver", "on"), "powerprofilesctl set power-saver"), (("night", "on"), "kwriteconfig6 --notify --file kwinrc --group NightColor --key Active true")):
    done = quick("set", *args)
    assert done.returncode == 0 and expected in (tmp / "log").read_text(), (args, done.stderr, (tmp / "log").read_text())
for wrong in (("volume", "loud"), ("wifi", "; reboot"), ("anything", "on")):
    assert quick("set", *wrong).returncode != 0, wrong

from PySide6.QtCore import QEventLoop, QPoint, Qt, QTimer, QUrl  # noqa: E402
from PySide6.QtGui import QGuiApplication  # noqa: E402
from PySide6.QtQml import QQmlComponent  # noqa: E402
from PySide6.QtQuick import QQuickItem, QQuickView  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

app = QGuiApplication([])
view = QQuickView()
errors, changes, opened = [], [], []
view.engine().warnings.connect(lambda w: errors.extend(x.toString() for x in w))
icon = QQmlComponent(view.engine())
icon.setData(f'import QtQuick\nImage {{ property var name: ""; source: name ? "{(ROOTFS / "usr/share/icons/hicolor/scalable/actions").as_uri()}/" + name + ".svg" : ""; sourceSize: Qt.size(44, 44) }}'.encode(), QUrl())  # a missing one is an error
now["bluetooth"], now["brightness"] = {"on": False, "name": ""}, 60
now["volume"]["muted"] = False
now["music"] = {"title": "Diamond in the dark, the long version of the song", "artist": "Kenionek", "playing": True, "next": True, "previous": False, "cover": ""}
view.setColor("#1a211d")
view.setInitialProperties({"now": now, "icon": icon, "language": "en"})
view.setSource(QUrl.fromLocalFile(str(ROOTFS / "usr/share/plasma/plasmoids/com.dsnakes.quick/contents/ui/QuickView.qml")))
assert view.status() == QQuickView.Status.Ready, view.errors()
root = view.rootObject()
root.change.connect(lambda n, v: changes.append((n, v)))
root.open.connect(opened.append)


def wait(ms=150):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def click(name, across=0.5):
    item = next(i for i in root.findChildren(QQuickItem) + [root] for i in find(root, name))
    spot = item.mapToScene(item.boundingRect().topLeft())
    QTest.mouseClick(view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, QPoint(round(spot.x() + item.width() * across), round(spot.y() + item.height() / 2)))
    wait()


def find(item, name):
    if item.objectName() == name:
        yield item
    for child in item.childItems():
        yield from find(child, name)


view.show()
wait()
view.resize(380, round(root.property("implicitHeight")))
wait()
click("tile-wifi", 0.3)
click("tile-game", 0.3)
click("slide-volume", 0.5)
click("mute-volume")
assert changes == [("wifi", "off"), ("game", "on"), ("volume", "50"), ("sound", "off")], changes
click("music-play")
click("music-next")
assert changes[4:] == [("music", "play"), ("music", "next")], changes
assert not next(find(root, "music-previous")).isVisible()
del changes[4:]
click("more-wifi")
click("do-text")
assert opened == ["systemsettings kcm_networkmanagement", "dsnakesos-text"] and len(changes) == 4, (opened, changes)
if len(sys.argv) > 1:
    view.grabWindow().save(f"{sys.argv[1]}/quick.png")
# A desktop PC: cable, no battery, no brightness
root.setProperty("now", {**now, "network": {"cable": True, "wifi": None}, "battery": None, "brightness": None, "bluetooth": None, "microphone": None, "volume": None, "saver": None, "music": None})
wait()
assert not next(find(root, "music")).isVisible()
assert next(find(root, "tile-cable"), None) and not next(find(root, "tile-wifi"), None)
for part in ({"volume": {"value": v, "muted": False}} for v in (0, 20, 50, 90)):
    root.setProperty("now", {**now, **part})
    wait(30)
for part in ({"battery": {"value": 5, "charging": False}}, {"battery": {"value": 50, "charging": True}}, {"microphone": {"value": 1, "muted": True}}, {"network": {"cable": False, "wifi": None}},
             {"network": {"cable": False, "wifi": {"on": False, "name": ""}}}, {"music": {**now["music"], "playing": False, "previous": True}}):
    root.setProperty("now", {**now, **part})
    wait(30)
root.setProperty("now", {})  # nothing known yet
wait()
for language in ("nl", "de", "fr", "es", "pl"):
    root.setProperty("language", language)
    wait(30)
assert not errors, errors
print("quick OK")
