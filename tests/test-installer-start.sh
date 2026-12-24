#!/usr/bin/env bash
# Can the installer start with the packages of today? Run as root in an
# archlinux:base-devel container (see check.yml); it installs packages.
set -euo pipefail
[ -f /.dockerenv ] || { echo "only in a container" >&2; exit 2; }
cd "$(dirname "$0")/.."
{
    pacman-key --init; pacman-key --populate archlinux
    # shellcheck disable=SC2016
    printf '\n[cachyos]\nSigLevel = Never\nServer = https://mirror.cachyos.org/repo/$arch/$repo\n' >> /etc/pacman.conf
    pacman -Syu --noconfirm --needed cachyos-keyring
    sed -i '/^\[cachyos\]/,/^$/{/^SigLevel/d}' /etc/pacman.conf
    pacman -Syy
    pacman -S --noconfirm --needed cachyos-calamares cachyos-installer-libs
} > /tmp/log 2>&1 || { tail -n 40 /tmp/log; exit 1; }
pacman -Q cachyos-calamares kpmcore boost-libs
pacman -Si cachyos-calamares kpmcore | grep -E '^(Name|Version|Build Date)'
start() { QT_QPA_PLATFORM=offscreen HOME=/tmp timeout 30 calamares --version; }
start || echo "as it comes from CachyOS, it does not start"
settings/live-rootfs/usr/bin/dsnakesos-repair-installer
pacman -Q kpmcore
if pacman -Q kpmcore | grep -E "\.[89][0-9]-"; then echo "that is a beta"; exit 1; fi
start
settings/live-rootfs/usr/bin/dsnakesos-repair-installer  # again: nothing to do
echo "the installer starts"
# Every driver package the installer may pick must exist, or that PC gets none
printf '\n[multilib]\nInclude = /etc/pacman.d/mirrorlist\n' >> /etc/pacman.conf
pacman -Sy > /dev/null; pacman -S --noconfirm --needed chwd > /dev/null 2>&1
missing=0
for file in $(pacman -Qlq chwd | grep 'graphic_drivers/.*\.toml$'); do
    for package in $(sed -n "s/^packages = ['\"]\(.*\)['\"]/\1/p" "$file" | tr ' ' '\n' | sort -u); do
        pacman -Sp "$package" > /dev/null 2>&1 || { echo "::warning::the installer's driver package $package can't be installed"; missing=$((missing + 1)); }
    done
done
echo "driver packages checked, missing: $missing"
# The ones for virtual machines, all together, the way the installer asks
for set in "virtualbox-guest-utils" "spice-vdagent qemu-guest-agent vulkan-virtio lib32-vulkan-virtio gtkmm3 cachyos-drm-awaiter"; do
    # shellcheck disable=SC2086
    pacman -S --noconfirm --needed $set > /tmp/log 2>&1 || { echo "failed: $set"; tail -n 15 /tmp/log; exit 1; }
done
