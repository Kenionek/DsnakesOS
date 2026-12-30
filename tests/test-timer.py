#!/usr/bin/env python3
"""DSnakes Timer with stand-ins for systemd, notifications and sound. Needs PySide6.
   test-timer.py [SCREENSHOT_DIR]"""
import importlib.machinery
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

tmp = Path(tempfile.mkdtemp())
for name in ("systemd-run", "systemctl", "busctl", "pw-play"):
    (tmp / name).write_text(f'#!/bin/sh\necho "{name} $*" >> {tmp}/log\n')
(tmp / "notify-send").write_text(f'#!/bin/sh\necho "notify $*" >> {tmp}/log\nif [ -f {tmp}/slow ]; then exec sleep 5; fi\ncat {tmp}/answer 2>/dev/null\n')
for f in tmp.iterdir():
    f.chmod(0o755)
os.environ.update(PATH=f"{tmp}:{os.environ['PATH']}", XDG_RUNTIME_DIR=str(tmp), XDG_CONFIG_HOME=str(tmp / "config"), LC_ALL="C.UTF-8", TZ="Europe/Amsterdam", QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software")
time.tzset()
lib = str(Path(__file__).resolve().parent.parent / "settings/rootfs/usr/lib/dsnakesos")
os.environ["PYTHONPATH"] = lib
sys.path.insert(0, lib)
sys.dont_write_bytecode = True
path = Path(__file__).parent.parent / "settings/rootfs/usr/bin/dsnakesos-timer"
loader = importlib.machinery.SourceFileLoader("timer", str(path))
timer = importlib.util.module_from_spec(importlib.util.spec_from_loader("timer", loader))
loader.exec_module(timer)


def log():
    text = (tmp / "log").read_text() if (tmp / "log").exists() else ""
    (tmp / "log").write_text("")
    return text


assert timer.main(["set", "off", "30"]) == 0
said = log()
assert "--on-active=1740s" in said and "dsnakesos-timer ring off" in said, said  # a minute early, for the warning
assert abs(timer.running()["off"] - time.time() - 1800) < 3
assert timer.main(["set", "focus", "25"]) == 0 and "dsnakesos-timer hold 25" in log()
assert set(timer.running()) == {"off", "focus"}
timer.main(["stop", "off"])
assert set(timer.running()) == {"focus"} and "stop dsnakesos-timer-off.timer" in log()
for bad in (["set", "alarm", "0"], ["set", "alarm", "99999"], ["set", "reboot", "5"], ["set", "off", "1; reboot"]):
    assert timer.main(bad), bad
assert "systemd-run" not in log()
(Path(timer.STATE)).write_text(json.dumps({"off": time.time() - 5, "alarm": "x"}))
assert timer.running() == {}

timer.WARNING = 1
(tmp / "answer").write_text("stay\n")
timer.ring("off")
assert "Shutdown" not in log(), "turned off although you said no"
(tmp / "answer").write_text("")
start = time.monotonic()
timer.ring("off")
assert "logoutAndShutdown" in log() and time.monotonic() - start >= 0.9, "must wait the whole warning"
(tmp / "slow").touch()  # nobody answers
timer.ring("off")
assert "logoutAndShutdown" in log()
assert subprocess.run([str(path), "nonsense"], capture_output=True, check=False).returncode

# --- Alarms
for f in ("slow", "answer"):
    (tmp / f).unlink(missing_ok=True)
at = datetime(2026, 12, 30, 12, 0)  # a Wednesday
alarm = {"at": "07:30", "days": []}


def nxt(now, **more):
    return f"{datetime.fromtimestamp(timer.next_time({**alarm, **more}, now)):%d/%m %H:%M}"


assert nxt(at) == "31/12 07:30" and nxt(at, at="12:01") == "30/12 12:01" and nxt(at, at="12:00") == "31/12 12:00"
assert nxt(at, days=[2]) == "06/01 07:30" and nxt(at, days=[0, 4]) == "01/01 07:30" and nxt(at, days=[2], at="18:00") == "30/12 18:00"
assert nxt(datetime(2027, 3, 27, 12, 0)) == "28/03 07:30", "the night the clock changes"
log()
assert timer.set_alarm(1, at="07:30", days=[0, 1, 2, 3, 4], name="School")
said = log()
first = int(timer.alarms()[0]["next"])
assert f"--unit=dsnakesos-alarm-1-{first}" in said and "07:30:00" in said and f"dsnakesos-timer wake 1 {first}" in said, said


def change(**values):
    timer.alarms(lambda found: [{**a, **values} for a in found])


# It rings: with sound until you answer, and the next one is set
now = int(time.time())
change(next=now)
(tmp / "answer").write_text("stop\n")
timer.wake(1, now)
said = log()
assert "School" in said and timer.alarms()[0]["next"] > now and timer.alarms()[0]["on"], said
# On the phone too, if you want that
sent = []
timer.dsnakes_phone.send = sent.append
change(next=now)
timer.wake(1, now)
timer.dsnakes_phone.want(True)
change(next=now)
timer.wake(1, now)
timer.ring("alarm")
time.sleep(0.3)
timer.dsnakes_phone.want(False)
assert sorted(sent) == sorted([f"{datetime.fromtimestamp(now):%H:%M}  School", "Time's up"]), sent
log()
# In 10 minutes, and then again; an old time that nobody asked for stays quiet
change(next=now)
(tmp / "answer").write_text("again\n")
timer.wake(1, now)
said = log()
assert "--unit=dsnakesos-snooze-1-" in said and os.path.exists(timer.again_file(1)), said
timer.wake(1, now - 60)
assert "notify" in log() and "dsnakesos-snooze-1-" not in str(timer.alarms())
timer.no_again(1)
log()
timer.wake(1, now - 60)
assert "notify" not in log()
# Nobody answers: it stops by itself and says so
timer.RINGS = 1
(tmp / "slow").touch()
change(next=now)
timer.wake(1, now)
(tmp / "slow").unlink()
said = log()
assert "pw-play" in said and "Nobody stopped it" in said, said
# The PC was off: once, without noise, and it's switched off when it was for one time
change(next=now - 7200, days=[])
timer.arm()
assert "--on-active=1s" in log()
timer.wake(1, now - 7200)
said = log()
assert "off or asleep" in said and "pw-play" not in said and not timer.alarms()[0]["on"], said
timer.forget_alarm(1)
assert timer.alarms() == [] and "stop dsnakesos-alarm-1-*.timer" in log()
Path(timer.ALARMS).write_text('[{"id": "x"}, {"id": 1, "at": "25:00", "days": []}, 5]')
assert timer.alarms() == [], "a damaged file"

# --- The window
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
kept = {}
ui.show = lambda _i, qml, _p, backend, **more: kept.update(qml=qml, backend=backend, **more) or 0
timer.main(["alarms"])
assert kept["page"] == "alarms"
backend, errors, engine = kept["backend"](), [], QQmlApplicationEngine()
engine.warnings.connect(lambda found: errors.extend(e.toString() for e in found if "image://" not in e.toString()))
engine.addImageProvider("icon", ui.Icons())
engine.setInitialProperties({"backend": backend, "page": "alarms"})
engine.load(QUrl.fromLocalFile(str(Path(lib).parent.parent / "share/dsnakesos/control/Timer.qml")))
assert engine.rootObjects(), errors
win = engine.rootObjects()[0]


def wait(ms=150):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def item(name):
    todo = [win.contentItem()]
    while todo:
        found = todo.pop()
        if found.objectName() == name and found.isVisible():
            return found
        todo += found.childItems()
    raise SystemExit(f"{name} isn't there; {errors}")


def press(name):
    item(name).clicked.emit()
    wait()


def shot(name):
    wait(300)
    if len(sys.argv) > 1:
        win.grabWindow().save(f"{sys.argv[1]}/{name}.png")


press("new")
wait(300)
item("at").setProperty("text", "7.30")
item("name").setProperty("text", " School ")
for day in range(5):
    press(f"day-{day}")
shot("timer-alarm-new")
press("keep")
assert [(a["at"], a["days"], a["name"]) for a in timer.alarms()] == [("07:30", [0, 1, 2, 3, 4], "School")], timer.alarms()
wait(300)
press("new")
wait(300)
item("at").setProperty("text", "26:00")
press("keep")
assert len(timer.alarms()) == 1 and win.findChild(object, "edit").property("opened"), "a time that doesn't exist"
item("at").setProperty("text", "18:45")
press("keep")
wait(300)
assert backend.switch(2, False) is None and not timer.alarms()[1]["on"]
shot("timer-alarms")
press("alarm-2")
wait(300)
press("remove")
assert [a["id"] for a in timer.alarms()] == [1]
wait(300)
press("tab-stopwatch")
press("go")
wait(500)
press("lap")
wait(300)
press("lap")
shot("timer-stopwatch")
assert item("count").property("seconds") > 0.8
press("go")
stood = timer.watch()
assert 0.8 < stood["before"] < 5 and len(stood["laps"]) == 2 and stood["laps"][1] > stood["laps"][0] and not stood["since"], stood
press("clear")
assert timer.watch() == {"since": 0.0, "before": 0.0, "laps": []}
press("tab-timers")
item("own-alarm").setProperty("text", "7")
item("own-alarm").accepted.emit()
assert abs(timer.running()["alarm"] - time.time() - 420) < 5
shot("timer")
assert not errors, errors
print("timer OK")
