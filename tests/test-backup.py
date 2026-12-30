#!/usr/bin/env python3
"""DSnakes Backup with real copies, DSnakes Phone with a stand-in phone, and
"Will it work on this PC?". Needs PySide6 and rsync.   test-backup.py [SCREENSHOT_DIR]"""
import importlib.machinery
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")
os.environ["QT_QUICK_CONTROLS_STYLE"] = "Basic"
ROOTFS = Path(__file__).resolve().parent.parent / "settings/rootfs"
sys.dont_write_bytecode = True
tmp = Path(tempfile.mkdtemp())
home, disk, bin_ = tmp / "home", tmp / "disk", tmp / "bin"
for d in (home, disk, bin_, tmp / "run"):
    d.mkdir()


def stub(name, text):
    (bin_ / name).write_text("#!/bin/bash\n" + text)
    (bin_ / name).chmod(0o755)


for name in ("notify-send", "udisksctl", "busctl", "xdg-open", "pkexec"):
    stub(name, f'echo "{name} $*" >> {tmp}/log\n')
stub("systemctl", "exit 3\n")
stub("systemd-run", f'echo "systemd-run $*" >> {tmp}/log\n')
os.environ.update(PATH=f"{bin_}:{os.environ['PATH']}", HOME=str(home), XDG_RUNTIME_DIR=str(tmp / "run"), XDG_STATE_HOME=str(tmp / "state"),
                  DSNAKESOS_CONTROL=str(ROOTFS / "usr/share/dsnakesos/control"))
sys.path.insert(0, str(ROOTFS / "usr/lib/dsnakesos"))


def program(name):
    loader = importlib.machinery.SourceFileLoader(name.replace("-", "_"), str(ROOTFS / "usr/bin" / name))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(module)
    return module


backup, phone = program("dsnakesos-backup"), program("dsnakesos-phone")
logged = lambda: (tmp / "log").read_text() if (tmp / "log").exists() else ""  # noqa: E731

# --- which disks are offered -------------------------------------------------
part = lambda path, **more: {"path": path, "size": 64 * 10**9, "fstype": "exfat", "mountpoints": [None], **more}  # noqa: E731
listing = [
    {"path": "/dev/sda", "size": 10**12, "tran": "sata", "children": [part("/dev/sda1", fstype="btrfs", mountpoints=["/", "/home"]), part("/dev/sda2", fstype="ntfs")]},
    {"path": "/dev/sdb", "size": 64 * 10**9, "tran": "usb", "children": [part("/dev/sdb1", label="STICK"), part("/dev/sdb2", size=10**8)]},
    {"path": "/dev/sdc", "size": 4 * 10**9, "tran": "usb", "fstype": "iso9660", "mountpoints": ["/run/archiso/bootmnt"]},
    {"path": "/dev/sdd", "size": 64 * 10**9, "tran": "usb", "children": [part("/dev/sdd1", ro=True)]},
    {"path": "/dev/sde", "size": 10**12, "tran": "sata", "children": [part("/dev/sde1", mountpoints=["/run/media/me/Data"], label="Data")]}]
assert [(d["path"], d["name"]) for d in backup.disks(listing)] == [("/dev/sdb1", "STICK"), ("/dev/sde1", "Data")], backup.disks(listing)

# --- copy, change, copy again, lose, put back ---------------------------------
for name, text in {"Documents/letter.txt": "one", "Documents/ł é/deep file.txt": "deep", "Pictures/a.jpg": "x" * 5000, "notes.txt": "loose", "Downloads/big.part": "half", ".secret/key": "hidden"}.items():
    (home / name).parent.mkdir(parents=True, exist_ok=True)
    (home / name).write_text(text)
(home / "link").symlink_to("/etc")
backup.save(backup.MEMORY, {"skip": ["Pictures"]})
assert backup.main(["copy", str(disk)]) == 0, backup.load(backup.STATE)
base = disk / backup.FOLDER / backup.mine()
have = sorted(str(p.relative_to(base / "Files")) for p in (base / "Files").rglob("*") if p.is_file())
assert have == ["Documents/letter.txt", "Documents/ł é/deep file.txt", "notes.txt"], have
assert backup.load(backup.STATE) == {"state": "done", "kind": "copy", "problems": 0} and backup.load(backup.MEMORY)["when"] and "notify-send" in logged()
os.utime(home / "Documents/letter.txt", (1, 1))
(home / "Documents/letter.txt").write_text("two, longer")
(home / "notes.txt").unlink()
backup.save(backup.MEMORY, {})
assert backup.main(["copy", str(disk)]) == 0
assert (base / "Files/Documents/letter.txt").read_text() == "two, longer" and (base / "Files/Pictures/a.jpg").exists()
older = list((base / "Older versions").rglob("letter.txt"))
assert len(older) == 1 and older[0].read_text() == "one", older
assert (base / "Files/notes.txt").exists(), "a removed file must stay in the backup"
(home / "Documents/letter.txt").write_text("newer than the backup")
shutil.rmtree(home / "Pictures")
assert backup.main(["restore", str(base)]) == 0
assert (home / "notes.txt").read_text() == "loose" and (home / "Pictures/a.jpg").exists()
assert (home / "Documents/letter.txt").read_text() == "newer than the backup", "putting back must not overwrite"

# --- when it can't -------------------------------------------------------------
real = shutil.disk_usage
backup.shutil.disk_usage = lambda p: type("U", (), {"free": 100 * 10**6 + 10, "total": 1, "used": 1})()
(home / "Documents/large.bin").write_bytes(b"1" * 4000)
assert backup.main(["copy", str(disk)]) == 1 and backup.load(backup.STATE)["why"] == "full"
assert not (base / "Files/Documents/large.bin").exists(), "must look before it copies"
backup.shutil.disk_usage = real
assert backup.main(["copy", "/proc/nowhere"]) == 1 and backup.load(backup.STATE)["why"] == "readonly"
assert backup.main(["restore", str(tmp / "nothing")]) == 1 and backup.load(backup.STATE)["why"] == "gone"
assert subprocess.run([str(ROOTFS / "usr/bin/dsnakesos-backup"), "remove", "x"], capture_output=True, check=False).returncode

# --- the phone -----------------------------------------------------------------
said = "- Pixel 9: 0123456789abcdef (paired and reachable)\n- Tab (old): fedcba9876543210 (paired)\n- iPhone: aaaabbbbccccdddd (reachable)\n- Bad: x;reboot (reachable)\n2 devices found\n"
found = phone.devices(said)
assert [(d["name"], d["paired"], d["near"]) for d in found] == [("Pixel 9", True, True), ("Tab (old)", True, False), ("iPhone", False, True)], found
assert phone.devices(None) == []
stub("kdeconnect-cli", f'echo "kdeconnect-cli $*" >> {tmp}/log\n[ "$1" != --list-devices ] || cat {tmp}/phones\n')
(tmp / "phones").write_text(said)
# Reminders on the phone: only phones that are connected and near, only when you want it
import dsnakes_phone  # noqa: E402
import threading  # noqa: E402
dsnakes_phone.also("quiet")
assert "ping" not in logged() and not dsnakes_phone.wanted()
dsnakes_phone.want(True)
dsnakes_phone.also("07:30  Work; reboot")
for t in threading.enumerate():
    if t is not threading.current_thread():
        t.join(10)
assert logged().count("ping") == 1 and "--device 0123456789abcdef --ping-msg=07:30  Work; reboot" in logged(), logged()
dsnakes_phone.want(False)
assert not dsnakes_phone.wanted()
stub("qrencode", 'while [ "$1" != -o ]; do shift; done; echo "<svg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 9 9\'><path d=\'M0 0h4v4H0zM5 5h4v4H5z\'/></svg>" > "$2"\n')
stub("kdialog", f'echo "{home}/Documents/letter.txt"; echo "{home}/notes.txt"\n')

# --- the windows ---------------------------------------------------------------
import dsnakes_ui as ui  # noqa: E402
from PySide6.QtCore import QEventLoop, QTimer  # noqa: E402
from PySide6.QtQml import QQmlApplicationEngine  # noqa: E402

shots = Path(sys.argv[1]) if len(sys.argv) > 1 else None
errors = []


def wait(ms):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def items(item, name):
    out = [item] if item.objectName() == name and item.isVisible() else []
    return out + [x for c in item.childItems() for x in items(c, name)]


def use(module, steps, *args):
    """Opens the program's own window and does the steps in it."""
    class Engine(QQmlApplicationEngine):
        def __init__(self):
            super().__init__()
            self.warnings.connect(lambda w: errors.extend(x.toString() for x in w))
            QTimer.singleShot(400, self.go)

        def go(self):
            win = self.rootObjects()[0]

            def press(name, n=0):
                found = items(win.contentItem(), name)
                assert len(found) > n, f"{name}: {len(found)} found"
                found[n].clicked.emit()
                wait(250)

            def shot(name):
                wait(250)
                if shots:
                    shots.mkdir(parents=True, exist_ok=True)
                    win.grabWindow().save(str(shots / f"{name}.png"))
            try:
                steps(win, press, shot)
            except BaseException as e:  # noqa: BLE001
                errors.append(repr(e))
            ui.QGuiApplication.instance().quit()
    ui.QQmlApplicationEngine = Engine
    ui.QGuiApplication = type("App", (), {"__new__": lambda cls, *a: ui.REAL.instance() or ui.REAL([]), "instance": staticmethod(lambda: ui.REAL.instance())})
    module.window(*args)
    assert not errors, errors


ui.REAL = ui.QGuiApplication
stub("lsblk", f"cat {tmp}/disks\n")
one = {"blockdevices": [{"path": "/dev/sdb", "size": 64 * 10**9, "tran": "usb", "children": [part("/dev/sdb1", label="STICK", mountpoints=[str(disk)])]}]}


def backing_up(win, press, shot):
    assert not items(win.contentItem(), "disk")
    (tmp / "disks").write_text(json.dumps(one))
    win.property("backend").refresh()
    wait(200)
    shot("backup")
    press("folder", 1)
    assert backup.load(backup.MEMORY)["skip"] == ["Downloads"], backup.load(backup.MEMORY)
    press("folder", 1)
    press("copy")
    assert f"dsnakesos-backup copy {disk}" in logged(), logged()
    backup.busy = lambda: True
    backup.say("busy", name="Copying your files", percent=42)
    wait(900)
    shot("backup-busy")
    backup.say("done", kind="copy", problems=0)
    wait(900)
    assert items(win.contentItem(), "state")[0].property("text") == "Your files are safe"
    shot("backup-done")
    press("ok")
    press("back")
    shot("backup-back")
    backup.busy = lambda: False
    press("from")
    assert f"dsnakesos-backup restore {base}" in logged(), logged()
    backup.say("failed", why="full", need=5 * 10**9, free=10**9)
    wait(900)
    assert "5.0 GB" in items(win.contentItem(), "explain")[0].property("text")
    press("ok")
    press("restart")
    assert "logoutAndReboot" not in logged(), "restarted without asking"


def phoning(win, press, shot):
    wait(1200)
    assert len(items(win.contentItem(), "phone")) == 2
    press("ring")
    press("send")
    wait(600)
    text = logged()
    assert "--device 0123456789abcdef --ring" in text and text.count("--share") == 2, text
    win.findChild(ui.QObject, "said").close()
    toggle = items(win.contentItem(), "reminders")[0]
    assert not toggle.property("checked") and not [i for i in items(win.contentItem(), "try") if i.isVisible()]
    toggle.click()
    wait(200)
    assert dsnakes_phone.wanted()
    shot("phone")
    press("try")
    wait(600)
    assert "--ping-msg=This is how" in logged()


def new_phone(win, press, shot):
    wait(1200)
    press("allow")
    assert "admin phone-on" in logged()
    press("pair")
    wait(500)
    assert "--device aaaabbbbccccdddd --pair" in logged()
    win.findChild(ui.QObject, "said").close()
    shot("phone-new")


(tmp / "disks").write_text('{"blockdevices": []}')
use(backup, backing_up)
use(phone, phoning, str(tmp))
(tmp / "phones").write_text("- iPhone: aaaabbbbccccdddd (reachable)\n")
use(phone, new_phone, str(tmp))

# --- will it work here? ----------------------------------------------------------
stub("lspci", """printf '00:02.0 VGA compatible controller: Intel Corporation UHD (rev 05)\\n\\tKernel driver in use: i915\\n02:00.0 Network controller: Broadcom BCM43 (rev 01)\\n\\tKernel modules: bcma\\n'\n""")
stub("nmcli", "echo none\n")
(tmp / "disks").write_text(json.dumps({"blockdevices": [
    {"path": "/dev/nvme0n1", "type": "disk", "size": 32 * 10**9, "tran": "nvme", "children": [{"path": "/dev/nvme0n1p3", "type": "part", "fstype": "ntfs"}]},
    {"path": "/dev/sdb", "type": "disk", "size": 64 * 10**9, "tran": "usb", "rm": True}]}))
rows = {r["title"]: r for r in ui.fits()}
assert not rows["Disk"]["good"] and "32 GB" in rows["Disk"]["text"] and not rows["Windows"]["good"], rows
assert rows["Graphics"]["good"] and not rows["Network"]["good"] and "Broadcom BCM43." in rows["Network"]["text"] + ".", rows["Network"]
(tmp / "disks").write_text('{"blockdevices": []}')
assert "AHCI" in {r["title"]: r for r in ui.fits()}["Disk"]["text"]
stub("lsblk", "exit 1\n")
assert ui.fits(), "must never fail without its programs"
shutil.rmtree(tmp)
print("backup, phone and PC check OK")
os._exit(0)
