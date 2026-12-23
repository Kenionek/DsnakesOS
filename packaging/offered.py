"""Prints every package Hello and Settings offer, so the build can check they exist."""
import json
import re
from pathlib import Path

data = Path(__file__).parent.parent / "settings/rootfs/usr/share/dsnakesos/control"
names = {p for group in [*json.loads((data / "apps.json").read_text()), json.loads((data / "packs.json").read_text())] for app in group["apps"] for p in app["packages"]}
names |= {"rclone", "fuse3"}  # dsnakesos-cloud
for page in json.loads((data / "pages.json").read_text()):
    for item in page["items"]:
        for found in re.findall(r"pacman -S(?:yu)? --needed ([a-z0-9 .+-]+)", item.get("terminal", "")):
            names |= set(found.split())
print(*sorted(names))
