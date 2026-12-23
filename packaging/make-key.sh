#!/usr/bin/env bash
# Makes the key that signs DsnakesOS packages. Run once, on your own PC, by a
# person: whoever has the private half can put software on every DsnakesOS PC.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
public="$here/settings/rootfs/usr/share/pacman/keyrings"
private="${1:-$HOME/dsnakesos-signing-key.asc}"
[ ! -e "$public/dsnakesos.gpg" ] || { echo "there is a key already: $public/dsnakesos.gpg" >&2; exit 1; }
[ ! -e "$private" ] || { echo "$private exists already" >&2; exit 1; }
GNUPGHOME="$(mktemp -d)"; export GNUPGHOME
trap 'gpgconf --kill gpg-agent; rm -rf "$GNUPGHOME"' EXIT
gpg --batch --quiet --pinentry-mode loopback --passphrase '' --quick-generate-key 'DsnakesOS packages <packages@dsnakes.com>' ed25519 sign never
print="$(gpg --batch --list-keys --with-colons | awk -F: '$1 == "fpr" { print $10; exit }')"
mkdir -p "$public"
gpg --batch --export "$print" > "$public/dsnakesos.gpg"
echo "$print:4:" > "$public/dsnakesos-trusted"
(umask 077; gpg --batch --armor --export-secret-keys "$print" > "$private")
echo "Fingerprint: $print"
echo "Private key: $private. Keep it offline, never in this repository."
