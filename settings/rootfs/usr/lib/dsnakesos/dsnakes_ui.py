"""What DSnakes Settings and DSnakes Hello share: they show plain data files
and can only start what is written in those files."""
import glob
import getpass
import json
import os
import pwd
import re
import shutil
import subprocess
import sys
import threading
import time

from PySide6.QtCore import QObject, QSize, QUrl, Property, Signal, Slot, QLocale, QTranslator
from PySide6.QtGui import QGuiApplication, QIcon
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest
from PySide6.QtQml import QQmlApplicationEngine, QQmlNetworkAccessManagerFactory
from PySide6.QtQuick import QQuickImageProvider

HOME = os.environ.get("DSNAKESOS_CONTROL", "/usr/share/dsnakesos/control")
GREETED = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "dsnakesos/welcomed")
LIVE = os.path.exists("/run/archiso") and "DSNAKESOS_SHOW_ALL" not in os.environ


class Words(QTranslator):
    """Our windows in your language, from i18n/LANGUAGE.json: English text to
    translated text, with # for a number. What isn't there stays English."""
    def __init__(self, language=None, parent=None):
        super().__init__(parent)
        self.words = {}
        for name in [language] if language else QLocale().uiLanguages():
            code = name.replace("_", "-").split("-")[0]
            if code == "en":
                break
            path = os.path.join(os.path.dirname(HOME), "i18n", code + ".json")
            if os.path.exists(path):
                with open(path, encoding="utf-8") as f:
                    self.words = json.load(f)
                break

    def isEmpty(self):
        return not self.words

    def find(self, text):
        word = text.strip()
        found = self.words.get(word)
        if found is None and word:
            numbers = re.findall(r"\d+(?:[.,]\d+)?", word)
            found = self.words.get(re.sub(r"\d+(?:[.,]\d+)?", "#", word)) if numbers else None
            for n in numbers if found else ():
                found = found.replace("#", n, 1)
        if found:
            return text.replace(word, found, 1)
        # Put together from lines or sentences: each on its own
        for cut in (r"(\n)", r"(?<=[.!?…])( )"):
            parts = re.split(cut, text)
            if len(parts) > 1:
                return "".join(self.find(p) if p.strip() else p for p in parts)
        return text

    def translate(self, _context, text, _comment=None, _n=-1):
        return self.find(text)


class Icons(QQuickImageProvider):
    def __init__(self):
        super().__init__(QQuickImageProvider.ImageType.Pixmap)

    def requestPixmap(self, name, size, requested):
        want = requested if requested.width() > 0 else QSize(48, 48)
        return QIcon.fromTheme(name, QIcon.fromTheme("application-x-executable")).pixmap(want)


class Named(QNetworkAccessManager):
    """Pictures in our windows are asked for by name too, like everything else."""
    def createRequest(self, operation, request, device=None):
        import dsnakes_account
        request = QNetworkRequest(request)
        request.setRawHeader(b"User-Agent", dsnakes_account.USER_AGENT.encode())
        return super().createRequest(operation, request, device)


class Names(QQmlNetworkAccessManagerFactory):
    def create(self, parent):
        return Named(parent)


def output(*command, timeout=60):
    """What a command prints, or None when it is missing or fails."""
    try:
        done = subprocess.run(command, capture_output=True, text=True, check=False, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def about():
    """This PC in a few words."""
    release = dict(re.findall(r'^(\w+)="?([^"\n]*)', read("/etc/os-release"), re.M))
    cpu = re.search(r"model name\s*:\s*(.+)", read("/proc/cpuinfo"))
    memory = re.search(r"MemTotal:\s*(\d+)", read("/proc/meminfo"))
    graphics = [re.sub(r".*\[(.+)\].*", r"\1", line.split('"')[5]) for line in (output("lspci", "-mm") or "").splitlines()
                if re.search(r'"(VGA|3D|Display)', line)]
    disk = shutil.disk_usage("/")
    me = pwd.getpwnam(getpass.getuser())
    return {
        "user": me.pw_gecos.split(",")[0] or me.pw_name,
        "system": release.get("PRETTY_NAME", "DsnakesOS"),
        "kernel": os.uname().release,
        "processor": re.sub(r"\((R|TM)\)|\bCPU\b|@.*|\d+-Core Processor", "", cpu[1]).strip() if cpu else "Unknown",
        "memory": f"{round(int(memory[1]) / 1048576)} GB" if memory else "Unknown",
        "graphics": " + ".join(graphics) or ("Virtual machine" if output("systemd-detect-virt", "--vm") else "Unknown"),
        "disk": f"{disk.free // 10**9} GB free of {disk.total // 10**9} GB",
    }


def checkup():
    """Looks at the PC and says what is fine and what could be better. Changes
    nothing. `fix` is the title of a setting that helps."""
    def row(title, good, text, fix=""):
        return {"title": title, "good": good, "text": text, "fix": "" if good else fix}

    rows = []
    try:
        found = subprocess.run(["checkupdates"], capture_output=True, text=True, check=False, timeout=90)
        count = len(found.stdout.splitlines())
        if found.returncode in (0, 2):  # 2: nothing to update
            rows.append(row("Updates", count == 0, f"{count} updates are waiting" if count else "Everything is up to date", "Install updates"))
        else:
            rows.append(row("Updates", False, "Couldn't look for updates. Are you online?", "Wi-Fi and internet"))
    except (OSError, subprocess.TimeoutExpired):
        rows.append(row("Updates", False, "Couldn't look for updates", "Install updates"))
    disk = shutil.disk_usage("/")
    rows.append(row("Disk space", disk.free > max(disk.total * 0.1, 5 * 10**9), f"{disk.free // 10**9} GB of {disk.total // 10**9} GB is free", "Clean up"))
    active = output("systemctl", "is-active", "ufw") == "active"
    rows.append(row("Firewall", active, "On" if active else "Off. Other devices on your network can reach this PC", "Firewall"))
    failed = output("systemctl", "--failed", "--no-legend", "--plain")
    names = [line.split()[0] for line in (failed or "").splitlines()]
    rows.append(row("Background services", failed == "", "All running" if failed == "" else "Did not start: " + ", ".join(names) if names else "Couldn't be checked", "Failed services"))
    if os.path.exists("/var/lib/dsnakesos/drivers-missing"):  # left by our installer
        rows.append(row("Drivers", False, "Couldn't be downloaded during the installation", "Install missing drivers"))
    current = os.path.isdir(f"/usr/lib/modules/{os.uname().release}")
    rows.append(row("Restart", current, "Not needed" if current else "A new kernel was installed. Restart to use it; until then some USB devices may not work"))
    btrfs = output("findmnt", "-no", "FSTYPE", "/") == "btrfs"
    if btrfs:
        snapshots = os.path.exists("/etc/snapper/configs/root")
        rows.append(row("Snapshots", snapshots, "On. You can go back if an update goes wrong" if snapshots else "Off. With snapshots you can go back if an update goes wrong", "Snapshots"))
    try:
        with open(os.path.join(os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state"), "dsnakesos/backup.json"), encoding="utf-8") as f:
            days = int((time.time() - json.load(f)["when"]) / 86400)
    except (OSError, ValueError, KeyError, TypeError):
        days = None
    rows.append(row("Backup", days is not None and days <= 45, "Your files are only on this PC" if days is None else f"The last one was {days} days ago" if days else "Made today", "Back up your files"))
    memory = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30
    if memory < 5 or os.cpu_count() <= 2:  # only worth a line on slower PCs
        light = subprocess.run(["dsnakesos-light", "status"], capture_output=True, check=False).returncode == 0
        rows.append(row("Speed", light, "The lighter desktop is on" if light else "This PC gets faster with the lighter desktop", "Lighter desktop"))
    windows = shutil.which("wine") is not None
    rows.append(row("Windows apps", windows, "Ready: double-click an .exe or .msi" if windows else "Not installed yet", "Install a Windows program"))
    return rows


def fits():
    """Will this PC work well with DsnakesOS? Run from the USB stick, before
    anything is installed. Only looks."""
    def row(title, good, text, fix=""):
        return {"title": title, "good": good, "text": text, "fix": "" if good else fix}

    def driven(kinds):
        """[(name, has a driver)] of the built-in devices of these kinds."""
        found, ours = [], False
        for line in (output("lspci", "-k") or "").splitlines():
            if not line.startswith("\t"):
                kind, _, name = line.partition(" ")[2].partition(": ")
                ours = kind.startswith(kinds)
                if ours:
                    found.append([re.sub(r" \(rev .+\)$", "", name), False])
            elif ours and "Kernel driver in use" in line:
                found[-1][1] = True
        return found

    rows = []
    flags = set((re.search(r"^flags\s*:\s*(.+)", read("/proc/cpuinfo"), re.M) or ["", ""])[1].split())
    memory = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30
    fast = {"avx2", "bmi2", "fma"} <= flags
    rows.append(row("Processor", True, "Fast enough for the quickest version of DsnakesOS" if fast else "Works. It's an older one, so choose the lighter desktop later"))
    rows.append(row("Memory", memory > 3.5, f"{memory:.0f} GB" + ("" if memory > 7 else ". It works, but 8 GB is nicer" if memory > 3.5 else ". That is very little: 4 GB is the least, 8 GB is nicer")))
    listing = json.loads(output("lsblk", "--json", "--bytes", "--output", "PATH,TYPE,SIZE,RM,RO,TRAN,FSTYPE,MOUNTPOINTS") or '{"blockdevices": []}')["blockdevices"]
    disks = [d for d in listing if d.get("type") == "disk" and not d.get("rm") and not d.get("ro") and d.get("tran") != "usb" and not d["path"].startswith(("/dev/zram", "/dev/loop"))]
    big = max((int(d.get("size") or 0) for d in disks), default=0)
    rows.append(row("Disk", big >= 40 * 10**9, f"{big // 10**9} GB" + ("" if big >= 40 * 10**9 else ". DsnakesOS needs at least 40 GB") if disks else "No disk was found. In the BIOS, set the disk to AHCI instead of RAID or RST"))
    parts = [p for d in disks for p in d.get("children") or []]
    if any(p.get("fstype") in ("ntfs", "BitLocker") for p in parts):
        rows.append(row("Windows", False, "There is a Windows disk in this PC. Copy your files to another disk before you install; choosing that disk erases it"))
    wifi = [n for n in os.listdir("/sys/class/net") if os.path.isdir(f"/sys/class/net/{n}/wireless")]
    network = driven(("Network controller", "Ethernet controller"))
    missing = [name for name, good in network if not good]
    online = output("nmcli", "networking", "connectivity") == "full"
    if missing:
        rows.append(row("Network", False, "No driver for: " + ", ".join(missing) + (". You are online another way, so installing works" if online else ". Use a cable or a USB Wi-Fi stick")))
    else:
        rows.append(row("Network", online, ("Wi-Fi works" if wifi else "Works with a cable") + (", and you're online" if online else ". Connect first: installing needs the internet"), "Wi-Fi and internet"))
    cards = re.findall(r"^\s*\d+ \[", read("/proc/asound/cards"), re.M)
    rows.append(row("Sound", bool(cards), "Found. Play something to hear it" if cards else "No sound card was found"))
    graphics = driven(("VGA compatible controller", "3D controller", "Display controller"))
    bare = [name for name, good in graphics if not good]
    nvidia = any("NVIDIA" in name for name, _good in graphics)
    rows.append(row("Graphics", not bare, "No driver for: " + ", ".join(bare) if bare else "Works. The installer adds NVIDIA's own driver" if nvidia else "Works"))
    if os.path.isdir("/sys/class/bluetooth") and os.listdir("/sys/class/bluetooth"):
        rows.append(row("Bluetooth", True, "Works"))
    if glob.glob("/sys/class/power_supply/BAT*"):
        rows.append(row("Laptop", True, "Try the touchpad, the brightness keys and closing the lid. Plug in the charger before you install"))
    return rows


# Pages that a coming version of KDE calls differently
RENAMED = {"kcm_kwintabbox": "kcm_kwin_taskswitching"}


class Backend(QObject):
    switched = Signal(str, bool)
    message = Signal(str)
    checked = Signal("QVariant")
    installedChanged = Signal()
    greetChanged = Signal()
    wornChanged = Signal()

    def __init__(self, pages, apps=(), looks=None, packs=None):
        super().__init__()
        self._pages, self._apps, self._looks = pages, list(apps), looks or {}
        self._items = {i["title"]: i for p in pages for i in p["items"] if "title" in i}
        self._packs = packs or {"packs": [], "apps": []}
        self._offered = {a["name"]: a for g in [*self._apps, self._packs] for a in g["apps"]}
        self._installed = []
        self._about = about()
        self._worn = self._read_worn()
        self.news = []

    pages = Property("QVariant", lambda self: self._pages, constant=True)
    apps = Property("QVariant", lambda self: self._apps, constant=True)
    packs = Property("QVariant", lambda self: self._packs["packs"], constant=True)
    offered = Property("QVariant", lambda self: self._offered, constant=True)
    looks = Property("QVariant", lambda self: self._looks, constant=True)
    about = Property("QVariant", lambda self: self._about, constant=True)
    whatsNew = Property("QVariant", lambda self: self.news, constant=True)
    live = Property(bool, lambda self: LIVE, constant=True)
    installed = Property("QVariant", lambda self: self._installed, notify=installedChanged)

    # The file means "has been greeted": Hello then stays closed at sign-in
    def _greets(self):
        return not os.path.exists(GREETED)

    def _set_greets(self, on):
        if on and os.path.exists(GREETED):
            os.unlink(GREETED)
        elif not on:
            os.makedirs(os.path.dirname(GREETED), exist_ok=True)
            with open(GREETED, "w", encoding="utf-8"):
                pass
        self.greetChanged.emit()

    greets = Property(bool, _greets, _set_greets, notify=greetChanged)

    # What you look at now, as dsnakesos-look remembers it. Fresh PCs have no file yet
    WORN = {"theme": "dsnakes", "live": "off", "taskbar": "center", "size": "normal", "today": "on"}
    PICTURE = {"dsnakes": "DsnakesOS", "gaming": "DsnakesOS-Neon", "social": "DsnakesOS-Ocean", "network": "DsnakesOS-Diamond", "light": "DsnakesOS-Light"}

    def _read_worn(self):
        try:
            with open(os.path.join(os.path.dirname(GREETED), "look.json"), encoding="utf-8") as f:
                worn = {**self.WORN, **json.load(f)}
        except (OSError, ValueError, TypeError):
            worn = dict(self.WORN)
        if worn["live"] == "on":
            worn.pop("wallpaper", None)
        else:
            worn.setdefault("wallpaper", self.PICTURE.get(worn["theme"], ""))
        return worn

    worn = Property("QVariant", lambda self: self._worn, notify=wornChanged)

    def _start(self, command):
        if shutil.which(command[0]):
            subprocess.Popen(command, start_new_session=True)
        elif LIVE:
            self.message.emit("This works after DsnakesOS is installed on the PC.")
        else:  # the few tools that share their name with their package
            self._terminal(f"echo '{command[0]} is not installed yet.'; sudo pacman -S --needed {command[0]}")

    def _terminal(self, script):
        subprocess.Popen(["konsole", "-e", "bash", "-c", script + '; echo; read -rp "Press Enter to close this window."'],
                         start_new_session=True)

    @Slot(str)
    def run(self, title):
        # Looked up by title: the window can only start what is in the data files
        item = self._items[title]
        if "kcm" in item:
            # Only this page in its own window, not the whole settings app around it
            page = item["kcm"]
            if page in RENAMED and not glob.glob(f"/usr/lib/qt6/plugins/plasma/kcms/**/{page}.so", recursive=True):
                page = RENAMED[page]
            self._start(["kcmshell6" if shutil.which("kcmshell6") else "systemsettings", page])
        elif "terminal" in item:
            self._terminal(item["terminal"])
        elif "run" in item:
            self._start(item["run"])
        elif "check" in item:
            self._start(["dsnakesos-control", "--find", title])

    def _state(self, item):
        return subprocess.run(item["check"], capture_output=True, check=False).returncode == 0

    @Slot(str)
    def refresh(self, title):
        def work():
            try:
                self.switched.emit(title, self._state(self._items[title]))
            except OSError:
                self.switched.emit(title, False)
        threading.Thread(target=work, daemon=True).start()

    @Slot(str, bool)
    def switch(self, title, on):
        def work():
            item = self._items[title]
            try:
                done = subprocess.run(item["on" if on else "off"], capture_output=True, text=True, check=False)
                # 126: password window closed. That is a choice, not a problem.
                if done.returncode not in (0, 126):
                    last = (done.stderr.strip().splitlines() or ["unknown error"])[-1]
                    self.message.emit(f"{title} could not be changed: {last}")
                self.switched.emit(title, self._state(item))
            except OSError as e:
                self.message.emit(f"{title} is not available on this PC ({e.strerror}).")
                self.switched.emit(title, False)
        threading.Thread(target=work, daemon=True).start()

    @Slot()
    def checkup(self):
        threading.Thread(target=lambda: self.checked.emit(fits() if LIVE else checkup()), daemon=True).start()

    @Slot()
    def findInstalled(self):
        have = set((output("pacman", "-Qq") or "").split())
        have |= set((output("flatpak", "list", "--app", "--columns=application") or "").split())
        self._installed = [n for n, a in self._offered.items() if self._has(a, have)]
        self.installedChanged.emit()

    @staticmethod
    def _has(app, have):
        if "web" in app:  # it has an icon in Start
            return subprocess.run(["dsnakesos-webapps", "has", app["web"]], capture_output=True, check=False).returncode == 0
        return have.issuperset(app["packages"] + app.get("flatpaks", []))

    @Slot("QVariant")
    def install(self, names):
        names = names.toVariant() if hasattr(names, "toVariant") else names
        chosen = [self._offered[n] for n in names]
        packages = list(dict.fromkeys(p for a in chosen for p in a["packages"]))
        flatpaks = list(dict.fromkeys(p for a in chosen for p in a.get("flatpaks", [])))
        for app in chosen:
            if "web" in app:
                subprocess.run(["dsnakesos-webapps", "add", app["name"], app["web"]], capture_output=True, check=False)
        steps = []
        if packages or (flatpaks and not shutil.which("flatpak")):
            steps.append("sudo pacman -Syu --needed " + " ".join(packages + ["flatpak"] * bool(flatpaks)))
        if flatpaks:
            steps += ["flatpak remote-add --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo",
                      "flatpak install flathub " + " ".join(flatpaks)]
        steps += [a["setup"] for a in chosen if "setup" in a]
        if not steps:
            self.message.emit("Done. You find it in Start.")
            self.findInstalled()
        else:
            # A visible terminal: you see what gets installed and type your own password
            self._terminal(" && ".join(steps))

    @Slot()
    def secret(self):
        subprocess.Popen(["dsnakesos-snake"], start_new_session=True)

    @Slot(str, str)
    def look(self, kind, value):
        if value in [o["value"] for o in self._looks[kind]]:
            done = subprocess.run(["dsnakesos-look", kind, value], capture_output=True, text=True, check=False)
            if done.returncode:
                self.message.emit("That didn't work: " + (done.stderr.strip().splitlines() or ["unknown error"])[-1])
            self._worn = self._read_worn()
            self.wornChanged.emit()


def load(name):
    with open(os.path.join(HOME, name), encoding="utf-8") as f:
        return json.load(f)


def show(app_id, qml, icon, backend_of, **properties):
    os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "Basic")
    app = QGuiApplication(sys.argv[:1])
    app.setApplicationName(app_id)
    words = Words(parent=app)
    app.installTranslator(words)
    app.setDesktopFileName(app_id)
    app.setWindowIcon(QIcon.fromTheme(icon))
    backend = backend_of()
    engine = QQmlApplicationEngine()
    engine.addImageProvider("icon", Icons())
    names = Names()  # kept until the window closes
    engine.setNetworkAccessManagerFactory(names)
    engine.setInitialProperties({"backend": backend, **properties})
    engine.load(QUrl.fromLocalFile(os.path.join(HOME, qml)))
    return app.exec() if engine.rootObjects() else 1
