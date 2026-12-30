#!/usr/bin/env python3
"""Starts each of our programs the way a person does, as a program of its own.
Other tests load only the windows, which once hid one that never opened."""
import importlib.util
import os
import signal
import site
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOTFS = Path(__file__).resolve().parent.parent / "settings/rootfs"
tmp = Path(tempfile.mkdtemp())
(tmp / "bin").mkdir()
for name, code in {"secret-tool": 1, "xdg-open": 0, "notify-send": 0, "systemctl": 3, "busctl": 1, "kdialog": 0, "pw-dump": 1, "flatpak": 1}.items():
    (tmp / "bin" / name).write_text(f"#!/bin/sh\nexit {code}\n")
    (tmp / "bin" / name).chmod(0o755)
engine = tmp / "bin/engine"
engine.write_text("#!/bin/sh\nexec sleep 20\n")
engine.chmod(0o755)
subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=320x180:d=2", "-pix_fmt", "yuv420p", str(tmp / "film.mp4")], check=True)
picture = ROOTFS / "usr/share/dsnakesos/control/diamond.png"
WINDOWS = {"stream": [""], "watch": ["", "tutorials"], "games": [""], "share": [str(picture), str(tmp / "film.mp4")], "convert": [str(picture)], "friends": [""], "music": [""], "hello": ["", "new"], "control": ["", "gaming"],
           "family": [""], "backup": [""], "phone": [""], "update": [""], "timer": [""], "storage": [""], "notes": ["", "new"], "fix": ["", "sound"], "recorder": [""], "tasks": [""], "report": [""], "instead": [""], "webapps": [""]}

if importlib.util.find_spec("PySide6.QtMultimedia") is None:
    print("skipped: DSnakes Music, there is no sound part here (the image test opens it)")
    del WINDOWS["music"]


def surroundings(name):
    home = tmp / name
    (home / "run").mkdir(parents=True, exist_ok=True)
    return {**os.environ, "HOME": str(home), "XDG_CONFIG_HOME": f"{home}/config", "XDG_CACHE_HOME": f"{home}/cache", "XDG_RUNTIME_DIR": f"{home}/run", "PATH": f"{tmp}/bin:{os.environ['PATH']}",
            "PYTHONPATH": f"{ROOTFS}/usr/lib/dsnakesos:{site.getusersitepackages()}", "PYTHONDONTWRITEBYTECODE": "1", "DSNAKESOS_CONTROL": str(ROOTFS / "usr/share/dsnakesos/control"), "DSNAKES_STREAM_ENGINE": str(engine),
            "DSNAKES_API": "http://127.0.0.1:9/api/v1", "DSNAKES_SOCIAL_API": "http://127.0.0.1:9/api/v1", "QT_QPA_PLATFORM": "offscreen", "QT_QUICK_BACKEND": "software", "LC_ALL": "C.UTF-8"}


def start(job):
    n, name, word = job
    done = subprocess.run([sys.executable, str(ROOTFS / f"usr/bin/dsnakesos-{name}"), *filter(None, [word])], env={**surroundings(f"{name}{n}"), "DSNAKESOS_OPEN_ONLY": "1"}, capture_output=True, text=True, timeout=40, check=False)
    fine = done.returncode == 0 and "Traceback" not in done.stderr
    return "" if fine else f"{name} {word}: ended with {done.returncode}\n{done.stderr[-1200:]}"


with ThreadPoolExecutor(4) as pool:
    problems = [p for p in pool.map(start, [(n, name, word) for name, words in WINDOWS.items() for n, word in enumerate(words)]) if p]
assert not problems, "\n".join(problems)

# DSnakes Live stays one window: a second start and the shortcuts reach the first
around = surroundings("one")
stream = [sys.executable, str(ROOTFS / "usr/bin/dsnakesos-stream")]
assert subprocess.run([*stream, "mute"], env=around, timeout=30, check=False).returncode == 1, "nothing is open yet"
first = subprocess.Popen(stream, env=around, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
try:
    for _ in range(100):
        assert first.poll() is None, first.stderr.read()
        if subprocess.run([*stream, "mute"], env=around, timeout=30, check=False).returncode == 0:
            break
        time.sleep(0.2)
    else:
        raise AssertionError("the open window never answered")
    began = time.monotonic()
    assert subprocess.run(stream, env=around, timeout=30, check=False).returncode == 0 and time.monotonic() - began < 15, "a second window"
    assert first.poll() is None
finally:
    first.send_signal(signal.SIGKILL)
print("every program opens OK")
