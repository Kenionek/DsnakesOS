#!/usr/bin/env bash
# Makes the keys that sign DsnakesOS packages. Run once, on your own PC, by a
# person: whoever has a private half can put software on every DsnakesOS PC.
#   signing key   goes to GitHub, for the signing step only
#   reserve key   stays offline. PCs trust it from the start, so a lost or stolen
#                 signing key can be replaced with a normal update.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
public="$here/settings/rootfs/usr/share/pacman/keyrings"
folder="${1:-$HOME/dsnakesos-keys}"
[ ! -e "$public/dsnakesos.gpg" ] || { echo "there is a key already: $public/dsnakesos.gpg" >&2; exit 1; }
[ ! -e "$folder" ] || { echo "$folder exists already" >&2; exit 1; }
GNUPGHOME="$(mktemp -d)"; export GNUPGHOME
trap 'gpgconf --kill gpg-agent; rm -rf "$GNUPGHOME"' EXIT
umask 077; mkdir -p "$folder"
prints=()
for kind in signing reserve; do
    gpg --batch --quiet --pinentry-mode loopback --passphrase '' --quick-generate-key "DsnakesOS packages ($kind) <packages@dsnakes.com>" ed25519 sign never
    print="$(gpg --batch --list-keys --with-colons "($kind)" | awk -F: '$1 == "fpr" { print $10; exit }')"
    gpg --batch --armor --export-secret-keys "$print" > "$folder/$kind-key.asc"
    prints+=("$print")
done
umask 022; mkdir -p "$public"
gpg --batch --export "${prints[@]}" > "$public/dsnakesos.gpg"
printf '%s:4:\n' "${prints[@]}" > "$public/dsnakesos-trusted"
cat > "$here/docs/KEYS.md" <<TEXT
# Keys for DsnakesOS updates

Every DsnakesOS and DSnakes Browse package is signed with one of these keys. \`get-updates.sh\` shows the same fingerprints before it changes anything.

| Key | Fingerprint |
|---|---|
| Signing | \`${prints[0]}\` |
| Reserve | \`${prints[1]}\` |
TEXT
echo "Signing key fingerprint: ${prints[0]}"
echo "Reserve key fingerprint: ${prints[1]}"
echo "The two secret files are in $folder. Never put them in this repository."
