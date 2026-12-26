#!/usr/bin/env bash
# Builds the whole DsnakesOS image. Run as root in an archlinux:base-devel
# container started with --privileged (see .github/workflows/build-iso.yml).
# Result: packaging/out/iso/dsnakesos-<version>-x86_64.iso plus its checksum.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

./source-online.sh
echo "::group::Tools and package keys"
pacman-key --init
pacman-key --populate archlinux
# Unsigned for this one package only: it contains the key that lets pacman
# check everything else from the CachyOS repo from here on.
grep -q '^\[cachyos\]' /etc/pacman.conf || cat >> /etc/pacman.conf <<'CONF'

[cachyos]
SigLevel = Never
Server = https://mirror.cachyos.org/repo/$arch/$repo

[multilib]
Include = /etc/pacman.d/mirrorlist
CONF
pacman -Syu --noconfirm --needed archiso mkinitcpio-archiso git squashfs-tools grub cachyos-keyring
sed -i '/^\[cachyos\]/,/^$/{/^SigLevel/d}' /etc/pacman.conf
pacman -Syy
echo "::endgroup::"

echo "::group::Packages"
./build-packages.sh
# Everything Welcome and the installer offer must really exist upstream.
mapfile -t offered < <({
    grep -ohP '^(extras|windows)=\(\K[^)]+' ../settings/live-rootfs/usr/bin/dsnakesos-install-target
    python3 offered.py
} | tr ' ' '\n' | sed '/^$/d' | sort -u)
pacman -Si "${offered[@]}" > /dev/null
echo "offered packages exist: ${offered[*]}"
echo "::endgroup::"

echo "::group::Image profile"
rm -rf profile
git clone --depth 1 https://github.com/CachyOS/CachyOS-Live-ISO.git profile
./overlay.sh profile "$PWD/out/repo"
echo "::endgroup::"

# buildiso.sh expects a login shell: it hands the result to $USER.
USER="$(whoami)"
export USER
# One date for the whole build: buildiso.sh lost its own image when midnight passed
SOURCE_DATE_EPOCH="$(date +%s)"
export SOURCE_DATE_EPOCH
(cd profile && ./buildiso.sh -p desktop -v -w)

version="$(date -d "@$SOURCE_DATE_EPOCH" +%Y.%m.%d)"
mkdir -p out/iso
images=(profile/out/desktop/*.iso)
[ "${#images[@]}" = 1 ] || { echo "expected one image, got: ${images[*]}" >&2; exit 1; }
mv "${images[0]}" "out/iso/dsnakesos-$version-x86_64.iso"
cp profile/out/desktop/*.pkgs.txt "out/iso/dsnakesos-$version-packages.txt"
(cd out/iso && sha256sum ./*.iso | sed 's| \./| |' > "dsnakesos-$version-x86_64.iso.sha256")
ls -lh out/iso
