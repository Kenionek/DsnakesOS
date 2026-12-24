#!/usr/bin/env python3
"""DSnakes Timer with stand-ins for systemd and notifications."""
import importlib.machinery
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

tmp = Path(tempfile.mkdtemp())
for name in ("systemd-run", "systemctl", "busctl"):
    (tmp / name).write_text(f'#!/bin/sh\necho "{name} $*" >> {tmp}/log\n')
(tmp / "notify-send").write_text(f'#!/bin/sh\necho "notify $*" >> {tmp}/log\nif [ -f {tmp}/slow ]; then exec sleep 5; fi\ncat {tmp}/answer 2>/dev/null\n')
for f in tmp.iterdir():
    f.chmod(0o755)
os.environ.update(PATH=f"{tmp}:{os.environ['PATH']}", XDG_RUNTIME_DIR=str(tmp), LC_ALL="C.UTF-8")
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
print("timer OK")
