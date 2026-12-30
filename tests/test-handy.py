#!/usr/bin/env python3
"""DSnakes Notes, Fix and Recorder with stand-ins for the system. Needs PySide6 and ffmpeg.
   test-handy.py [SCREENSHOT_DIR]"""
import atexit
import importlib.machinery
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

ROOTFS = Path(__file__).resolve().parent.parent / "settings/rootfs"
CONTROL = ROOTFS / "usr/share/dsnakesos/control"
sys.dont_write_bytecode = True
tmp = Path(tempfile.mkdtemp())
atexit.register(shutil.rmtree, tmp, ignore_errors=True)
home = tmp / "home"
for d in ("home/.config", "bin", "run", "trash", "sys/class/bluetooth/hci0"):
    (tmp / d).mkdir(parents=True)
REAL_FFMPEG = shutil.which("ffmpeg")
os.environ.update(QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software", DSNAKESOS_CONTROL=str(CONTROL), HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"), XDG_RUNTIME_DIR=str(tmp / "run"),
                  DSNAKESOS_SYS=str(tmp / "sys"), TMPDIR=str(tmp / "run"), PATH=f"{tmp}/bin:{os.environ['PATH']}", LC_ALL="C.UTF-8", LANG="C.UTF-8", TZ="Europe/Amsterdam")
os.umask(0o077)  # as the programs do when they start
time.tzset()
sys.path.insert(0, str(ROOTFS / "usr/lib/dsnakesos"))
(home / ".config/user-dirs.dirs").write_text('XDG_DOCUMENTS_DIR="$HOME/Dokumenty"\nXDG_MUSIC_DIR="$HOME/Muzyka"\n')


def stand_in(name, code):
    (tmp / "bin" / name).write_text(code)
    (tmp / "bin" / name).chmod(0o755)


# One stand-in for all system programs: answers from a file, and writes down what was asked
(tmp / "answers").write_text("{}")
ANSWER = f'''#!{sys.executable}
import json, os, sys
said = " ".join([os.path.basename(sys.argv[0]), *sys.argv[1:]])
with open("{tmp}/asked", "a") as f: f.write(said + "\\n")
for start, (code, text) in json.load(open("{tmp}/answers")).items():
    if said.startswith(start):
        print(text); sys.exit(code)
'''
for name in ("systemctl", "systemd-run", "busctl", "notify-send", "nmcli", "rfkill", "timedatectl", "pactl", "pw-play", "bluetoothctl", "lpstat", "cupsenable", "cancel", "kcmshell6", "xdg-open", "dolphin", "dsnakesos-control",
             "dsnakesos-tasks", "dsnakesos-hello", "dsnakesos-help", "dsnakesos-notes", "kbuildsycoca6"):
    stand_in(name, ANSWER)
stand_in("kioclient", f'''#!{sys.executable}
import os, sys, urllib.parse
source = urllib.parse.unquote(sys.argv[3].removeprefix("file:"))
os.rename(source, "{tmp}/trash/" + os.path.basename(source))
''')
# A microphone that hums
stand_in("ffmpeg", f'''#!{sys.executable}
import sys
a = sys.argv[1:]
i = a.index("pulse")
open("{tmp}/asked", "a").write("ffmpeg " + a[i + 2] + "\\n")
a[i - 1:i + 3] = ["-re", "-f", "lavfi", "-i", "sine=440"]
import os
os.execv("{REAL_FFMPEG}", ["ffmpeg", *a])
''')


def system(table):
    (tmp / "answers").write_text(json.dumps({k: v if isinstance(v, (list, tuple)) else (0, v) for k, v in table.items()}))


def asked():
    try:
        return (tmp / "asked").read_text()
    except OSError:
        return ""


def program(name):
    loader = importlib.machinery.SourceFileLoader(name, str(ROOTFS / f"usr/bin/dsnakesos-{name}"))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(name, loader))
    loader.exec_module(module)
    return module


import dsnakes_ui as ui  # noqa: E402
import PySide6  # noqa: E402

os.environ["PYTHONPATH"] = str(Path(PySide6.__file__).parent.parent)  # for a second start, with another home
from PySide6.QtCore import QEventLoop, QTimer, QUrl  # noqa: E402
from PySide6.QtGui import QColor, QGuiApplication, QPalette  # noqa: E402
from PySide6.QtQml import QQmlApplicationEngine  # noqa: E402
from PySide6.QtQuick import QQuickItem  # noqa: E402, F401

app = QGuiApplication([])
palette = QPalette()
for role, colour in ((QPalette.ColorRole.Window, "#161a18"), (QPalette.ColorRole.WindowText, "#eceff0"), (QPalette.ColorRole.Highlight, "#4caf50")):
    palette.setColor(role, QColor(colour))
app.setPalette(palette)
errors = []


def wait(ms):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def until(true, what):
    for _ in range(200):
        if true():
            return
        wait(50)
    raise SystemExit(f"never happened: {what}\n{asked()}\n{errors}")


class Window:
    """What ui.show() makes, but it comes back to us."""
    def __init__(self, qml, backend, **properties):
        self.backend = backend
        self.engine = QQmlApplicationEngine()
        self.engine.warnings.connect(lambda found: errors.extend(e.toString() for e in found))
        self.engine.addImageProvider("icon", ui.Icons())
        self.engine.setInitialProperties({"backend": backend, **properties})
        self.engine.load(QUrl.fromLocalFile(str(CONTROL / qml)))
        assert self.engine.rootObjects(), errors
        self.win = self.engine.rootObjects()[0]
        self.said = []
        backend.message.connect(self.said.append)

    def find(self, name):
        todo = [self.win.contentItem()]
        while todo:
            found = todo.pop()
            if found.objectName() == name and found.isVisible():
                return found
            todo += found.childItems()
        return None

    def item(self, name):
        until(lambda: self.find(name), f"{name} is on the page")
        return self.find(name)

    def press(self, name):
        self.item(name).clicked.emit()

    def shot(self, name):
        wait(300)
        if len(sys.argv) > 1:
            self.win.grabWindow().save(f"{sys.argv[1]}/{name}.png")

    def get(self, name):
        value = self.win.property(name)
        return value.toVariant() if hasattr(value, "toVariant") else value


def caught(run):
    """Runs a program's window() and gives back its backend class."""
    kept = {}
    real, ui.show = ui.show, lambda _id, _qml, _icon, backend, **more: kept.update(backend=backend, **more) or 0
    try:
        run()
    finally:
        ui.show = real
    return kept


# --- Notes
notes = program("notes")
folder = home / "Dokumenty/Notes"
w = Window("Notes.qml", caught(lambda: notes.window("new"))["backend"](), first="new")
wait(100)
assert w.backend.notes == [] and not folder.exists(), "nothing is made before you write"
w.item("pad").setProperty("text", "Shopping\nMilk\nEggs\n\nBread")
until(lambda: len(w.backend.notes) == 1, "the note is saved by itself")
name = w.get("chosen")
assert re.fullmatch(r"\d{4}-\d\d-\d\d \d\d\.\d\d\.\d\d\.md", name) and (folder / name).read_text() == "Shopping\nMilk\nEggs\n\nBread" and (folder / name).stat().st_mode & 0o077 == 0
w.press("tick")
until(lambda: "- [ ] Milk\n- [ ] Eggs\n\n- [ ] Bread" in (folder / name).read_text(), "a list")
w.press("line-1")
w.item("extra").setProperty("text", "Cheese")
w.item("extra").accepted.emit()
until(lambda: (folder / name).read_text() == "Shopping\n- [x] Milk\n- [ ] Eggs\n\n- [ ] Bread\n- [ ] Cheese", "ticked and added")
assert (w.backend.notes[0]["done"], w.backend.notes[0]["boxes"], w.backend.notes[0]["title"]) == (1, 4, "Shopping")
w.press("colour-yellow")
w.press("pin")
w.press("desktop")
until(lambda: "busctl" in asked() and "noteText" in asked() and "[x] Milk" in asked(), "the note goes to the widget")
assert w.backend.notes[0]["colour"] == "yellow" and w.backend.notes[0]["pinned"]
# A reminder tomorrow, by the 24-hour clock; not one in the past, and nothing odd
w.press("bell")
wait(200)
bells = w.win.findChild(object, "bells")
assert bells.property("opened")
w.shot("notes-reminder")
assert not w.backend.remind(name, 1, "25:00") and not w.backend.remind(name, 0, "00:00") and not w.backend.remind(name, 1, "9:00; reboot")
assert w.backend.remind(name, 1, "9:05")
bells.close()
when = datetime.fromtimestamp(w.backend.notes[0]["remind"] / 1000)
assert (when.hour, when.minute) == (9, 5) and (when.date() - datetime.now().date()).days == 1
assert f"--on-calendar={when:%Y-%m-%d} 09:05:00" in asked() and f"dsnakesos-notes ring {name}" in asked(), asked()
assert " " not in notes.unit(name) and notes.unit("a b.md") != notes.unit("a_b.md")
w.shot("notes")
# A second note, search, and a change by another program
w.press("new")
w.item("pad").setProperty("text", "# Ideas\nA snake that sings")
until(lambda: len(w.backend.notes) == 2, "a second note")
second = w.get("chosen")
assert w.backend.notes[0]["name"] == name, "a pinned note stays at the top"
w.shot("notes-write")
w.item("find").setProperty("text", "SINGS snake")
assert [n["name"] for n in w.get("shown")] == [second]
w.item("find").setProperty("text", "")
(folder / second).write_text("From Kate")
w.item("pad").setProperty("text", "From here")
until(lambda: (folder / second).read_text() == "From here", "saved")
assert len(w.backend.notes) == 3 and "From Kate" in {n["text"] for n in w.backend.notes} and w.said, "both versions stay"
w.said.clear()
# Another start gives its wish to the open window
helper = subprocess.Popen([sys.executable, "-c", f"""
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, {str(ROOTFS / 'usr/lib/dsnakesos')!r})
import importlib.machinery, importlib.util
l = importlib.machinery.SourceFileLoader('n', {str(ROOTFS / 'usr/bin/dsnakesos-notes')!r}); m = importlib.util.module_from_spec(importlib.util.spec_from_loader('n', l)); l.exec_module(m)
sys.exit(m.main(['open', {name!r}]))"""], env={**os.environ, "XDG_ACTIVATION_TOKEN": "abc"})
until(lambda: helper.poll() is not None, "the second start ends")
assert helper.returncode == 0
until(lambda: w.get("chosen") == name, "the open window shows it")
assert os.environ.pop("XDG_ACTIVATION_TOKEN") == "abc"
# Ringing: later, then open
system({"notify-send": "later"})
notes.ring(name)
assert 590 < notes.extras()[name]["remind"] - time.time() < 610
system({"notify-send": "open"})
notes.ring(name)
until(lambda: f"dsnakesos-notes open {name}" in asked(), "the note opens")
assert "remind" not in notes.extras()[name] and "--action=later=In 10 minutes Shopping" in asked()
before = asked().count("notify-send")
notes.ring(name)
assert asked().count("notify-send") == before, "a reminder that was taken away stays quiet"
notes.put(name, remind=time.time() - 60)
notes.arm_all()
assert "--on-active=1s" in asked(), "missed while the PC was off"
w.backend.trash(name)
assert (tmp / "trash" / name).exists() and name not in notes.extras() and not w.said
w.backend.trash("../../x.md")
assert notes.main(["open", "../x.md"]) == "no such note" and notes.read("../x.md") is None
# From your other devices, through DSnakes Browse
import shutil  # noqa: E402
inbox = Path(notes.INBOX)
inbox.mkdir(parents=True, exist_ok=True)
notes.write("other.md", "Buy cake\n")
notes.write("mine.md", "Mine\n")
soon = int(time.time()) + 7200
notes.put("mine.md", colour="blue", remind=soon)


def bring(name, data):
    (inbox / name).write_text(data if isinstance(data, str) else json.dumps(data))
    notes.take_in()
    assert not list(inbox.iterdir()), "nothing may stay behind"
    return notes.extras()


got = bring("1.json", {"other.md": {"colour": "red", "pinned": True, "remind": soon}, "../x.md": {"colour": "red"}, ".x.md": {"pinned": True}})
assert got["other.md"] == {"colour": "red", "pinned": True, "remind": soon} and set(got) == {"other.md", "mine.md"}, got
assert f"{notes.unit('other.md')}-{soon}" in asked(), "the reminder is set"
got = bring("2.json", {"other.md": {"colour": "pink", "pinned": "yes", "remind": time.time() - 50}, "mine.md": 5})
assert got["other.md"]["remind"] == soon and got["other.md"]["colour"] == "red" and got["mine.md"]["colour"] == "blue", got
got = bring("3.json", {"other.md": {"colour": "", "pinned": False, "remind": 0}})
assert "other.md" not in got, got
for bad in ("{", "[1]", '{"other.md": {"remind": 1e999}}', '{"other.md": {"remind": true}}'):
    assert "other.md" not in bring("4.json", bad), bad
(inbox / "folder").mkdir()
secret = tmp / "secret.json"
secret.write_text('{"other.md": {"pinned": true}}')
(inbox / "link.json").symlink_to(secret)
notes.take_in()
assert not list(inbox.iterdir()) and secret.exists() and "other.md" not in notes.extras(), "never follows a link"
inbox.rmdir()
assert notes.main(["arm"]) == 0 and inbox.is_dir() and "start dsnakesos-notes.path" in asked()

# The calendar: alarms and reminders on their days
from datetime import datetime  # noqa: E402
agenda = program("agenda")
now = datetime(2026, 12, 30, 12, 0)
alarms = Path(os.environ["XDG_CONFIG_HOME"], "dsnakesos/alarms.json")
alarms.write_text(json.dumps([
    {"id": 1, "at": "07:30", "days": [2], "on": True, "name": "School", "next": 1}, {"id": 2, "at": "09:00", "days": [0], "on": False, "name": "Off"},
    {"id": 3, "at": "18:00", "days": [], "on": True, "name": "", "next": datetime(2026, 12, 31, 18, 0).timestamp()}]))
notes.put("mine.md", remind=datetime(2027, 1, 1, 9, 5).timestamp())
found = agenda.entries(2026, 12, now)
assert [(e["day"], e["at"], e["title"]) for e in found] == [("2026-12-31", "18:00", "Alarm"), ("2027-01-01", "09:05", "Mine"), ("2027-01-06", "07:30", "School")], found
assert bytes.fromhex(found[1]["id"]) == b"mine.md" and len(agenda.entries(2027, 1, now)) == 7, agenda.entries(2027, 1, now)
assert agenda.entries(2026, 10, now) == [] and all(agenda.main(x) == agenda.__doc__ for x in ([], ["2026", "13"], ["open", "x; y"], ["open", ""]))
alarms.unlink()
w.win.close()
del w

# --- Fix
fix = program("fix")
made = caught(lambda: fix.window("sound"))["backend"]
fix.time.sleep = lambda s: None
NET = {"nmcli -t -f RUNNING": "running", "nmcli networking connectivity": "full", "nmcli networking": "enabled", "nmcli -t -f WIFI radio": "enabled", "nmcli -t -f TYPE,STATE,CONNECTION device": "wifi:connected:Home\\:5G\nloopback:connected (externally):lo", "timedatectl": "yes"}
fix.lookup = lambda name: names
names = True


def first_bad(look, table):
    system(table)
    return next(((r["fix"], r["text"]) for r in look() if r["good"] is False), None)


assert first_bad(fix.internet, NET) is None
assert fix.internet()[0]["name"] == "Home:5G"
assert first_bad(fix.internet, {**NET, "nmcli -t -f RUNNING": (8, "not running")})[0] == "net-service"
assert first_bad(fix.internet, {"nmcli networking": "disabled", **{k: v for k, v in NET.items() if "networking" not in k}})[0] == "net-on"
OFF = {**NET, "nmcli -t -f WIFI radio": "disabled", "nmcli -t -f TYPE,STATE,CONNECTION device": "wifi:unavailable:"}
assert first_bad(fix.internet, OFF)[0] == "wifi-on"
assert first_bad(fix.internet, {**OFF, "rfkill list wifi": "Hard blocked: yes"})[0] == "", "a switch on the PC can't be pressed from here"
assert first_bad(fix.internet, {**NET, "nmcli -t -f TYPE,STATE,CONNECTION device": "wifi:disconnected:"})[0] == "net-choose"
assert first_bad(fix.internet, {**NET, "nmcli -t -f TYPE,STATE,CONNECTION device": ""})[0] == ""
assert first_bad(fix.internet, {**NET, "nmcli networking connectivity": "portal"})[0] == "portal"
assert first_bad(fix.internet, {**NET, "nmcli networking connectivity": "limited"})[0] == "net-again"
names = False
assert first_bad(fix.internet, NET)[0] == "net-again"
fix.OWN_DNS = str(tmp / "answers")
assert first_bad(fix.internet, NET)[0] == "dns"
names, fix.OWN_DNS = True, "/nowhere"
assert first_bad(fix.internet, {**NET, "timedatectl": "no"})[0] == "clock"
sink = {"name": "hdmi", "description": "HDMI", "mute": True, "volume": {"left": {"value_percent": "80%"}}}
SOUND = {"pactl --format=json list sinks": json.dumps([sink, {**sink, "name": "speakers", "description": "Built-in speakers", "mute": False, "volume": {"left": {"value_percent": "4%"}}}]), "pactl get-default-sink": "hdmi"}
assert first_bad(fix.sound, SOUND)[0] == "unmute"
assert first_bad(fix.sound, {**SOUND, "pactl get-default-sink": "speakers"}) == ("louder", "The volume is only 4%.")
assert first_bad(fix.sound, {**SOUND, "pactl --format=json list sinks": '[{"name": "auto_null"}]'})[0] == "sound-again"
assert first_bad(fix.sound, {"pactl": (1, "refused")})[0] == "sound-again"
BT = {"systemctl is-active bluetooth": "active", "rfkill list bluetooth": "Soft blocked: no", "bluetoothctl show": "Powered: yes", "bluetoothctl devices Paired": "Device 00:11 My headphones"}
assert first_bad(fix.bluetooth, BT) is None and "My headphones" in str(fix.bluetooth())
assert first_bad(fix.bluetooth, {**BT, "rfkill list bluetooth": "Soft blocked: yes"})[0] == "bt-on"
assert first_bad(fix.bluetooth, {**BT, "systemctl is-active bluetooth": (3, "inactive")})[0] == "bt-service"
fix.SYS = "/nowhere"
assert "No Bluetooth" in first_bad(fix.bluetooth, BT)[1]
CUPS = {"systemctl is-active cups": "active", "lpstat -p": "printer Office_1 is idle.  enabled since\nprinter Old disabled since Mon -", "lpstat -o": "Old-3 me 1024\nOld-4 me 1024"}
system(CUPS)
assert [(r["fix"], r["good"]) for r in fix.printer()] == [("", True), ("print-resume Old", False), ("print-clear", False), ("print-open", None)]
assert first_bad(fix.printer, {**CUPS, "lpstat -p": "", "lpstat -o": ""})[0] == "print-open"
assert first_bad(fix.printer, {})[0] == "print-service"
assert fix.repair("print-resume Old") and "cupsenable -- Old" in asked() and not fix.repair("print-resume a;b") and not fix.repair("anything")
assert first_bad(fix.desktop, {"systemctl --user is-active plasma-plasmashell": (3, "inactive")})[0] == "shell"
# Every button has something behind it, and the other way round
code = (ROOTFS / "usr/bin/dsnakesos-fix").read_text()
used = set(re.findall(r'"([a-z-]+)", "[A-Z][^"]*"\)', code)) - {"dsnakesos-fix", "devices", "--find"}
assert used <= set(fix.FIXES), used - set(fix.FIXES)
assert all(code.count(f'"{f}"') > 1 for f in fix.FIXES if f != "print-open"), "a repair nobody can reach"
# The window
system(SOUND)
w = Window("Fix.qml", made(), page="sound")
w.item("fix-unmute")
w.shot("fix-sound")
(tmp / "asked").unlink()
w.backend.fix("sound", "net-on")
wait(200)
assert "nmcli" not in asked(), "only what is on the page"
system({**SOUND, "pactl --format=json list sinks": json.dumps([{**sink, "mute": False}])})
w.press("fix-unmute")
until(lambda: not w.backend.busy and w.get("bad") == 0, "it is fixed and looked at again")
assert "pactl set-sink-mute @DEFAULT_SINK@ 0" in asked()
system({**OFF})
w.item("tab-internet")
w.win.findChild(object, "said")
w.win.setProperty("page", "internet")
w.backend.look("internet")
w.item("fix-wifi-on")
w.shot("fix-internet")
system({**OFF, "nmcli radio wifi on": (1, "no")})
w.press("fix-wifi-on")
until(lambda: w.said and not w.backend.busy, "it says when a repair fails")
w.win.close()
del w

# --- Recorder
recorder = program("recorder")
w = Window("Recorder.qml", recorder.Recorder())
assert w.backend.files == []
w.press("record")
until(lambda: w.backend.recording, "it records")
wait(2500)
w.shot("recorder-busy")
w.press("record")
until(lambda: not w.backend.recording, "it stops")
assert len(w.backend.files) == 1 and w.backend.files[0]["seconds"] > 1 and not w.said, (w.backend.files, w.said)
assert "ffmpeg @DEFAULT_SOURCE@" in asked()
made_file = w.backend.files[0]
assert Path(made_file["path"]).parent == home / "Muzyka/Recordings"
w.press("rename-" + made_file["name"])
w.item("name-" + made_file["name"]).setProperty("text", "../out")
w.item("name-" + made_file["name"]).accepted.emit()
assert w.item("name-" + made_file["name"]).property("bad")
w.item("name-" + made_file["name"]).setProperty("text", "My song idea")
w.item("name-" + made_file["name"]).accepted.emit()
until(lambda: w.backend.files[0]["name"] == "My song idea", "renamed")
w.shot("recorder")
w.press("from-pc")
w.press("record")
wait(1500)
w.press("record")
assert "ffmpeg @DEFAULT_MONITOR@" in asked() and len(w.backend.files) == 2
# No microphone: say so, and leave no empty file behind
stand_in("ffmpeg", "#!/bin/sh\nexit 1\n")
w.press("record")
until(lambda: w.said, "a message")
assert len(list((home / "Muzyka/Recordings").iterdir())) == 2
w.win.findChild(object, "ask").close()
w.backend.trash("/etc/passwd")
w.press("trash-My song idea")
until(lambda: len(w.backend.files) == 1, "in the trash")
assert (tmp / "trash/My song idea.m4a").exists()
w.win.close()

errors = [e for e in errors if "image://" not in e]
assert not errors, errors
for page in ("Notes", "Fix", "Recorder"):
    for icon in set(re.findall(r'(?:icon|name): "([a-z]+)"', (CONTROL / f"{page}.qml").read_text())):
        assert (ROOTFS / f"usr/share/icons/hicolor/scalable/actions/dsnakes-sym-{icon}.svg").is_file(), icon
print("handy OK")
