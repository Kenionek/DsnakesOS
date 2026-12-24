#!/usr/bin/env python3
"""Installs DsnakesOS on an empty disk in QEMU, the way a person does it: reads
the screen, clicks and types. Then starts from that disk, updates it, signs in
against a stand-in for the DSnakes server, and starts it once more.
install-test.py ISO OUTPUT_DIR
With BIG=1 the system is set back five weeks first, so the update is a big one."""
import base64
import csv
import http.server
import importlib.util
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
iso, out = sys.argv[1], Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
WIDTH, HEIGHT = 1600, 900
USER, PASSWORD = "tester", "snake-disk-42"
spec = importlib.util.spec_from_file_location("mock", HERE / "test_account.py")
mock = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mock)
reports, agents = {}, set()


class Host(mock.Server):
    """What the virtual machine sees at 10.0.2.2: our scripts, a place for its
    reports, and the stand-in DSnakes server under /api."""
    def do_GET(self):
        if self.path in ("/live", "/check", "/again", "/older", "/why", "/repair"):
            data = (HERE.parent / "settings/live-rootfs/usr/bin/dsnakesos-repair-installer" if self.path == "/repair" else HERE / "install" / (self.path[1:] + ".sh")).read_bytes()
            self.send_response(200)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            return self.wfile.write(data)
        if self.path.startswith("/source/"):  # made by make-test-source.sh
            file = HERE.parent / "packaging/out/test-source" / os.path.basename(self.path)
            if not file.is_file():
                return self.reply(404, {})
            self.send_response(200)
            self.send_header("Content-Length", str(file.stat().st_size))
            self.end_headers()
            with open(file, "rb") as f:
                return shutil.copyfileobj(f, self.wfile)
        self.path = self.path.removeprefix("/api")
        agents.add(self.headers.get("User-Agent"))
        if self.path == "/auth/me" and self.headers.get("Authorization", "").removeprefix("Bearer ") in mock.Server.access:
            return self.reply(200, {"id": 1, "displayName": "Test Snake", "username": "test", "level": 7, "totalXp": 700})
        return super().do_GET()

    def do_POST(self):
        if self.path.startswith("/report/"):
            name = "".join(c for c in self.path[8:] if c.isalnum() or c in "-_")
            text = self.rfile.read(int(self.headers["Content-Length"])).decode(errors="replace")
            reports[name] = text
            (out / f"{name}.txt").write_text(text)
            return self.reply(200, {})
        self.path = self.path.removeprefix("/api")
        agents.add(self.headers.get("User-Agent"))
        return super().do_POST()


threading.Thread(target=http.server.ThreadingHTTPServer(("0.0.0.0", 8000), Host).serve_forever, daemon=True).start()


# dark text, light text, and light text on a green or a purple button
LOOKS = (["-colorspace", "Gray"], ["-colorspace", "Gray", "-negate"], ["-channel", "R", "-separate", "-negate"], ["-channel", "G", "-separate", "-negate"])


def read_page(path, n):
    picture, found = work / f"ocr-{n}.png", []
    subprocess.run(["convert", str(path), *LOOKS[n], "-resize", "200%", str(picture)], check=True)
    text = subprocess.run(["tesseract", str(picture), "-", "--psm", "11", "tsv"], capture_output=True, text=True, check=True, env={**os.environ, "OMP_THREAD_LIMIT": "1"}).stdout
    for row in csv.DictReader(io.StringIO(text), delimiter="\t", quoting=csv.QUOTE_NONE):
        if (row["text"] or "").strip():
            line = (n, row["block_num"], row["par_num"], row["line_num"])
            found.append((line, row["text"].strip().lower(), (int(row["left"]) + int(row["width"]) / 2) / 2, (int(row["top"]) + int(row["height"]) / 2) / 2))
    return found


class Machine:
    def __init__(self, cdrom):
        self.sock = out / "qmp.sock"
        self.sock.unlink(missing_ok=True)
        code = next(p for p in ("/usr/share/OVMF/OVMF_CODE_4M.fd", "/usr/share/OVMF/OVMF_CODE.fd") if os.path.exists(p))
        self.vm = subprocess.Popen([
            "qemu-system-x86_64", "-machine", "q35,accel=kvm", "-cpu", "host", "-smp", "4", "-m", "8G",
            "-drive", f"if=pflash,format=raw,readonly=on,file={code}", "-drive", f"if=pflash,format=raw,file={VARS}",
            "-drive", f"if=virtio,format=qcow2,discard=unmap,cache=unsafe,file={DISK}", *(["-cdrom", iso, "-boot", "d"] if cdrom else []),
            "-device", f"virtio-vga,xres={WIDTH},yres={HEIGHT}", "-display", "none",
            "-nic", "user,model=virtio-net-pci", "-usb", "-device", "usb-tablet", "-qmp", f"unix:{self.sock},server=on,wait=off"])
        while not self.sock.exists():
            time.sleep(0.2)
        conn = socket.socket(socket.AF_UNIX)
        conn.connect(str(self.sock))
        self.stream = conn.makefile("rw")
        self.stream.readline()
        self.qmp("qmp_capabilities")

    def qmp(self, command, **arguments):
        self.stream.write(json.dumps({"execute": command, "arguments": arguments}) + "\n")
        self.stream.flush()
        while True:
            reply = json.loads(self.stream.readline())
            if "error" in reply:
                raise RuntimeError(reply["error"])
            if "return" in reply:
                return

    def off(self):
        self.qmp("quit")
        self.vm.wait(20)

    def shot(self, name):
        path = out / f"{name}.png"
        self.qmp("screendump", filename=str(path.absolute()), format="png")
        time.sleep(0.5)
        return path

    def words(self):
        """Everything readable on the screen: (word, x, y), dark or light."""
        path, found = self.shot("now"), []
        with ThreadPoolExecutor() as pool:
            for page in pool.map(lambda n: read_page(path, n), range(len(LOOKS))):
                found += page
        return found

    def find(self, *phrases):
        """The middle of the first of these phrases that is on the screen."""
        words = self.words()
        for phrase in phrases:
            wanted = phrase.lower().split()
            for i in range(len(words) - len(wanted) + 1):
                part = words[i:i + len(wanted)]
                if len({w[0] for w in part}) == 1 and all(p in w[1] for p, w in zip(wanted, part)):
                    return sum(w[2] for w in part) / len(part), sum(w[3] for w in part) / len(part)
        return None

    def wait(self, *phrases, seconds=60, every=2):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            place = self.find(*phrases)
            if place:
                return place
            time.sleep(every)
        self.stuck(f"never saw {phrases}")

    def stuck(self, why):
        """Stops, with the screen in the log: GitHub may refuse the pictures."""
        self.shot("stuck")
        self.tell("stuck")
        raise SystemExit(f"{why}; see stuck.png")

    def tell(self, name):
        small = subprocess.run(["convert", str(self.shot(name)), "-resize", "800x", "-quality", "45", "jpg:-"], capture_output=True, check=True).stdout
        text = base64.b64encode(small).decode()
        print("READS", name, " ".join(w[1] for w in self.words() if w[0][0] < 2)[:1500])
        for i in range(0, len(text), 4000):
            print("PICTURE", name, text[i:i + 4000])
        sys.stdout.flush()

    def click(self, x, y, times=1):
        self.qmp("input-send-event", events=[{"type": "abs", "data": {"axis": a, "value": int(v * 32767 / m)}} for a, v, m in (("x", x, WIDTH), ("y", y, HEIGHT))])
        time.sleep(0.3)
        for _ in range(times):
            for down in (True, False):
                self.qmp("input-send-event", events=[{"type": "btn", "data": {"button": "left", "down": down}}])
                time.sleep(0.08)
        time.sleep(0.7)

    def keys(self, *names):
        self.qmp("send-key", keys=[{"type": "qcode", "data": n} for n in names])
        time.sleep(0.12)

    def type(self, text, enter=True):
        plain = {"-": "minus", " ": "spc", "/": "slash", ".": "dot", "=": "equal"}
        shifted = {":": "semicolon", "|": "backslash", "_": "minus", "@": "2"}
        for c in text:
            if c in shifted or c.isupper():
                self.keys("shift", shifted.get(c, c.lower()))
            else:
                self.keys(plain.get(c, c))
        if enter:
            self.keys("ret")

    def terminal(self, text):
        self.keys("esc")
        time.sleep(2)
        self.keys("meta_l")
        time.sleep(4)
        self.type("konsole", enter=False)
        time.sleep(4)
        self.keys("ret")
        time.sleep(7)
        self.type(text)


def step(text):
    print(time.strftime("%H:%M:%S"), text, flush=True)


def reported(name, seconds):
    end = time.monotonic() + seconds
    while name not in reports and time.monotonic() < end:
        time.sleep(1)
    if name not in reports:
        machine.stuck(f"no report '{name}' after {seconds} s")
    return reports[name]


def judge(name, seconds):
    text = reported(name, seconds)
    print(text, flush=True)
    problems.extend(line for line in text.splitlines() if line.startswith("BAD"))


def sign_in_screen(name, seconds=150):
    """The login screen has no fixed words we can count on, so look for ours."""
    # The start menu must go on by itself, after 5 seconds
    menu = time.monotonic() + 40
    while machine.find("firmware setup", "blank entry"):
        if time.monotonic() > menu:
            machine.stuck("the PC waits in the start menu")
        time.sleep(3)
    end = time.monotonic() + seconds
    while not machine.find("password", USER) and time.monotonic() < end:
        time.sleep(4)
    time.sleep(3)
    machine.tell(name)  # typing works too when the screen reads differently
    machine.type(PASSWORD)
    time.sleep(35)


work = Path(os.environ.get("WORK", "/tmp/install-test"))
work.mkdir(exist_ok=True)
DISK, VARS = work / "disk.qcow2", work / "vars.fd"
subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", str(DISK), "50G"], check=True)
shutil.copy(next(p for p in ("/usr/share/OVMF/OVMF_VARS_4M.fd", "/usr/share/OVMF/OVMF_VARS.fd") if os.path.exists(p)), VARS)
problems = []
machine = Machine(cdrom=True)
try:
    step("start the USB image")
    time.sleep(75)
    machine.wait("network", seconds=150)
    machine.terminal("curl -s 10.0.2.2:8000/live | bash")
    reported("live-started", 40)
    step("open the installer")
    end = time.monotonic() + 200
    while not machine.find("next"):
        if "installer-problem" in reports or time.monotonic() > end:
            machine.stuck("the installer did not open:\n" + reports.get("installer-problem", "no reason known"))
        time.sleep(4)
    time.sleep(8)

    for page in range(1, 14):
        name = f"installer-{page:02d}"
        machine.shot(name)
        if machine.find("what is your name"):
            step("fill in the user")
            x, y = machine.find("what is your name")
            machine.click(x, y + 32)
            machine.type(USER, enter=False)  # the login name follows by itself
            x, y = machine.find("password to keep", "keep your account")
            machine.click(x, y + 32)
            machine.type(PASSWORD, enter=False)
            machine.keys("tab")
            machine.type(PASSWORD, enter=False)
            time.sleep(2)
            machine.shot(name + "-filled")
        elif machine.find("erase disk"):
            step("give it the whole disk")
            machine.click(*machine.find("erase disk"))
            time.sleep(3)
            machine.shot(name + "-erase")
        # Next, and on the last page Install, is the button left of Cancel
        x, y = machine.wait("cancel", seconds=30)
        machine.click(x - 103, y)
        time.sleep(5)
        install = machine.find("install now")
        if install:
            break
    else:
        machine.stuck("the installer never offered to install")
    step("install")
    machine.shot("installer-confirm")
    machine.click(*install)
    began, last = time.monotonic(), 0
    while True:
        time.sleep(15)
        if machine.find("all done", "installation failed", "has been installed"):
            break
        minutes = int((time.monotonic() - began) / 60)
        if minutes > last:
            last = minutes
            if minutes % 4 == 0:
                machine.shot(f"installing-{minutes:02d}")
                step(f"{minutes} minutes")
        if minutes > 45:
            raise SystemExit("still installing after 45 minutes")
    time.sleep(8)  # the last lines of the installer's log
    machine.shot("installed")
    if machine.find("installation failed"):
        log = reports.get("installer-log", "").splitlines()
        print("\n".join([x[:400] for x in log if "chwd:" in x or "error" in x.lower()][-120:] + log[-40:]))
        machine.stuck("the installation failed")
    step(f"installed in {(time.monotonic() - began) / 60:.0f} minutes")
    machine.off()

    step("start from the disk")
    machine = Machine(cdrom=False)
    for second in (8, 16, 24):
        time.sleep(8)
        machine.shot(f"first-start-{second:02d}s")
    sign_in_screen("first-login")
    machine.tell("first-desktop")
    machine.terminal("curl -s 10.0.2.2:8000/check | bash" + (" -s look" if os.environ.get("BIG") == "1" else ""))
    judge("system", 300)
    if os.environ.get("BIG") == "1":
        step("set the system back five weeks")
        machine.terminal("curl -s 10.0.2.2:8000/older | bash")
        judge("older", 3600)
        # It turns itself off: by now the screen is locked, so nothing can be typed
        try:
            machine.vm.wait(420)
        except subprocess.TimeoutExpired:
            print("note: the older system didn't turn off by itself", flush=True)
            machine.vm.kill()
            machine.vm.wait()
        machine = Machine(cdrom=False)
        time.sleep(60)
        if not machine.words():  # black: ask it why, on a text screen
            machine.keys("ctrl", "alt", "f3")
            time.sleep(5)
            for text in (USER, PASSWORD, "curl -s 10.0.2.2:8000/why | bash"):
                machine.type(text)
                time.sleep(5)
            print(reported("why", 60), flush=True)
            machine.stuck("the older system has a black screen")
        sign_in_screen("older-login")
        machine.terminal("curl -s 10.0.2.2:8000/check | bash -s update")
    step("update with the button")
    judge("source", 240)
    # Its button can't be read (a ring around it), so it is found from the text above
    x, y = machine.wait("updated together", seconds=150)
    words = machine.words()
    start = min(w[1:] for w in words if abs(w[3] - y) < 12 and w[1].startswith("everything"))
    machine.tell("update-ready")
    machine.click(start[1] + 26, y + 276)
    time.sleep(8)
    machine.tell("update-password")
    machine.type(PASSWORD)
    time.sleep(8)
    machine.tell("updating")
    machine.wait("restart to finish", "up to date", "try again", seconds=3300, every=5)
    machine.tell("update-result")
    judge("update", 120)
    step("sign in to the stand-in DSnakes")
    machine.wait("email address", seconds=60)
    machine.type("test@example.com")
    machine.wait("password for", seconds=30)
    machine.type("right")
    time.sleep(8)
    machine.tell("dsnakes-account")
    machine.keys("ret")
    judge("account", 90)
    machine.keys("meta_l")
    time.sleep(5)
    machine.tell("start-menu")
    machine.terminal("systemctl poweroff")  # like a person; pulling the plug loses what was just saved
    machine.vm.wait(300)

    step("start again, updated")
    machine = Machine(cdrom=False)
    time.sleep(15)
    sign_in_screen("second-login")
    machine.shot("second-desktop")
    machine.terminal("curl -s 10.0.2.2:8000/again | bash")
    judge("again", 90)
    machine.tell("second-browse")
    if agents != {"DsnakesOS/0.2"}:
        problems.append(f"BAD requests without our name: {agents}")
finally:
    machine.shot("last")
    machine.vm.kill()
    (out / "now.png").unlink(missing_ok=True)
    (out / "qmp.sock").unlink(missing_ok=True)
if problems:
    raise SystemExit("\n".join(problems))
print("installation OK")
