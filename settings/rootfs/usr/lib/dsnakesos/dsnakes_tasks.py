"""What runs on this PC, read straight from the kernel: no service, no extra
package. Used by dsnakesos-tasks."""
import configparser
import glob
import os
import re
import signal

PROC = os.environ.get("DSNAKESOS_PROC", "/proc")
SYS = os.environ.get("DSNAKESOS_SYS", "/sys")
TICKS, PAGE = os.sysconf("SC_CLK_TCK"), os.sysconf("SC_PAGE_SIZE")
SCOPE = re.compile(r"/app-([^/]+)\.(?:scope|service)(?:/|$)")
# Without these there is no desktop: ending one closes everything, or worse
VITAL = {"systemd", "kwin_wayland", "kwin_wayland_wr", "plasmashell", "dbus-daemon", "dbus-broker", "dbus-broker-lau", "startplasma-way",
         "ksmserver", "kded6", "pipewire", "wireplumber", "Xwayland", "(sd-pam)"}


def text(*path):
    try:
        with open(os.path.join(*path), encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def data_dirs():
    home = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    rest = (os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":")
    return list(dict.fromkeys([home, os.path.join(home, "flatpak/exports/share"), "/var/lib/flatpak/exports/share", *rest]))


def entry(path):
    """The [Desktop Entry] of a .desktop file, with the name in your language."""
    parser = configparser.RawConfigParser(strict=False, delimiters=("=",), comment_prefixes=("#",))
    parser.optionxform = str
    try:
        parser.read_string(text(path))
        found = dict(parser["Desktop Entry"])
    except (configparser.Error, KeyError):
        return {}
    language = (os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES") or os.environ.get("LANG") or "")[:2]
    found["Name"] = found.get(f"Name[{language}]") or found.get("Name", "")
    return found


class Apps:
    """Finds the app a group of programs belongs to, and remembers it."""

    def __init__(self):
        self._known = {}

    def find(self, ident):
        if ident not in self._known:
            self._known[ident] = next((e for d in data_dirs() if (e := entry(os.path.join(d, "applications", ident + ".desktop")))), None)
        return self._known[ident]


def app_of(cgroup):
    """(name of the .desktop file, starts with the PC) from the name of the group"""
    found = SCOPE.search(cgroup)
    if not found:
        return None, False
    name = re.sub(r"\\x([0-9a-f]{2})", lambda m: chr(int(m[1], 16)), re.sub(r"-(?:\d+|[0-9a-f]{32})$", "", found[1]))
    name, _, instance = name.partition("@")
    return re.sub(r"^(?:flatpak|gnome|KDE)-", "", name), instance == "autostart"


class Machine:
    """Call sample() now and then; what it gives covers the time in between."""

    def __init__(self):
        self.apps, self.cores = Apps(), os.cpu_count() or 1
        self._programs, self._cpu, self._disk, self._net, self._time = {}, None, None, None, None
        self._gpu = next(iter(sorted(glob.glob(f"{SYS}/class/drm/card*/device/gpu_busy_percent"))), None)
        self._heat = self._find_heat()
        self.name = next((line.split(":", 1)[1].strip() for line in text(PROC, "cpuinfo").splitlines() if line.startswith("model name")), "")

    @staticmethod
    def _find_heat():
        for chip in sorted(glob.glob(f"{SYS}/class/hwmon/hwmon*")):
            if text(chip, "name").strip() in ("k10temp", "coretemp", "zenpower", "cpu_thermal"):
                return os.path.join(chip, "temp1_input")
        return None

    def _programs_now(self):
        found = {}
        for pid in filter(str.isdigit, os.listdir(PROC)):
            stat = text(PROC, pid, "stat")
            head, _, rest = stat.rpartition(")")
            fields = rest.split()
            if len(fields) < 20 or pid == "2" or fields[1] == "2":  # 2 is the kernel itself
                continue
            memory = text(PROC, pid, "statm").split()
            try:
                uid = os.stat(os.path.join(PROC, pid)).st_uid
            except OSError:
                continue
            old = self._programs.get(int(pid))
            born = int(fields[19])
            if old and old["born"] == born:
                app, auto = old["app"], old["auto"]
            else:
                app, auto = app_of(text(PROC, pid, "cgroup"))
            found[int(pid)] = {"pid": int(pid), "name": head.partition("(")[2], "born": born, "uid": uid, "app": app, "auto": auto,
                               "used": int(fields[11]) + int(fields[12]), "memory": max(0, int(memory[1]) - int(memory[2])) * PAGE if len(memory) > 2 else 0}
        return found

    @staticmethod
    def _rate(now, before, seconds):
        return tuple(max(0, a - b) / seconds for a, b in zip(now, before)) if before and seconds > 0 else (0, 0)

    def sample(self, clock):
        seconds = clock - self._time if self._time is not None else 0
        ticks = [int(v) for v in (text(PROC, "stat").split("\n")[0].split()[1:9] or [0] * 8)]
        idle, total = ticks[3] + ticks[4], sum(ticks)
        cpu = 100 * (1 - (idle - self._cpu[0]) / (total - self._cpu[1])) if self._cpu and total > self._cpu[1] else 0
        # Only whole disks: partitions and what lies on top would count twice
        disks = [0, 0]
        for line in text(PROC, "diskstats").splitlines():
            f = line.split()
            if len(f) > 9 and re.fullmatch(r"(?:sd[a-z]+|vd[a-z]+|hd[a-z]+|nvme\d+n\d+|mmcblk\d+)", f[2]):
                disks = [disks[0] + int(f[5]) * 512, disks[1] + int(f[9]) * 512]
        net = [0, 0]
        for line in text(PROC, "net/dev").splitlines()[2:]:
            card, _, f = line.partition(":")
            if os.path.exists(f"{SYS}/class/net/{card.strip()}/device"):  # real ones, not a VPN on top of it
                f = f.split()
                net = [net[0] + int(f[0]), net[1] + int(f[8])]
        memory = {k: int(v.split()[0]) * 1024 for k, _, v in (line.partition(":") for line in text(PROC, "meminfo").splitlines()) if v.split()}
        programs = self._programs_now()
        for pid, p in programs.items():
            old = self._programs.get(pid)
            p["cpu"] = min(100, 100 * (p["used"] - old["used"]) / TICKS / seconds / self.cores) if old and old["born"] == p["born"] and seconds > 0 else 0
        out = {"cpu": max(0.0, min(100.0, cpu)), "memory": memory.get("MemTotal", 0) - memory.get("MemAvailable", 0), "memoryTotal": memory.get("MemTotal", 0),
               "swap": memory.get("SwapTotal", 0) - memory.get("SwapFree", 0), "disk": self._rate(disks, self._disk, seconds), "net": self._rate(net, self._net, seconds),
               "gpu": int(text(self._gpu) or 0) if self._gpu else -1, "heat": int(text(self._heat) or 0) / 1000 if self._heat else 0,
               "uptime": float((text(PROC, "uptime").split() or [0])[0]), "count": len(programs)}
        self._programs, self._cpu, self._disk, self._net, self._time = programs, (idle, total), disks, net, clock
        return out

    def groups(self):
        """Apps with all their programs together; the rest under its own name."""
        out = {}
        for p in self._programs.values():
            app = self.apps.find(p["app"]) if p["app"] else None
            is_app = bool(app) and not p["auto"] and app.get("NoDisplay", "").lower() != "true"
            key = f"app:{p['app']}" if is_app else f"program:{p['uid']}:{p['name']}"
            group = out.setdefault(key, {"key": key, "app": is_app, "name": app["Name"] if is_app else p["name"], "icon": (app or {}).get("Icon", "") if is_app else "",
                                         "mine": p["uid"] == os.getuid(), "vital": not is_app and p["name"] in VITAL, "cpu": 0, "memory": 0, "programs": []})
            group["cpu"] += p["cpu"]
            group["memory"] += p["memory"]
            group["programs"].append((p["pid"], p["born"]))
        return list(out.values())


def alive(programs):
    """Those still running. The time it was born keeps us from ending a newcomer with the same number."""
    out = []
    for pid, born in programs:
        fields = text(PROC, str(pid), "stat").rpartition(")")[2].split()
        if len(fields) > 19 and int(fields[19]) == born and fields[0] != "Z":
            out.append((pid, born))
    return out


def end(programs, force=False):
    """Asks them to close; force does it without asking. How many could not be asked?"""
    refused = 0
    for pid, _ in alive(programs):
        if pid <= 1 or pid == os.getpid():
            continue
        try:
            os.kill(pid, signal.SIGKILL if force else signal.SIGTERM)
        except ProcessLookupError:
            pass
        except PermissionError:
            refused += 1
    return refused


# --- Apps that start with the PC ---------------------------------------------
def startup_dirs():
    own = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "autostart")
    return own, [os.path.join(d, "autostart") for d in (os.environ.get("XDG_CONFIG_DIRS") or "/etc/xdg").split(":")]


def startup():
    own, system = startup_dirs()
    found = {}
    for folder in [*reversed(system), own]:
        for path in glob.glob(os.path.join(folder, "*.desktop")):
            name, e = os.path.basename(path), entry(path)
            if folder == own and name in found:
                found[name]["on"] = e.get("Hidden", "").lower() != "true"
            elif e:
                only, never = e.get("OnlyShowIn", ""), e.get("NotShowIn", "")
                # Parts of the desktop itself, and what the system switched off, are not a choice
                if "X-KDE-autostart-phase" in e or e.get("NoDisplay", "").lower() == "true" or (only and "KDE" not in only) or "KDE" in never \
                        or (folder != own and e.get("Hidden", "").lower() == "true"):
                    found.pop(name, None)
                    continue
                found[name] = {"id": name, "name": e["Name"], "text": e.get("Comment", ""), "icon": e.get("Icon", ""), "on": e.get("Hidden", "").lower() != "true"}
    return sorted(found.values(), key=lambda e: e["name"].lower())


def set_startup(name, on):
    if name not in [e["id"] for e in startup()]:
        raise ValueError(name)
    own, system = startup_dirs()
    path = os.path.join(own, name)
    source = path if os.path.exists(path) else next(p for d in system if os.path.exists(p := os.path.join(d, name)))
    lines = [line for line in text(source).splitlines() if not line.startswith("Hidden=")]
    if not on:
        lines.insert(lines.index("[Desktop Entry]") + 1, "Hidden=true")
    os.makedirs(own, exist_ok=True)
    with open(path + ".new", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    os.replace(path + ".new", path)
