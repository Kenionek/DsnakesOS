#!/usr/bin/env bash
# Signs what build-packages.sh made and packs it for the server.
#   PACKAGE_SIGNING_KEY=... sign-repo.sh   (the armored private key)
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
public="$(cd "$here/../settings/rootfs/usr/share/pacman" && pwd)/keyrings/dsnakesos.gpg"
[ -n "${PACKAGE_SIGNING_KEY:-}" ] || { echo "PACKAGE_SIGNING_KEY is not set" >&2; exit 1; }
[ -s "$public" ] || { echo "no public key in the package yet: run packaging/make-key.sh first" >&2; exit 1; }
GNUPGHOME="$(mktemp -d)"; export GNUPGHOME
trap 'gpgconf --kill gpg-agent; rm -rf "$GNUPGHOME"' EXIT
gpg --batch --quiet --import <<< "$PACKAGE_SIGNING_KEY"
key="$(gpg --batch --list-secret-keys --with-colons | awk -F: '$1 == "fpr" { print $10; exit }')"
grep -q "^$key:" "${public%.gpg}-trusted" || { echo "this is not the key that DsnakesOS PCs trust" >&2; exit 1; }
sign() { gpg --batch --yes --local-user "$key" --detach-sign "$1"; }

out="$here/out/x86_64"; rm -rf "$out"; mkdir -p "$out"
cp "$here"/out/repo/dsnakesos-settings-*.pkg.tar.zst "$out/"  # dsnakesos-live is for the USB image only
cd "$out"
for package in *.pkg.tar.zst; do sign "$package"; done
repo-add -q dsnakesos.db.tar.gz ./*.pkg.tar.zst
# Plain files instead of links, for any web server
for name in db files; do rm -f "dsnakesos.$name"; mv "dsnakesos.$name.tar.gz" "dsnakesos.$name"; sign "dsnakesos.$name"; done
tar -C "$here/out" -cf "$here/out/dsnakesos-repo.tar" x86_64
