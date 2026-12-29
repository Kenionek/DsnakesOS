#!/usr/bin/env bash
# dsnakesos-look remembers what you chose, the way Hello and the look sync read it.
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
for tool in busctl kwriteconfig6 kreadconfig6 plasma-apply-lookandfeel plasma-apply-wallpaperimage plasma-apply-colorscheme; do
    printf '#!/bin/sh\nexit 0\n' > "$tmp/$tool"; chmod +x "$tmp/$tool"
done
export PATH="$tmp:$PATH" XDG_CONFIG_HOME="$tmp/config"
look() { settings/rootfs/usr/bin/dsnakesos-look "$@"; }
is() { python3 -c 'import json,sys; have=json.load(open(sys.argv[1])); want=json.loads(sys.argv[2]); assert have==want, have' "$XDG_CONFIG_HOME/dsnakesos/look.json" "$1"; }
look accent '#3b82f6'; look theme gaming; is '{"theme":"gaming"}'  # a theme brings its own accent
look accent '#ec4899'; look live on;      is '{"theme":"gaming","accent":"#ec4899","live":"on"}'
look live off; look taskbar left;         is '{"theme":"gaming","accent":"#ec4899","live":"off","taskbar":"left"}'
if look theme nonsense 2>/dev/null; then echo "took a theme that does not exist"; exit 1; fi
is '{"theme":"gaming","accent":"#ec4899","live":"off","taskbar":"left"}'
printf '#!/bin/sh\necho "$*" >> %s/log\n' "$tmp" > "$tmp/kwriteconfig6"
look lock moving; grep -q -- '--key WallpaperPlugin com.dsnakes.live' "$tmp/log"
: > "$tmp/log"; look theme gaming; grep -q -- '--key Colours neon' "$tmp/log"; grep -q -- '--key WallpaperPlugin com.dsnakes.live' "$tmp/log"; grep -q 'wallpapers/DsnakesOS-Neon' "$tmp/log"
: > "$tmp/log"; look lock still; grep -q -- '--key WallpaperPlugin org.kde.image' "$tmp/log"
cp settings/rootfs/usr/bin/dsnakesos-saver "$tmp/"; sed -i '1s|.*|#!/usr/bin/env python3|' "$tmp/dsnakesos-saver"
: > "$tmp/log"; look saver on; [ "$(grep -c -- 'powerdevilrc .*--key IdleTimeoutCommand dsnakesos-saver' "$tmp/log")" = 2 ]
: > "$tmp/log"; look saver off; [ "$(grep -c -- '--key IdleTimeoutCommand --delete' "$tmp/log")" = 2 ]
echo "look OK"
