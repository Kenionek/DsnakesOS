"""Your phone, through KDE Connect. Shared by DSnakes Phone and everything that rings."""
import os
import re
import subprocess
import threading

ENGLISH = {**os.environ, "LC_ALL": "C.UTF-8", "LANGUAGE": "en"}
ID = re.compile(r"[A-Za-z0-9_-]{8,64}")
# There when alarms and reminders go to the phone too. Off until you turn it on
WANTED = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "dsnakesos/phone-reminders")


def cli(*args, timeout=15):
    try:
        done = subprocess.run(["kdeconnect-cli", *args], capture_output=True, text=True, check=False, env=ENGLISH, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout if done.returncode == 0 else None


def devices(text):
    """- Pixel 9: 0123abcd (paired and reachable)"""
    found = []
    for name, ident, state in re.findall(r"^- (.+): (\S+)(?: \((.+)\))?$", text or "", re.M):
        if ID.fullmatch(ident):
            found.append({"id": ident, "name": name, "paired": "paired" in state and "unpaired" not in state, "near": "reachable" in state})
    return sorted(found, key=lambda d: (not d["paired"], not d["near"], d["name"].lower()))


def wanted():
    return os.path.exists(WANTED)


def want(on):
    if on:
        os.makedirs(os.path.dirname(WANTED), exist_ok=True)
        with open(WANTED, "w", encoding="utf-8"):
            pass
    elif wanted():
        os.remove(WANTED)


def send(text):
    """Shows a message on every connected phone nearby. Says how many got it."""
    near = [d["id"] for d in devices(cli("--list-devices")) if d["paired"] and d["near"]]
    return sum(cli("--device", ident, f"--ping-msg={text[:200]}") is not None for ident in near)


def also(text):
    """The same, if you want that, without holding up what rings here."""
    if wanted():
        threading.Thread(target=send, args=(text,)).start()
