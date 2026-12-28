#!/usr/bin/env bash
# Turns a checkout of CachyOS-Live-ISO into the DsnakesOS image profile.
#   overlay.sh PROFILE_DIR REPO_DIR
# Stops when something upstream no longer looks as expected, so a change there
# shows up as a clear build error instead of a half-branded image.
set -euo pipefail
profile="${1:?usage: overlay.sh PROFILE_DIR REPO_DIR}"
repo="$(realpath "${2:?usage: overlay.sh PROFILE_DIR REPO_DIR}")"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
iso="$profile/archiso"
root="$iso/airootfs"

die() { echo "overlay: $*" >&2; exit 1; }
need() { grep -q -- "$2" "$1" || die "expected '$2' in $1 - upstream changed"; }

echo "==> Packages"
need "$iso/pacman.conf" '^\[cachyos\]'
sed -i "0,/^\[cachyos\]/s||[dsnakesos]\nSigLevel = Optional TrustAll\nServer = file://$repo\n\n[cachyos]|" "$iso/pacman.conf"
printf 'dsnakesos-settings\ndsnakesos-live\n' >> "$iso/packages_desktop.x86_64"
install -Dm644 -t "$root/usr/share/dsnakesos-live/packages" "$repo"/dsnakesos-settings-*.pkg.tar.zst
browse=("$repo"/dsnakes-browse-*.pkg.tar.zst)
if [ -e "${browse[0]}" ]; then
    printf 'dsnakes-browse\n' >> "$iso/packages_desktop.x86_64"
    install -Dm644 -t "$root/usr/share/dsnakesos-live/packages" "${browse[@]}"
fi

echo "==> Installer"
start="$root/usr/local/bin/calamares-online.sh"
# shellcheck disable=SC2016
anchor='sudo cp "/usr/share/calamares/settings_${mode}.conf" /etc/calamares/settings.conf'
need "$start" "$anchor"
# shellcheck disable=SC2016
sed -i 's|^\( *\)sudo cp "/usr/share/calamares/settings_${mode}.conf".*|\1{ sudo dsnakesos-repair-installer \&\& sudo dsnakesos-prepare-installer; } \|\| { read -rp "The installer could not be prepared. Press Enter to close."; exit 1; }\n\1echo dsnakesos-ready\n&|' "$start"
need "$start" 'sudo dsnakesos-repair-installer && sudo dsnakesos-prepare-installer'

# Upstream lets pacman wait for ever on a connection that died: the installer
# then stands still, and later so do updates (pacman-more.conf goes to the
# installed PC). Normally pacman gives up after 10 seconds without a byte and
# goes on with the next server.
echo "==> Downloads that got stuck"
for f in pacman.conf pacman-more.conf; do
    need "$root/etc/$f" '^ParallelDownloads'
    sed -i '/^DisableDownloadTimeout/d' "$root/etc/$f"
done

echo "==> Names and boot menu"
need "$iso/profiledef.sh" '^iso_label="COS_'
# iso_name stays: buildiso.sh looks for the image under that name. CI renames it.
sed -i -e 's/^iso_label="COS_/iso_label="DSNAKESOS_/' \
    -e 's|^iso_publisher=.*|iso_publisher="DSnakes Network <https://dsnakes.com>"|' \
    -e 's|^iso_application=.*|iso_application="DsnakesOS Live"|' "$iso/profiledef.sh"
sed -i 's/CachyOS/DsnakesOS/g' "$iso"/grub/*.cfg "$iso"/syslinux/*.cfg
for dir in grub syslinux; do cp "$here/../branding/boot/splash.png" "$iso/$dir/splash.png"; done
need "$iso/grub/grub.cfg" '^# Set default menu entry'
sed -i 's|^# Set default menu entry|# DSnakes picture behind the menu; plain black when it cannot be shown\ninsmod png\ninsmod gfxterm_background\nif background_image /boot/grub/splash.png; then\n    set color_normal=white/black\n    set color_highlight=black/light-green\nfi\n\n&|' "$iso/grub/grub.cfg"
need "$profile/util-iso.sh" '^generate_motd()'
echo DsnakesOS > "$profile/archiso/airootfs/etc/hostname"
sed -i '/^generate_motd()/,/^}/{/Archiso Sources/!s/CachyOS/DsnakesOS/g}' "$profile/util-iso.sh"

echo "==> Start-up animation"
hooks="$root/etc/mkinitcpio.conf.d/archiso.conf"
need "$hooks" '^HOOKS=(base udev '
sed -i 's/^HOOKS=(base udev /HOOKS=(base udev plymouth /' "$hooks"
printf 'plymouth\n' >> "$iso/packages_desktop.x86_64"
# Not for the fallback entries: those must show what goes wrong.
for f in "$iso"/grub/*.cfg "$iso"/syslinux/*.cfg "$iso"/efiboot/loader/entries/*.conf; do
    sed -i -E '/copytoram=auto/{/nomodeset/!s/ copytoram=auto/ copytoram=auto quiet splash/}' "$f"
done
need "$iso/grub/grub.cfg" 'quiet splash'

echo "==> Compression"
# zstd builds much faster than upstream's xz and makes the live system snappier,
# for a slightly larger file.
need "$iso/profiledef.sh" '^airootfs_image_tool_options='
sed -i "s/^airootfs_image_tool_options=.*/airootfs_image_tool_options=('-comp' 'zstd' '-Xcompression-level' '19' '-b' '1M')/" "$iso/profiledef.sh"
bash -n "$iso/profiledef.sh" && bash -n "$start" && bash -n "$profile/util-iso.sh"
echo "==> Profile ready"
