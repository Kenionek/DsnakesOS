#!/usr/bin/env python3
"""The Task Manager on a made-up PC, and the window that opens the installer.
Needs PySide6.   test-tasks.py [SCREENSHOT_DIR]"""
import importlib.machinery
import importlib.util
import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROOTFS = ROOT / "settings/rootfs"
sys.dont_write_bytecode = True
tmp = Path(tempfile.mkdtemp())
os.environ.update(QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software", DSNAKESOS_CONTROL=str(ROOTFS / "usr/share/dsnakesos/control"), LC_ALL="C.UTF-8", LANG="C.UTF-8",
                  DSNAKESOS_PROC=str(tmp / "proc"), DSNAKESOS_SYS=str(tmp / "sys"), HOME=str(tmp), XDG_DATA_HOME=str(tmp / "share"), XDG_DATA_DIRS=str(tmp / "system"),
                  XDG_CONFIG_HOME=str(tmp / "config"), XDG_CONFIG_DIRS=str(tmp / "xdg"))
sys.path.insert(0, str(ROOTFS / "usr/lib/dsnakesos"))


def put(path, text):
    path = tmp / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


import dsnakes_tasks as tasks  # noqa: E402

TICK = tasks.TICKS
cores = os.cpu_count()


def program(pid, name, group, used, pages, born=500, parent=1):
    put(f"proc/{pid}/stat", f"{pid} ({name}) S {parent} " + "0 " * 9 + f"{used} 0 0 0 0 0 0 0 {born} 0")
    put(f"proc/{pid}/statm", f"9999 {pages + 10} 10 0 0 0 0")
    put(f"proc/{pid}/cgroup", f"0::/user.slice/user-1000.slice/user@1000.service/{group}\n")


def machine(step):
    put("proc/stat", f"cpu  {1000 + step * 30} 0 0 {1000 + step * 70} 0 0 0 0 0 0\n")
    put("proc/meminfo", "MemTotal: 16000000 kB\nMemAvailable: 10000000 kB\nSwapTotal: 0 kB\nSwapFree: 0 kB\n")
    put("proc/diskstats", f" 259 0 nvme0n1 1 0 {step * 2000} 0 1 0 {step * 1000} 0\n 259 1 nvme0n1p1 1 0 {step * 2000} 0 1 0 0 0\n 254 0 dm-0 1 0 {step * 2000} 0 1 0 0 0\n")
    put("proc/net/dev", f"a\nb\n  eth0: {step * 500000} 0 0 0 0 0 0 0 {step * 100000} 0\n  wg0: {step * 500000} 0 0 0 0 0 0 0 0 0\n")
    program(10, "firefox", "app.slice/app-firefox-1234.scope", 100 + step * TICK * cores // 10, 100000)
    program(11, "Web (Content)", "app.slice/app-firefox-1234.scope", 5, 50000)
    program(12, "steam", "app.slice/app-flatpak-com.valvesoftware.Steam-99.scope", 5, 70000)
    program(13, "dsnakesos-timer", r"app.slice/app-dsnakesos\x2dtimer@0123456789abcdef0123456789abcdef.service", 5, 9000)
    program(14, "helper", "app.slice/app-helper@autostart.service", 5, 900)
    program(15, "plasmashell", "session.slice/plasma-plasmashell.service", 5, 60000)
    program(3, "kworker/0:1", "", 5, 0, parent=2)


put("sys/class/net/eth0/device/x", "")
put("sys/class/net/wg0/x", "")
put("sys/class/hwmon/hwmon0/name", "k10temp\n")
put("sys/class/hwmon/hwmon0/temp1_input", "54250\n")
put("sys/class/drm/card1/device/gpu_busy_percent", "37\n")
put("proc/cpuinfo", "processor: 0\nmodel name\t: AMD Ryzen 7 5800X 8-Core Processor\n")
put("proc/uptime", "12000.5 1\n")
put("system/applications/firefox.desktop", "[Desktop Entry]\nName=Firefox\nName[nl]=Vuurvos\nIcon=firefox\n[Desktop Action x]\nName=New Window\n")
put("system/applications/com.valvesoftware.Steam.desktop", "[Desktop Entry]\nName=Steam\nIcon=steam\nComment=100% games\n")
put("system/applications/dsnakesos-timer.desktop", "[Desktop Entry]\nName=DSnakes Timer\nIcon=dsnakes-timer\n")
put("system/applications/helper.desktop", "[Desktop Entry]\nName=Helper\n")
machine(0)
pc = tasks.Machine()
pc.sample(100)
machine(1)
now = pc.sample(102)
assert round(now["cpu"]) == 30 and now["memory"] == 6000000 * 1024 and round(now["heat"]) == 54 and now["gpu"] == 37
assert now["disk"] == (512000, 256000), "whole disks only"
assert now["net"] == (250000, 50000), "a VPN doesn't count twice"
groups = {g["name"]: g for g in pc.groups()}
fire = groups["Firefox"]
assert fire["app"] and len(fire["programs"]) == 2 and fire["memory"] == 150000 * tasks.PAGE and abs(fire["cpu"] - 5) < 1, fire
assert groups["Steam"]["icon"] == "steam" and groups["DSnakes Timer"]["app"] and not groups["helper"]["app"], groups.keys()
assert groups["plasmashell"]["vital"] and not fire["vital"] and "kworker/0:1" not in groups

# A program that got the number of one that is gone is left alone
assert tasks.alive([(10, 500)]) == [(10, 500)] and tasks.alive([(10, 499)]) == []

# Real programs: one that listens and one that doesn't
tasks.PROC = "/proc"
good = subprocess.Popen(["sleep", "60"])
bad = subprocess.Popen([sys.executable, "-c", "import signal,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); print('x', flush=True); time.sleep(60)"], stdout=subprocess.PIPE)
bad.stdout.readline()


def born(pid):
    return int(tasks.text("/proc", str(pid), "stat").rpartition(")")[2].split()[19])


both = [(good.pid, born(good.pid)), (bad.pid, born(bad.pid))]
assert tasks.end([(good.pid, 1), (bad.pid, 1)]) == 0 and good.poll() is None
tasks.end(both)
assert good.wait(5) == -signal.SIGTERM
time.sleep(0.2)
assert tasks.alive(both) == [both[1]]
tasks.end(both, force=True)
assert bad.wait(5) == -signal.SIGKILL
tasks.PROC = str(tmp / "proc")

# What starts with the PC
put("xdg/autostart/steam.desktop", "[Desktop Entry]\nName=Steam\nComment=Games\nIcon=steam\nExec=steam\n")
put("xdg/autostart/part.desktop", "[Desktop Entry]\nName=Part\nX-KDE-autostart-phase=1\n")
put("xdg/autostart/gnome.desktop", "[Desktop Entry]\nName=Gnome\nOnlyShowIn=GNOME;\n")
put("xdg/autostart/gone.desktop", "[Desktop Entry]\nHidden=true\nName=Gone\n")
put("config/autostart/mine.desktop", "[Desktop Entry]\nName=Mine\nExec=mine\n")
assert [(e["name"], e["on"]) for e in tasks.startup()] == [("Mine", True), ("Steam", True)], tasks.startup()
tasks.set_startup("steam.desktop", False)
tasks.set_startup("mine.desktop", False)
assert not any(e["on"] for e in tasks.startup()) and "Hidden" not in (tmp / "xdg/autostart/steam.desktop").read_text()
tasks.set_startup("mine.desktop", True)
assert (tmp / "config/autostart/mine.desktop").read_text() == "[Desktop Entry]\nName=Mine\nExec=mine\n"
try:
    tasks.set_startup("../../etc/passwd", False)
    raise SystemExit("took a path")
except ValueError:
    pass

# --- The windows
import dsnakes_ui as ui  # noqa: E402
from PySide6.QtCore import QEventLoop, QTimer, QUrl  # noqa: E402
from PySide6.QtGui import QGuiApplication, QColor, QPalette  # noqa: E402
from PySide6.QtQml import QQmlApplicationEngine  # noqa: E402
from PySide6.QtQuick import QQuickItem  # noqa: E402

app = QGuiApplication([])
palette = QPalette()
for role, colour in ((QPalette.ColorRole.Window, "#161a18"), (QPalette.ColorRole.WindowText, "#eceff0"), (QPalette.ColorRole.Highlight, "#4caf50")):
    palette.setColor(role, QColor(colour))
app.setPalette(palette)
errors = []


def load(path):
    loader = importlib.machinery.SourceFileLoader(path.name.replace("-", "_"), str(path))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(module)
    return module


def wait(ms):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def window(qml, backend, **more):
    engine = QQmlApplicationEngine()
    engine.warnings.connect(lambda w: errors.extend(x.toString() for x in w))
    engine.addImageProvider("icon", ui.Icons())
    engine.setInitialProperties({"backend": backend, **more})
    ui.speak(engine)
    engine.load(QUrl.fromLocalFile(str(qml)))
    assert engine.rootObjects(), errors
    return engine, engine.rootObjects()[0]


def shot(win, name):
    wait(200)
    if len(sys.argv) > 1:
        win.grabWindow().save(f"{sys.argv[1]}/{name}.png")


CONTROL = ROOTFS / "usr/share/dsnakesos/control"
backend = load(ROOTFS / "usr/bin/dsnakesos-tasks").Tasks()
engine, win = window(CONTROL / "Tasks.qml", backend, page="apps")
clock = [time.monotonic()]
backend.clock = lambda: clock[0]
for n in range(2, 14):
    machine(2 * n + n % 3)
    wait(30)
    clock[0] += 2
    backend.measure()
rows = win.property("rows").toVariant()
assert [r["name"] for r in rows] == ["Firefox", "Steam", "DSnakes Timer"], rows
shot(win, "tasks")
win.setProperty("everything", True)
assert "plasmashell" in [r["name"] for r in win.property("rows").toVariant()]
win.findChild(QQuickItem, "search").setProperty("text", "STEA")
assert [r["name"] for r in win.property("rows").toVariant()] == ["Steam"]
win.findChild(QQuickItem, "search").setProperty("text", "")
win.setProperty("sort", "name")
assert [r["name"] for r in win.property("rows").toVariant()][0] == "DSnakes Timer"
# Closing asks first
ended = []
tasks.end = lambda programs, force=False: ended.append((programs, force)) or 0
assert not win.findChild(QQuickItem, "end").property("enabled")
win.setProperty("chosen", "app:firefox")
win.findChild(QQuickItem, "end").clicked.emit()
wait(100)
assert not ended and win.findChild(object, "ask").property("opened")
backend.end("app:firefox", False)
assert [(sorted(p), f) for p, f in ended] == [([(10, 500), (11, 500)], False)], ended
win.findChild(object, "ask").close()
wait(200)
win.setProperty("page", "performance")
shot(win, "tasks-performance")
graphs = win.findChild(QQuickItem, "graphs")
backend.rest(True)
for gpu in (37, -1):  # without one, the network graph is as wide as the page
    backend._now = {**backend._now, "gpu": gpu}
    backend.changed.emit()
    wait(100)
    shown = [g for g in graphs.childItems() if g.isVisible() and g.width()]
    assert len(shown) == (4 if gpu > 0 else 3), len(shown)
    assert all(g.x() + g.width() <= graphs.width() + 1 for g in shown), "a graph sticks out of the page"
shot(win, "tasks-performance-2")
backend.rest(False)
win.setProperty("page", "startup")
wait(100)
backend.setStartup("steam.desktop", True)
assert all(e["on"] for e in tasks.startup())
shot(win, "tasks-startup")
backend.rest(True)
win.close()

# The window that opens the installer
(tmp / "bin").mkdir()
for name, code in (("pgrep", f"test -e {tmp}/open"), ("good", "echo USING ISO VERSION: x; echo dsnakesos-ready; sleep 5"), ("bad", "echo error: failed retrieving file; exit 1")):
    (tmp / "bin" / name).write_text(f"#!/bin/sh\n{code}\n")
    (tmp / "bin" / name).chmod(0o755)
os.environ["PATH"] = f"{tmp}/bin:{os.environ['PATH']}"
os.environ["DSNAKESOS_INSTALLER"] = str(tmp / "bin/bad")
start = load(ROOT / "settings/live-rootfs/usr/bin/dsnakesos-install")
# On the USB both packages share one folder
from shutil import copytree  # noqa: E402

copytree(CONTROL, tmp / "control")
copytree(ROOT / "settings/live-rootfs/usr/share/dsnakesos/control", tmp / "control", dirs_exist_ok=True)
opener = start.Start()
engine2, win2 = window(tmp / "control/Starting.qml", opener)
wait(900)
assert "failed retrieving" in opener.property("problem"), "says what went wrong"
shot(win2, "installer-problem")
start.SCRIPT = str(tmp / "bin/good")
opener.again()
wait(900)
assert opener.property("problem") == "" and opener.property("text") == "Opening the installer"
shot(win2, "installer-start")
quits = []
app.aboutToQuit.connect(lambda: quits.append(1))
put("open", "")
QTimer.singleShot(8000, app.exit)
began = time.monotonic()
app.exec()
assert time.monotonic() - began < 6, "closes when the installer is there"
errors = [e for e in errors if "Unknown File" not in e and "Failed to get image" not in e]
assert not errors, errors
print("tasks OK")
