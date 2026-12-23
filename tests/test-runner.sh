#!/usr/bin/env bash
# Talks to the Start menu search plugin over a private D-Bus, like KRunner does.
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
# shellcheck disable=SC2016
printf '#!/bin/sh\necho "$1" > %s/opened\n' "$tmp" > "$tmp/xdg-open"; chmod +x "$tmp/xdg-open"
printf '#!/bin/sh\necho kate > %s/opened\n' "$tmp" > "$tmp/kate"; chmod +x "$tmp/kate"
export PATH="$tmp:$PATH" RUNNER_PYTHON="${RUNNER_PYTHON:-python3}" OPENED="$tmp/opened" XDG_CACHE_HOME="$tmp/cache" DSNAKESOS_GAMES=settings/rootfs/usr/share/dsnakesos/control/games.json
# shellcheck disable=SC2016
dbus-run-session -- bash -c '
set -euo pipefail
"$RUNNER_PYTHON" settings/rootfs/usr/bin/dsnakesos-search-runner & pid=$!
trap "kill $pid" EXIT
call() { dbus-send --session --print-reply --dest=com.dsnakes.os.Search /runner org.kde.krunner1."$@"; }
for _ in $(seq 50); do call Teardown >/dev/null 2>&1 && break; sleep 0.1; done
out="$(call Match string:"snakes & ladders")"
grep -q "Search DSnakes for “snakes & ladders”" <<<"$out"
grep -q "int32 0" <<<"$out"
! call Match string:"s" | grep -q "Search DSnakes"
[ ! -e "$OPENED" ]  # typing alone never opens or sends anything
call Run string:"snakes & ladders" string:"" >/dev/null
for _ in $(seq 50); do [ -s "$OPENED" ] && break; sleep 0.1; done
[ "$(cat "$OPENED")" = "https://search.dsnakes.com/?q=snakes+%26+ladders" ]
out="$(call Match string:"tetr")"
grep -q "Play DSnakes Tetris" <<<"$out"; grep -q "Search DSnakes for" <<<"$out"
! call Match string:"spreadsheet" | grep -q "Play "
grep -q "Kate (like Notepad)" < <(call Match string:"notep")
if call Match string:"mspaint" | grep -q "like Paint"; then echo "offers a program that is not there"; exit 1; fi
rm "$OPENED"; call Run string:"open:Notepad" string:"" >/dev/null
for _ in $(seq 50); do [ -s "$OPENED" ] && break; sleep 0.1; done
[ "$(cat "$OPENED")" = kate ]
call Match string:"snake" | grep -q "Play the hidden Snake" || { echo "no hidden Snake"; exit 1; }
profile() { dbus-send --session --print-reply=literal --dest=com.dsnakes.os.Search /profile com.dsnakes.os.Profile.Get; }
grep -q "{}" < <(profile)
mkdir -p "$XDG_CACHE_HOME/dsnakesos"; echo "{\"level\": 7}" > "$XDG_CACHE_HOME/dsnakesos/profile.json"; grep -q "\"level\": 7" < <(profile)
rm "$OPENED"; call Run string:"play:tetris" string:"" >/dev/null
for _ in $(seq 50); do [ -s "$OPENED" ] && break; sleep 0.1; done
[ "$(cat "$OPENED")" = "https://games.dsnakes.com/tetris.html" ]
'
echo "search plugin OK"
