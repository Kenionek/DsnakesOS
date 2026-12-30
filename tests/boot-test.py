#!/usr/bin/env python3
"""Boots the image in QEMU, waits for the desktop, uses the Start menu and
saves screenshots.   boot-test.py ISO OUTPUT_DIR"""
import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

iso, out = sys.argv[1:]
os.makedirs(out, exist_ok=True)
# What must be readable in a picture; a window that didn't open fails the test
NEWEST = json.loads((Path(__file__).resolve().parent.parent / "settings/rootfs/usr/share/dsnakesos/control/whatsnew.json").read_text())[0]
EXPECTED = {
    "09-settings": "Settings", "11-hello-look": "Your look", "12-hello-help": "Short guides", "15-theme-gaming": "Your look",
    "15-theme-light": "Your look", "17-about": "What is DSnakes", "17-new": NEWEST["title"], "17-packs": "What do you use",
    "17-instead": "What did you use", "17-webapps": "Websites as apps", "17-report": "Report a problem", "17-timer": "Focus", "17-timer-alarms": "No alarms yet", "13f-missed": "Clear all",
    "17-tour-polish": "Menu Start", "17-family": "DSnakes Family", "17-weather": "Amsterdam", "17-pc-check": "Will it work on this PC",
    "17-backup": "Back up your files", "17-phone": "Connect your phone", "17-dutch": "Systeem", "17-friends": "DSnakes Friends",
    "18-music": "DSnakes Music", "18-watch": "Shorts", "18-tutorials": "What do you want to learn", "18-live": "What kind of stream",
    "18-games": "once you install them", "18-share-film": "Drag the ends"}


def readable(name):
    picture = subprocess.run(["convert", f"{out}/{name}.png", "-colorspace", "Gray", "-resize", "200%", "-negate", "png:-"], capture_output=True, check=True).stdout
    text = subprocess.run(["tesseract", "-", "-", "--psm", "11"], input=picture, capture_output=True, check=True, env={**os.environ, "OMP_THREAD_LIMIT": "1"}).stdout.decode()
    return EXPECTED[name].lower() in " ".join(text.split()).lower()


def light(name):
    return float(subprocess.run(["convert", f"{out}/{name}.png", "-colorspace", "Gray", "-format", "%[fx:mean]", "info:"], capture_output=True, text=True, check=True).stdout) > 0.5


def judge():
    with ThreadPoolExecutor(4) as pool:
        problems = [f"{name}: '{EXPECTED[name]}' isn't on the screen" for name, fine in zip(EXPECTED, pool.map(readable, EXPECTED), strict=True) if not fine]
    if not light("15-theme-light"):
        problems.append("15-theme-light: the light theme isn't light")
    print(*(problems or ["ok   every window opened"]), sep="\n", flush=True)
    return problems


if iso == "--judge":  # only look at pictures that are there already
    sys.exit(1 if judge() else 0)
sock = os.path.join(out, "qmp.sock")
firmware = next(p for p in ("/usr/share/OVMF/OVMF_CODE_4M.fd", "/usr/share/OVMF/OVMF_CODE.fd") if os.path.exists(p))
vm = subprocess.Popen([
    "qemu-system-x86_64", "-machine", "q35,accel=kvm", "-cpu", "host", "-smp", "4", "-m", "8G",
    "-drive", f"if=pflash,format=raw,readonly=on,file={firmware}",
    "-cdrom", iso, "-device", "virtio-vga,xres=1600,yres=900", "-display", "none",
    "-nic", "user,model=virtio-net-pci", "-usb", "-device", "usb-tablet",
    "-serial", f"file:{out}/serial.log", "-qmp", f"unix:{sock},server=on,wait=off"])

for _ in range(50):
    if os.path.exists(sock):
        break
    time.sleep(0.2)
conn = socket.socket(socket.AF_UNIX)
conn.connect(sock)
stream = conn.makefile("rw")
stream.readline()


def qmp(command, **arguments):
    stream.write(json.dumps({"execute": command, "arguments": arguments}) + "\n")
    stream.flush()
    while True:
        reply = json.loads(stream.readline())
        if "error" in reply:
            raise RuntimeError(reply["error"])
        if "return" in reply:
            return


def shot(name):
    qmp("screendump", filename=os.path.abspath(f"{out}/{name}.png"), format="png")
    time.sleep(1)
    print("saved", name, os.path.getsize(f"{out}/{name}.png"), flush=True)


def keys(*names):
    qmp("send-key", keys=[{"type": "qcode", "data": n} for n in names])
    time.sleep(0.15)


qmp("qmp_capabilities")
try:
    time.sleep(8)
    shot("01-boot-menu")
    started = time.monotonic() - 9
    for second in (16, 20, 25, 30, 36, 42, 48, 60, 120, 180):  # start-up animation, splash, desktop
        time.sleep(max(0, started + second - time.monotonic()))
        shot(f"02-after-{second:03d}s")
    shot("03-hello")
    keys("esc")  # close DSnakes Hello
    time.sleep(4)
    shot("04-desktop")
    keys("meta_l")
    time.sleep(5)
    shot("05-start-menu")
    for letter in ("p", "i", "z", "z", "a", "spc", "r", "e", "c", "i", "p", "e"):
        keys(letter)
    time.sleep(6)
    shot("06-start-menu-search")
    keys("esc")
    time.sleep(1)
    for letter in "tetris":
        keys(letter)
    time.sleep(4)
    shot("06-start-menu-game")
    keys("esc")
    keys("esc")
    keys("meta_l")
    time.sleep(3)
    for letter in "firefox":
        keys(letter)
    time.sleep(3)
    keys("ret")
    time.sleep(40)
    shot("07-browser")
    keys("alt", "f4")
    time.sleep(3)
    keys("meta_l")
    time.sleep(3)
    for letter in "konsole":
        keys(letter)
    time.sleep(3)
    keys("ret")
    time.sleep(8)
    shot("08-terminal")

    def command(text):
        # A menu that is still closing can eat the first key: a space does no harm
        time.sleep(1)
        keys("spc")
        time.sleep(0.5)
        assert not set(text) - set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_ /.="), f"this test can't type all of: {text}"
        for c in text:
            if c.isupper() or c == "_":
                keys("shift", "minus" if c == "_" else c.lower())
            else:
                keys({"-": "minus", " ": "spc", "/": "slash", ".": "dot", "=": "equal"}.get(c, c))
        keys("ret")

    command("dsnakesos-control")
    time.sleep(12)
    shot("09-settings")
    keys("alt", "f4")
    time.sleep(3)
    command("dsnakesos-control advanced")
    time.sleep(10)
    shot("10-settings-advanced")
    keys("alt", "f4")
    time.sleep(3)
    for number, page in enumerate(("look", "help"), 11):
        command(f"dsnakesos-hello {page}")
        time.sleep(10)
        shot(f"{number}-hello-{page}")
        keys("esc")
        time.sleep(3)
    keys("ctrl", "shift", "esc")
    time.sleep(12)
    shot("13-task-manager")
    keys("alt", "f4")
    time.sleep(3)
    command("dsnakesos-tasks performance")
    time.sleep(12)
    shot("13c-task-performance")
    keys("alt", "f4")
    time.sleep(3)
    keys("meta_l", "a")
    time.sleep(7)
    shot("13d-quick-settings")
    keys("esc")
    time.sleep(2)
    for _ in range(2):
        command("dsnakesos-timer ring alarm")
        time.sleep(2)
    # What Browse brings has to be taken in, and be gone
    command("systemctl --user is-active dsnakesos-notes.path")
    command("cp /etc/hostname .config/dsnakesos/notes-in/x.json")
    time.sleep(3)
    command("ls -A .config/dsnakesos/notes-in")
    command("dsnakesos-agenda 2026 12")
    keys("meta_l", "n")
    time.sleep(6)
    shot("13f-missed")
    keys("esc")
    time.sleep(2)
    command("command -v kstart")
    command("dsnakesos-quick state")
    time.sleep(5)
    shot("13e-quick-state")
    command("dsnakesos-gamemode on")
    time.sleep(3)
    command("journalctl --user -u dsnakesos-gamemode -n 8 --no-pager")
    time.sleep(3)
    shot("13b-game-mode")
    command("dsnakesos-gamemode off")
    command("dsnakesos-move-in")
    time.sleep(6)
    shot("13c-move-in")
    keys("esc")
    time.sleep(1)
    command("dsnakesos-help")
    time.sleep(20)
    shot("14-help")
    keys("alt", "f4")
    time.sleep(3)
    for theme in ("gaming", "light"):
        command(f"dsnakesos-look theme {theme}")
        time.sleep(12)
        command("dsnakesos-hello look")
        time.sleep(9)
        shot(f"15-theme-{theme}")
        keys("esc")
        time.sleep(2)
        keys("meta_l")
        time.sleep(4)
        shot(f"15-theme-{theme}-start")
        keys("esc")
        keys("esc")
        time.sleep(1)
    command("dsnakesos-look theme dsnakes")
    time.sleep(8)
    command("dsnakesos-look live on")
    time.sleep(5)
    shot("16-moving-1")
    time.sleep(12)
    shot("16-moving-2")
    command("dsnakesos-snake")
    time.sleep(6)
    keys("spc")
    time.sleep(1)
    shot("17-snake")
    keys("esc")
    time.sleep(2)
    command("dsnakesos-hello about")
    time.sleep(8)
    shot("17-about")
    keys("esc")
    time.sleep(2)
    command("dsnakesos-hello new")
    time.sleep(8)
    shot("17-new")
    keys("esc")
    time.sleep(2)
    command("dsnakes-browse")
    time.sleep(25)
    shot("17-browse")
    keys("ctrl", "shift", "q")
    time.sleep(4)
    keys("alt", "f4")
    time.sleep(3)
    command("DSNAKESOS_SHOW_ALL=1 dsnakesos-hello packs")
    time.sleep(8)
    shot("17-packs")
    keys("esc")
    time.sleep(2)
    command("dsnakesos-instead")
    time.sleep(8)
    shot("17-instead")
    keys("esc")
    time.sleep(2)
    command("dsnakesos-webapps")
    time.sleep(8)
    shot("17-webapps")
    keys("esc")
    time.sleep(2)
    command("dsnakesos-report")
    time.sleep(8)
    shot("17-report")
    keys("esc")
    time.sleep(2)
    command("dsnakesos-timer alarms")
    time.sleep(9)
    shot("17-timer-alarms")
    keys("alt", "f4")
    time.sleep(3)
    command("dsnakesos-timer")
    time.sleep(8)
    shot("17-timer")
    keys("esc")
    time.sleep(2)
    command("LC_ALL=pl_PL.UTF-8 LANGUAGE=pl DSNAKESOS_SHOW_ALL=1 dsnakesos-hello tour")
    time.sleep(8)
    shot("17-tour-polish")
    keys("esc")
    time.sleep(2)
    command("dsnakesos-family")
    time.sleep(8)
    shot("17-family")
    keys("esc")
    time.sleep(2)
    command("dsnakesos-weather amsterdam")
    time.sleep(8)
    keys("meta_l", "d")
    time.sleep(4)
    shot("17-weather")
    keys("meta_l", "d")
    time.sleep(2)
    command("dsnakesos-hello check")
    time.sleep(8)
    shot("17-pc-check")
    keys("esc")
    time.sleep(2)
    command("dsnakesos-backup")
    time.sleep(8)
    shot("17-backup")
    keys("esc")
    time.sleep(2)
    command("dsnakesos-phone")
    time.sleep(8)
    shot("17-phone")
    keys("esc")
    time.sleep(2)
    command("LC_ALL=nl_NL.UTF-8 LANGUAGE=nl dsnakesos-control system")
    time.sleep(8)
    shot("17-dutch")
    keys("alt", "f4")  # Esc empties the search box there
    time.sleep(2)
    command("dsnakesos-friends")
    time.sleep(8)
    shot("17-friends")
    keys("esc")
    time.sleep(2)
    command("dsnakesos-music")
    time.sleep(12)
    shot("18-music")
    keys("alt", "f4")
    time.sleep(2)
    for name, start in (("watch", "dsnakesos-watch"), ("tutorials", "dsnakesos-watch tutorials"), ("live", "dsnakesos-stream"), ("games", "dsnakesos-games"), ("storage", "dsnakesos-storage"), ("notes", "dsnakesos-notes new"), ("fix", "dsnakesos-fix"), ("fix-sound", "dsnakesos-fix sound"), ("recorder", "dsnakesos-recorder"), ("share-film", "dsnakesos-share /tmp/clip.mp4"), ("convert", "dsnakesos-convert /tmp/clip.mp4")):
        if name == "share-film":
            command("ffmpeg -y -f lavfi -i testsrc2=s=1280x720 -t 8 -pix_fmt yuv420p /tmp/clip.mp4")
            time.sleep(8)
        command(start)
        time.sleep(12)
        shot(f"18-{name}")
        keys("alt", "f4")
        time.sleep(2)
    command("notify-send -a DsnakesOS -i dsnakes Hello This-is-a-message")
    time.sleep(2)
    shot("19-pop-up")
    time.sleep(6)
    command("dolphin")
    time.sleep(10)
    shot("19-files")
    keys("alt", "f4")
    time.sleep(2)
    command("dsnakesos-look wallpaper DsnakesOS-Scales")
    time.sleep(5)
    keys("meta_l", "d")
    time.sleep(3)
    shot("19-scales")
    keys("meta_l", "d")
    time.sleep(2)
    command("dsnakesos-saver")
    time.sleep(8)
    shot("19-screensaver")
    keys("esc")
    time.sleep(2)
    command("dsnakesos-look lock moving")
    time.sleep(3)
    keys("meta_l", "l")  # last: nothing here has to get past it
    time.sleep(8)
    shot("19-lock-screen")
    time.sleep(4)
    shot("19-lock-screen-later")
    if vm.poll() is not None:
        sys.exit("the virtual machine stopped by itself")
finally:
    vm.kill()
    vm.wait()
    os.path.exists(sock) and os.unlink(sock)
sys.exit(1 if judge() else 0)
