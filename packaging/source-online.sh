#!/usr/bin/env bash
# May an image be built now? With our keys in the package, every PC installed
# from it uses our update source. If that isn't online, those PCs can't update.
set -euo pipefail
share="$(cd "$(dirname "${BASH_SOURCE[0]}")/../settings/rootfs/usr/share" && pwd)"
keys="$share/pacman/keyrings/dsnakesos.gpg"
[ -s "$keys" ] || { echo "no keys yet, so this image doesn't know our update source"; exit 0; }
work="$(mktemp -d)"; trap 'rm -rf "$work"' EXIT
while read -r url; do
    url="${url//\$arch/x86_64}"
    if curl -fsSL -m 60 -o "$work/db" "$url/dsnakesos.db" && curl -fsSL -m 60 -o "$work/db.sig" "$url/dsnakesos.db.sig" &&
        gpgv --quiet --keyring "$keys" "$work/db.sig" "$work/db" 2>/dev/null; then echo "the update source is online and signed: $url"; exit 0; fi
    echo "not usable: $url"
done < <(sed -n 's/^Server = //p' "$share/dsnakesos/update-source.conf")
echo "::error::The package has our keys, but the update source isn't online. Release the packages first." >&2
exit 1
