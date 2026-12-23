#!/usr/bin/env bash
# Newer versions of our packages, signed with keys that are thrown away right
# after, for the installation test: it serves them to the virtual machine.
# Run as root in an archlinux:base-devel container, after build-iso.sh.
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
out="$repo/packaging/out/test-source"; rm -rf "$out"
work="$(mktemp -d)"; trap 'rm -rf "$work"' EXIT; chmod 755 "$work"
pacman -Sy --noconfirm --needed git > /dev/null
tar -C "$repo" --exclude=packaging/out --exclude=packaging/profile -cf - . | tar -C "$work" -xf -
rm -f "$work"/settings/rootfs/usr/share/pacman/keyrings/dsnakesos*
sed -i 's|^Server = .*|Server = http://10.0.2.2:8000/source|' "$work/settings/rootfs/usr/share/dsnakesos/update-source.conf"
"$work/packaging/make-key.sh" "$work/keys" > /dev/null 2>&1
# Higher than every number made from a date
DSNAKESOS_RELEASE=999999999999 BROWSE_RELEASE=99 "$work/packaging/build-packages.sh"
PACKAGE_SIGNING_KEY="$(cat "$work/keys/signing-key.asc")" "$work/packaging/sign-repo.sh"
cp -R "$work/packaging/out/x86_64" "$out"
chmod -R a+rX "$out"; ls -l "$out"
