#!/usr/bin/env bash
# Checks the files we ship. Fast, no downloads.
set -euo pipefail
cd "$(dirname "$0")/.."
r=settings/rootfs/usr/share
fail() { echo "FAIL: $*" >&2; exit 1; }
mapfile -t shell < <(grep -rlE '^#!/(usr/bin/env bash|bin/sh)' settings packaging tests)
shellcheck "${shell[@]}" settings/rootfs/etc/xdg/plasma-workspace/env/05-dsnakesos.sh --exclude=SC2148
desktop-file-validate settings/rootfs/usr/share/applications/*.desktop settings/live-rootfs/usr/share/applications/*.desktop
python3 - <<'PY'
import json, pathlib, ast
for p in pathlib.Path("settings").rglob("*.json"): json.loads(p.read_text())
for p in pathlib.Path("settings").rglob("*"):
    if p.is_file() and not p.suffix in (".png", ".jpg") and p.read_bytes().startswith(b"#!/usr/bin/python3"): ast.parse(p.read_text())
PY
for f in settings/*/usr/bin/*; do [ -x "$f" ] || fail "$f is not executable"; done
# Every app pinned to the taskbar or Start menu, and every icon, must exist
grep -rhoE 'dsnakes[a-z-]*\.desktop' $r/plasma $r/dsnakesos/xdg/kicker-extra-favoritesrc | sort -u | while read -r app; do
    # DSnakes Browse is a package of its own (packaging/dsnakes-browse)
    [ "$app" = dsnakes-browse.desktop ] || [ -f "$r/applications/$app" ] || fail "pinned app $app does not exist"; done
grep -rhE '^Icon=dsnakes' settings | sort -u | cut -d= -f2 | while read -r icon; do
    [ -f "$r/icons/hicolor/48x48/apps/$icon.png" ] || fail "icon $icon does not exist"; done
# System name: applied, and safe to apply again
t="$(mktemp -d)"; trap 'rm -rf "$t"' EXIT; mkdir -p "$t/etc/skel/.config/autostart"; : > "$t/etc/skel/.config/autostart/cachyos-hello.desktop"
printf 'NAME="CachyOS Linux"\nPRETTY_NAME="CachyOS"\nID=cachyos\nID_LIKE=arch\nLOGO=cachyos\n' > "$t/etc/os-release"; printf '%s\n' 'CachyOS Linux \r (\l)' > "$t/etc/issue"
mkdir -p "$t/usr/share/applications"; printf '[Desktop Entry]\nName=CachyOS Hello\n[Desktop Action x]\nName=x\n' > "$t/usr/share/applications/cachyos-hello.desktop"
for _ in 1 2; do DSNAKESOS_ROOT="$t" $r/libalpm/scripts/dsnakesos-branding; done
# shellcheck disable=SC1091
( . "$t/etc/os-release"; [ "$PRETTY_NAME/$ID/$LOGO" = "DsnakesOS/cachyos/dsnakes" ] ) || fail "os-release"
grep -qF 'DsnakesOS \r' "$t/etc/issue" || fail "issue"
[ "$(sed -n 2p "$t/usr/share/applications/cachyos-hello.desktop")/$(grep -c NoDisplay "$t/usr/share/applications/cachyos-hello.desktop")" = NoDisplay=true/1 ] || fail "CachyOS Hello in Start"
[ ! -e "$t/etc/skel/.config/autostart/cachyos-hello.desktop" ] || fail "two welcome windows"
settings/make-help.py --check
# Settings: every item complete, titles that differ do different things
python3 - <<'PY'
import json, re
pages = json.load(open("settings/rootfs/usr/share/dsnakesos/control/pages.json"))
admin = open("settings/rootfs/usr/lib/dsnakesos/admin").read()
seen = {}
for page in pages:
    for i in page["items"]:
        if "head" in i: continue
        assert i["title"] and i["text"] and i["icon"], i
        does = [i.get(k) for k in ("kcm", "run", "terminal", "on")]
        assert does.count(None) == 3, i
        what = json.dumps(does)
        assert seen.setdefault(i["title"], what) == what, f"two different items called {i['title']}"
        for verb in re.findall(r"dsnakesos/admin[\"', ]+([a-z-]+)", json.dumps(i).replace('\\"', '"')):
            assert re.search(rf"^    {verb}\)", admin, re.M), verb
PY
# KDE forgets messages from an app that doesn't say who it is. Game Mode, copied text and
# "preparing Windows support" are only for that moment
while read -r f; do
    case $f in *-gamemode|*-text|*-wine-launch) continue;; esac
    [ "$(grep -c '"notify-send"' "$f")" = "$(grep -c 'desktop-entry:' "$f")" ] || { echo "$f sends a message without its name"; exit 1; }
    while read -r entry; do [ -f "settings/rootfs/usr/share/applications/$entry.desktop" ] || { echo "$f: no $entry"; exit 1; }; done < <(grep -oP 'desktop-entry:\K[a-z-]+(?=")' "$f")
done < <(grep -rl 'notify-send' settings/rootfs/usr/bin settings/rootfs/usr/lib/dsnakesos --exclude-dir=__pycache__)
echo "files OK"
