"""All games on this PC in one list: Steam, Heroic (Epic, GOG, Amazon), Lutris,
games from the App store, your own and those of DSnakes. Only reads."""
import configparser
import glob
import hashlib
import json
import os
import re
import sqlite3
import time

import dsnakes_account as account

HOME = os.path.expanduser("~")
FILE = os.path.join(account.CONFIG, "games.json")  # favourites, hidden ones, when you played, and what you added
CONTROL = os.environ.get("DSNAKESOS_CONTROL", "/usr/share/dsnakesos/control")
STEAM = (".local/share/Steam", ".steam/steam", ".var/app/com.valvesoftware.Steam/.local/share/Steam")
HEROIC = (".config/heroic", ".var/app/com.heroicgameslauncher.hgl/config/heroic")
LUTRIS = (".local/share/lutris", ".var/app/net.lutris.Lutris/data/lutris")
TOOLS = re.compile(r"^(Proton\b|Steam Linux Runtime|Steamworks Common|SteamVR$)")
LAUNCHERS = re.compile(r"^(steam|heroic|com\.heroicgameslauncher|net\.lutris|lutris|dsnakes-|dsnakesos-|com\.valvesoftware|com\.usebottles|protontricks|winetricks|net\.davidotek)", re.I)


def vdf(text):
    """Steam's own way of writing lists."""
    out = here = {}
    above, name = [], None
    for word, sign in re.findall(r'"((?:[^"\\]|\\.)*)"|([{}])', text):
        if sign == "{":
            above.append(here)
            here[name] = here = {}
            name = None
        elif sign == "}":
            if above:
                here = above.pop()
            name = None
        elif name is None:
            name = word.replace("\\\\", "\\").replace('\\"', '"')
        else:
            here[name], name = word.replace("\\\\", "\\").replace('\\"', '"'), None
    return out


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def lower(d):
    return {k.lower(): lower(v) if isinstance(v, dict) else v for k, v in d.items()}


def number(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def data(path, other):
    try:
        return json.loads(read(path) or "null") or other
    except ValueError:
        return other


def steam():
    out, been = [], set()
    for root in (os.path.join(HOME, r) for r in STEAM):
        if not os.path.isdir(root) or os.path.realpath(root) in been:
            continue
        been.add(os.path.realpath(root))
        played = {}
        for file in glob.glob(root + "/userdata/*/config/localconfig.vdf"):
            store = lower(vdf(read(file))).get("userlocalconfigstore", {})
            for app, about in store.get("software", {}).get("valve", {}).get("steam", {}).get("apps", {}).items():
                if isinstance(about, dict):
                    before = played.get(app, (0, 0))
                    played[app] = (max(before[0], number(about.get("lastplayed"))), max(before[1], number(about.get("playtime"))))
        places = [root] + [f["path"] for f in lower(vdf(read(root + "/steamapps/libraryfolders.vdf"))).get("libraryfolders", {}).values() if isinstance(f, dict) and f.get("path")]
        seen = set()
        for file in (f for p in dict.fromkeys(map(os.path.realpath, places)) for f in glob.glob(glob.escape(p) + "/steamapps/appmanifest_*.acf")):
            about = lower(vdf(read(file))).get("appstate", {})
            app, name = str(about.get("appid", "")), str(about.get("name", ""))
            if not app.isdigit() or app in seen or not name or TOOLS.match(name) or not number(about.get("stateflags", 4)) & 4:  # 4: all of it is here
                continue
            seen.add(app)
            art = root + "/appcache/librarycache/"
            cover = next((f for how in (f"{app}/library_600x900.jpg", f"{app}/*/library_600x900.jpg", f"{app}_library_600x900.jpg", f"{app}/library_capsule.jpg", f"{app}/*/library_capsule.jpg") for f in glob.glob(glob.escape(art) + how)), "")
            flat = "/.var/app/" in root
            out.append({"id": "steam:" + app, "name": name, "from": "Steam", "picture": cover, "last": played.get(app, (0, 0))[0], "minutes": played.get(app, (0, 0))[1],
                        "run": [*(["flatpak", "run", "com.valvesoftware.Steam"] if flat else ["steam"]), f"steam://rungameid/{app}"]})
    return out


def heroic():
    out = []
    for root in (os.path.join(HOME, r) for r in HEROIC):
        if not os.path.isdir(root):
            continue
        titles = {}
        for file, key in (("legendary_library.json", "library"), ("gog_library.json", "games"), ("nile_library.json", "library")):
            for g in data(f"{root}/store_cache/{file}", {}).get(key) or []:
                if isinstance(g, dict):
                    titles[str(g.get("app_name"))] = g
        found = []
        for app, g in data(root + "/legendaryConfig/legendary/installed.json", {}).items():
            if not g.get("is_dlc"):
                found.append(("legendary", app, g.get("title"), "Epic"))
        for g in data(root + "/gog_store/installed.json", {}).get("installed") or []:
            if not g.get("is_dlc"):
                found.append(("gog", str(g.get("appName")), None, "GOG"))
        nile = data(root + "/nile_config/nile/installed.json", [])
        found += [("nile", str(g.get("id")), None, "Amazon") for g in nile if isinstance(g, dict)]
        for g in data(root + "/sideload_apps/library.json", {}).get("games") or []:
            if g.get("is_installed", True):
                titles[str(g.get("app_name"))] = g
                found.append(("sideload", str(g.get("app_name")), g.get("title"), "Heroic"))
        times = data(root + "/store/timestamp.json", {})
        for runner, app, name, shop in found:
            about = titles.get(app, {})
            name = name or about.get("title")
            if not name or not re.fullmatch(r"[\w.-]+", app):
                continue
            art = str(about.get("art_square") or "")
            kept = os.path.join(root, "images-cache", hashlib.sha256(art.encode()).hexdigest()) if art.startswith("http") else art.removeprefix("file://")
            when = times.get(app) if isinstance(times.get(app), dict) else {}
            out.append({"id": f"{runner}:{app}", "name": str(name), "from": shop, "picture": kept if kept and os.path.isfile(kept) else "", "last": moment(when.get("lastPlayed")), "minutes": number(when.get("totalPlayed")),
                        "run": ["xdg-open", f"heroic://launch?appName={app}&runner={runner}"]})
    return out


def moment(text):
    from datetime import datetime
    try:
        return int(datetime.fromisoformat(str(text).replace("Z", "+00:00")).timestamp())
    except ValueError:
        return 0


def lutris():
    out = []
    for root in (os.path.join(HOME, r) for r in LUTRIS):
        file = root + "/pga.db"
        if not os.path.exists(file):
            continue
        try:
            base = sqlite3.connect("file:" + file.replace("%", "%25").replace("?", "%3f").replace("#", "%23") + "?mode=ro", uri=True, timeout=2)
            rows = base.execute("SELECT id, name, slug, lastplayed, playtime, runner FROM games WHERE installed = 1").fetchall()
            base.close()
        except sqlite3.Error:
            continue
        for key, name, slug, last, hours, runner in rows:
            if not name or runner == "steam":  # those are in the list already
                continue
            cover = next((f for d in (root, os.path.join(HOME, ".cache/lutris")) for f in (f"{d}/coverart/{slug}.jpg", f"{d}/coverart/{slug}.png") if os.path.exists(f)), "")
            out.append({"id": f"lutris:{key}", "name": name, "from": "Lutris", "picture": cover, "last": number(last), "minutes": int(float(hours or 0) * 60), "run": ["xdg-open", f"lutris:rungameid/{key}"]})
    return out


def installed():
    out, seen = [], set()
    folders = [os.path.join(HOME, ".local/share"), *(os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":"), os.path.join(HOME, ".local/share/flatpak/exports/share"), "/var/lib/flatpak/exports/share"]
    for file in (f for d in dict.fromkeys(folders) for f in sorted(glob.glob(glob.escape(os.path.join(d, "applications")) + "/*.desktop"))):
        name = os.path.basename(file)
        if name in seen or LAUNCHERS.match(name):
            continue
        seen.add(name)
        entry = configparser.RawConfigParser(strict=False, interpolation=None, delimiters=("=",), comment_prefixes=("#",))
        entry.optionxform = str
        try:
            entry.read_string(read(file))
            e = entry["Desktop Entry"]
        except (configparser.Error, KeyError):
            continue
        start = e.get("Exec", "")
        if "Game" not in e.get("Categories", "").split(";") or "true" in (e.get("NoDisplay"), e.get("Hidden")) or "steam://" in start or "heroic://" in start or "lutris:" in start or not start:
            continue
        out.append({"id": "app:" + name, "name": e.get("Name", name), "from": "This PC", "picture": "", "icon": e.get("Icon", ""), "last": 0, "minutes": 0, "run": ["kioclient", "exec", file]})
    return out


def ours():
    return [{"id": "dsnakes:" + page, "name": name, "from": "DSnakes", "picture": "", "icon": f"dsnakes-game-{page}", "last": 0, "minutes": 0, "run": ["xdg-open", f"https://games.dsnakes.com/{page}.html"]}
            for page, name in data(os.path.join(CONTROL, "games.json"), {}).items()]


def yours(kept):
    return [{"id": "own:" + p, "name": os.path.splitext(os.path.basename(p))[0], "from": "Windows", "picture": "", "icon": "dsnakes-windows", "last": 0, "minutes": 0, "run": ["dsnakesos-wine-launch", p]} for p in kept["own"] if os.path.exists(p)]


def memory():
    old = data(FILE, {})
    old = old if isinstance(old, dict) else {}
    return {**{k: [str(x) for x in old.get(k) or [] if isinstance(x, str)][:500] for k in ("favourites", "hidden", "own")}, "played": {str(k): number(v) for k, v in (old.get("played") or {}).items()} if isinstance(old.get("played"), dict) else {}}


def remember(kept):
    account._write_private(FILE, json.dumps(kept))


def everything(kept):
    out = []
    for source in (steam, heroic, lutris, installed, lambda: yours(kept), ours):
        try:
            out += source()
        except (OSError, ValueError, AttributeError, TypeError, KeyError) as e:  # one broken file must not hide the rest
            print(f"skipped a source of games: {type(e).__name__}", flush=True)
    for g in out:
        g["last"] = max(g["last"], kept["played"].get(g["id"], 0))
        g.setdefault("icon", "")
    return sorted(out, key=lambda g: g["name"].casefold())


def ago(when):
    """Whole days since then, or -1."""
    return -1 if not when else max(0, (time.localtime().tm_yday - time.localtime(when).tm_yday) if time.localtime().tm_year == time.localtime(when).tm_year else int((time.time() - when) // 86400))
