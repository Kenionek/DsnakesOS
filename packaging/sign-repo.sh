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
cp "$here"/out/repo/{dsnakesos-settings,dsnakes-browse}-*.pkg.tar.zst "$out/"  # dsnakesos-live is for the USB image only
# The way in for PCs from before this source: carries the public keys
text="$(cat "$here/get-updates.sh")"
text="${text/@KEYS@/"$(base64 -w0 "$public")"}"
printf '%s\n' "${text/@SOURCE@/"$(base64 -w0 "$here/../settings/rootfs/usr/share/dsnakesos/update-source.conf")"}" > "$out/get-updates.sh"
cd "$out"
sign get-updates.sh
# GitHub changes other characters in the names of files
for name in *; do [[ "$name" =~ ^[A-Za-z0-9._-]+$ ]] || { echo "name can't be used on GitHub: $name" >&2; exit 1; }; done
for package in *.pkg.tar.zst; do sign "$package"; done
repo-add -q dsnakesos.db.tar.gz ./*.pkg.tar.zst
# Plain files instead of links, for any web server
for name in db files; do rm -f "dsnakesos.$name"; mv "dsnakesos.$name.tar.gz" "dsnakesos.$name"; sign "dsnakesos.$name"; done
tar -C "$here/out" -cf "$here/out/dsnakesos-repo.tar" x86_64
