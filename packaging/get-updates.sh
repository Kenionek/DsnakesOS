#!/usr/bin/env bash
# For PCs with a DsnakesOS from before our own updates existed. Once is enough:
#   sudo bash get-updates.sh
# Shows our keys, asks, checks that the update source is online and really
# signed with them, and only then adds it. Then it updates the whole PC.
set -euo pipefail
export PATH=/usr/bin LC_ALL=C
keys='@KEYS@'      # filled in by sign-repo.sh: the public keys
source_='@SOURCE@' # and the lines for pacman.conf
conf=/etc/pacman.conf
stop() { echo "$*" >&2; echo "Nothing was changed." >&2; exit 1; }
case "$keys" in @*) stop "This file comes ready to use from os.dsnakes.com." ;; esac
[ "$(id -u)" = 0 ] || stop "Start it with: sudo bash $0"
grep -qx 'NAME="DsnakesOS"' /etc/os-release || stop "This PC doesn't run DsnakesOS."
if grep -q '^\[dsnakesos\]' "$conf"; then echo "This PC gets DsnakesOS updates already. Nothing to do."; exit 0; fi

work="$(mktemp -d /var/tmp/get-updates.XXXXXX)"
trap 'GNUPGHOME="$work/gpg" gpgconf --kill all 2>/dev/null || true; rm -rf "$work"' EXIT
base64 -d <<< "$keys" > "$work/keys.gpg"; base64 -d <<< "$source_" > "$work/source.conf"
mkdir -m 700 "$work/gpg"
mapfile -t prints < <(gpg --homedir "$work/gpg" --batch --with-colons --show-keys "$work/keys.gpg" | awk -F: '$1 == "fpr" { print $10 }')
[ "${#prints[@]}" -gt 0 ] || stop "The keys in this file can't be read. Download it again."
echo "DsnakesOS updates are signed with these keys:"
for print in "${prints[@]}"; do sed 's/..../& /g; s/^/   /' <<< "$print"; done
echo "Compare them with the ones on https://github.com/Kenionek/DsnakesOS before you go on."
if [ "${1:-}" != --yes ]; then
    read -rp "Are they the same? Type yes: " answer < /dev/tty
    [ "$answer" = yes ] || stop "Stopped."
fi

# A source that doesn't work would block every update, so try it first
good=""
while read -r url; do
    url="${url//\$arch/x86_64}"
    if curl -fsSL -m 60 -o "$work/db" "$url/dsnakesos.db" && curl -fsSL -m 60 -o "$work/db.sig" "$url/dsnakesos.db.sig" &&
        gpgv --quiet --keyring "$work/keys.gpg" "$work/db.sig" "$work/db" 2>/dev/null; then good="$url"; break; fi
done < <(sed -n 's/^Server = //p' "$work/source.conf")
[ -n "$good" ] || stop "The update source isn't online, or isn't signed with these keys. Try again later."

pacman-key --add "$work/keys.gpg"
for print in "${prints[@]}"; do pacman-key --lsign-key "$print"; done
cat "$conf" "$work/source.conf" > "$work/new.conf"
mkdir -p "$work/db-try"; chmod 755 "$work" "$work/db-try"
pacman --config "$work/new.conf" --dbpath "$work/db-try" --logfile /dev/null -Sy > "$work/said" 2>&1 || { cat "$work/said"; stop "The package lists can't be read now. Try again later."; }
cp -p "$conf" "$conf.before-dsnakesos"
cat "$work/source.conf" >> "$conf"
echo "Added. From now on DsnakesOS and DSnakes Browse update together with the system."
if [ "${1:-}" != --yes ]; then
    echo "Now the whole PC is updated once. After this there is an Update button in Settings."
    pacman -Syu < /dev/tty
fi
