#!/usr/bin/env python3
"""Copies from a made-up Windows disk and checks that nothing is lost,
overwritten or changed. Needs rsync."""
import importlib.machinery
import importlib.util
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent.parent / "settings/rootfs/usr/lib/dsnakesos"))
path = str(Path(__file__).parent.parent / "settings/rootfs/usr/bin/dsnakesos-move-in")
loader = importlib.machinery.SourceFileLoader("move_in", path)
move = importlib.util.module_from_spec(importlib.util.spec_from_loader("move_in", loader))
loader.exec_module(move)

tree = [{"path": "/dev/sda", "fstype": None, "children": [{"path": "/dev/sda1", "fstype": "vfat"}, {"path": "/dev/sda3", "fstype": "ntfs"}, {"path": "/dev/sda4", "fstype": "BitLocker"}]},
        {"path": "/dev/sdb1", "fstype": "BitLocker", "children": [{"path": "/dev/mapper/x", "fstype": "ntfs"}]}]
ntfs, locked = move.disks(tree)
assert [d["path"] for d in ntfs] == ["/dev/sda3", "/dev/mapper/x"] and [d["path"] for d in locked] == ["/dev/sda4"]

with tempfile.TemporaryDirectory() as tmp:
    win, home = Path(tmp, "win"), Path(tmp, "home")
    for f, text in {"Users/Anna/Documents/letter & more.docx": "windows", "Users/Anna/Documents/sub/ünï.txt": "x", "Users/Anna/Documents/desktop.ini": "x",
                    "Users/Anna/OneDrive/Pictures/cat.jpg": "cat", "Users/Public/Documents/x.txt": "x", "Users/Default/Documents/x.txt": "x"}.items():
        (win / f).parent.mkdir(parents=True, exist_ok=True)
        (win / f).write_text(text)
    (win / "Users/Anna/Music").mkdir()
    (win / "Users/Anna/Documents/My Music").symlink_to("/etc")  # Windows has links like this
    before = sorted((str(p), p.lstat().st_mtime_ns) for p in win.rglob("*"))
    people = move.people(win)
    assert [p.name for p in people] == ["Anna"]
    found = move.folders(people[0])
    assert [label for _n, label, _s in found] == ["Documents", "Pictures (OneDrive)"]
    assert move.size(found[0][2]) == len("windows") + 2
    target = home / "Documents/From Windows"
    target.mkdir(parents=True)
    (target / "letter & more.docx").write_text("mine")  # already here: must stay
    assert move.copy([(str(found[0][2]), str(target))]) == 0
    assert (target / "letter & more.docx").read_text() == "mine"
    assert sorted(p.name for p in target.rglob("*")) == ["letter & more.docx", "sub", "ünï.txt"]
    assert move.copy([(str(win / "missing"), str(target))]) == 1
    assert before == sorted((str(p), p.lstat().st_mtime_ns) for p in win.rglob("*"))
print("move in OK")
