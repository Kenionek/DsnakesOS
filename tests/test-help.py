#!/usr/bin/env python3
"""The guides in every language: nothing left out, no command or key changed,
and the right one opens."""
import importlib.machinery
import importlib.util
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
USR = ROOT / "settings/rootfs/usr"
sys.dont_write_bytecode = True
sys.path.insert(0, str(USR / "lib/dsnakesos"))
os.environ["DSNAKESOS_HELP"] = str(USR / "share/dsnakesos/help")
loader = importlib.machinery.SourceFileLoader("opener", str(USR / "bin/dsnakesos-help"))
opener = importlib.util.module_from_spec(importlib.util.spec_from_loader("opener", loader))
loader.exec_module(opener)

SHORTER = {"dsnakes"}  # leaves out some of the details
OTHER_WORDS = {"Photo.jpg", "photo.jpg", "Foto.jpg", "foto.jpg", "paru", "wine"}
for language in ("nl", "pl"):
    guides = sorted((ROOT / "docs/guide" / language).glob("*.md"))
    assert len(guides) == 11, guides
    for guide in guides:
        theirs, ours = guide.read_text(), (ROOT / "docs/guide" / guide.name).read_text()
        where = f"{language}/{guide.name}"
        if guide.stem not in SHORTER:
            for what in (r"^## ", r"^\|", r"^- ", r"^> "):
                assert len(re.findall(what, theirs, re.M)) == len(re.findall(what, ours, re.M)), (where, what)
            code = [{c.split(" ")[0] if c.startswith(("paru ", "wine ")) else c for c in re.findall(r"`([^`]+)`", t)} - OTHER_WORDS for t in (theirs, ours)]
            assert code[0] == code[1], (where, code[0] ^ code[1])
        else:
            assert set(re.findall(r"`([^`]+)`", theirs)) <= set(re.findall(r"`([^`]+)`", ours)), where

HELP = os.environ["DSNAKESOS_HELP"]
for lang, page, want in (("nl_NL.UTF-8", "fix", "nl/fix"), ("pl_PL.UTF-8", "index", "pl/index"), ("nl_BE", "commands", "nl/commands"), ("fr_FR", "fix", "fix"), ("en_GB", "fix", "fix"),
                         ("C.UTF-8", "fix", "fix"), ("nl_NL", "../../etc/x", "nl/index")):
    os.environ.update(LC_ALL="", LC_MESSAGES="", LANGUAGE="", LANG=lang)
    assert opener.find(page) == f"{HELP}/{want}.html", (lang, page, opener.find(page))
    assert Path(opener.find(page)).exists()
print("guides OK")
