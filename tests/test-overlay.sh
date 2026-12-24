#!/usr/bin/env bash
# Applies our changes to the current upstream ISO profile and installer.
# Pass existing checkouts to skip downloading:  test-overlay.sh ISO_DIR CALAMARES_DIR
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
fail() { echo "FAIL: $*" >&2; exit 1; }
if [ $# = 2 ]; then cp -R "$1" "$tmp/iso"; cp -R "$2" "$tmp/cala"; else
    git clone -q --depth 1 https://github.com/CachyOS/CachyOS-Live-ISO.git "$tmp/iso"
    git clone -q --depth 1 -b cachyos-dev https://github.com/CachyOS/cachyos-calamares.git "$tmp/cala"
fi

# --- the ISO profile
mkdir "$tmp/repo"; touch "$tmp/repo/dsnakesos-settings-1-1-any.pkg.tar.zst" "$tmp/repo/dsnakes-browse-1-1-x86_64.pkg.tar.zst"
packaging/overlay.sh "$tmp/iso" "$tmp/repo" >/dev/null
[ "$(grep -n '^\[dsnakesos\]' "$tmp/iso/archiso/pacman.conf" | cut -d: -f1)" -lt "$(grep -n '^\[cachyos\]' "$tmp/iso/archiso/pacman.conf" | cut -d: -f1)" ] || fail "repo order"
! grep -q CachyOS "$tmp"/iso/archiso/grub/grub.cfg || fail "old name in the boot menu"
grep -q 'vmlinuz-linux-cachyos ' "$tmp/iso/archiso/grub/grub.cfg" || fail "kernel path was changed"
grep -qx dsnakes-browse "$tmp/iso/archiso/packages_desktop.x86_64" || fail "DSnakes Browse is not on the image"
line() { grep -n "$1" "$tmp/iso/archiso/airootfs/usr/local/bin/calamares-online.sh" | tail -1 | cut -d: -f1; }
[ "$(line 'pacman -Sy --noconfirm cachyos-calamares')" -lt "$(line dsnakesos-prepare-installer)" ] || fail "prepare runs too early"
# shellcheck disable=SC2016
[ "$(line dsnakesos-prepare-installer)" -lt "$(line 'settings_${mode}.conf')" ] || fail "prepare runs too late"

grep -q '^HOOKS=(base udev plymouth ' "$tmp/iso/archiso/airootfs/etc/mkinitcpio.conf.d/archiso.conf" || fail "no start-up animation"
! grep -qE 'nomodeset.*splash|splash.*nomodeset' "$tmp/iso/archiso/grub/grub.cfg" || fail "fallback entry hides its messages"

for f in pacman.conf pacman-more.conf; do
    ! grep -q '^DisableDownloadTimeout' "$tmp/iso/archiso/airootfs/etc/$f" || fail "a dead download is waited for in $f"
done

# --- the installer, laid out like the cachyos-calamares package installs it
r="$tmp/root"; mkdir -p "$r/usr/share/calamares" "$r/etc/calamares/modules"
cp "$tmp"/cala/settings_*.conf "$r/usr/share/calamares/"
cp "$tmp"/cala/src/modules/*/*.conf "$tmp/cala/src/modules/netinstall/netinstall.yaml" "$r/etc/calamares/modules/"
mkdir -p "$r/usr/lib/calamares/modules/bootloader"; cp "$tmp/cala/src/modules/bootloader/main.py" "$r/usr/lib/calamares/modules/bootloader/"
mkdir -p "$r/usr/lib/calamares/modules/chwd"; cp "$tmp/cala/src/modules/chwd/main.py" "$r/usr/lib/calamares/modules/chwd/"
mkdir -p "$r/etc/calamares/scripts"; cp "$tmp/cala/src/scripts/pacstrap_calamares" "$r/etc/calamares/scripts/"
export DSNAKESOS_CONTROL="$PWD/settings/rootfs/usr/share/dsnakesos/control"
prepare=settings/live-rootfs/usr/bin/dsnakesos-prepare-installer
"$prepare" "$r"; "$prepare" "$r"  # twice: people do restart the installer
bash -n "$r/etc/calamares/scripts/pacstrap_calamares"
# shellcheck disable=SC2034,SC2317,SC2329 # used by the lines from that script
# The lines as they are in there now, with a pacman that fails twice
tries="$(newroot=/x; pacman_args=(base); n=0; sleep() { :; }; die() { echo "gave up"; }; pacman() { n=$((n + 1)); echo "$n $*"; [ "$n" -ge "${WORKS_AT:-3}" ]; }
    eval "$(sed -n '/^install_base()/,/^fi$/p' "$r/etc/calamares/scripts/pacstrap_calamares")")"
[ "$tries" = $'1 --sysroot /x -Sy base\n2 --sysroot /x -Sy base\n3 --sysroot /x -Sy base' ] || fail "base system isn't tried three times: $tries"
python3 - "$r" "$tmp/cala" <<'PY'
import sys, yaml
r, cala = sys.argv[1:]
load = lambda p: yaml.safe_load(open(p))
groups_of = lambda r: load(f"{r}/etc/calamares/modules/netinstall.yaml")
s = load(f"{r}/usr/share/calamares/settings.conf")
steps = [x for phase in s["sequence"] if "exec" in phase for x in phase["exec"]]
assert steps.count("shellprocess@dsnakesos") == 1, steps
at = steps.index("shellprocess@dsnakesos")
assert steps.index("packages@online") < at and steps.index("users") < at < steps.index("umount"), steps
assert [i for i in s["instances"] if i["id"] == "dsnakesos"] == [{"id": "dsnakesos", "module": "shellprocess", "config": "shellprocess_dsnakesos.conf"}]
assert at < steps.index("plymouthcfg") < steps.index("initcpio"), steps
ply = load(f"{r}/etc/calamares/modules/plymouthcfg.conf")
assert ply["plymouth_theme"] == "dsnakesos" and "plymouth_theme_amdgpu" not in ply
assert "plymouth" in [p for g in groups_of(r) for p in g.get("packages") or []]
assert s["branding"] == "dsnakesos"
pac = load(f"{r}/etc/calamares/modules/packages_online.conf")["pacman"]
assert pac["disable_download_timeout"] is False and pac["num_retries"] >= 2, pac
need = load(f"{r}/etc/calamares/modules/welcome_online.conf")["requirements"]
assert need["requiredStorage"] == 40 and "storage" in need["check"] and "storage" not in need["required"], need  # a warning, not a stop
assert not any(k.startswith("sidebar") for k in load(f"{r}/etc/calamares/modules/netinstall.conf")["label"])
groups = load(f"{r}/etc/calamares/modules/netinstall.yaml")
old = load(f"{cala}/src/modules/netinstall/netinstall.yaml")
plasma = next(g for g in groups if g["name"] == "KDE-Desktop")
assert plasma["selected"] is True and plasma["hidden"] is True and "plasma-desktop" in str(plasma), "no desktop would be installed"
for name in ("settings_online.conf", "settings.conf"):
    shown = str(load(f"{r}/usr/share/calamares/{name}")["sequence"])
    assert "packagechooser@desktop" not in shown and "packagechooser@bootloader" in shown, name  # pacstrap needs the last one's answer
office = [g for g in groups if g["name"] == "Office"]
assert len(office) == 1 and office[0]["selected"] is False and office[0]["packages"] == ["libreoffice-fresh"], office
packs = [g for g in groups if g["name"] == "Apps for what you do"]
assert len(packs) == 1 and len(packs[0]["subgroups"]) == 12, packs
for g in packs[0]["subgroups"]:
    assert g["packages"] and g["selected"] is False and g["critical"] is False and all(p["name"] and p["description"] for p in g["packages"]), g
assert "steam" in [p["name"] for p in packs[0]["subgroups"][0]["packages"]]
names = [g["name"].replace("DsnakesOS", "CachyOS") for g in groups if g not in office + packs]
assert [g.get("packages") for g in groups if g not in office + packs] == [g.get("packages") for g in old if g["name"] in names], "package names were changed"
gone = [g for g in old if g["name"] not in names]
assert "GNOME-Desktop" in [g["name"] for g in gone] and not any(g["selected"] or g["hidden"] for g in gone), gone
assert [n for n in names if n in ("KDE-Desktop", "Printing-Support", "Accessibility Tools")] == ["KDE-Desktop", "Printing-Support", "Accessibility Tools"], names
print("still offered:", ", ".join(names))
assert load(f"{r}/etc/calamares/modules/users.conf")["hostname"]["template"] == "dsnakesos-${cpu}"
assert not any("CachyOS" in g["name"] for g in groups)
load("settings/live-rootfs/etc/calamares/modules/shellprocess_dsnakesos.conf")
b = load("settings/live-rootfs/usr/share/calamares/branding/dsnakesos/branding.desc")
import os
for f in [*b["images"].values(), b["slideshow"]]:
    assert os.path.exists("settings/live-rootfs/usr/share/calamares/branding/dsnakesos/" + f), f
PY
# The start menu the installer writes: line 2, the default, must be our first kernel
python3 - "$r" "$tmp" <<'PY' || fail "start menu"
import pathlib
import re
import sys
import types
from unittest import mock

root, tmp = sys.argv[1:]
calamares = mock.MagicMock()
calamares.utils.get_target_platform.return_value = "desktop"
conf = pathlib.Path(f"{root}/etc/calamares/modules/bootloader.conf").read_text()
picture = re.search(r'(?m)^limineSplashLogo: "(.*)"', conf)[1]
calamares.job.configuration = {"limineSplashLogo": picture}
sys.modules.update({"libcalamares": calamares, "libcalamares.utils": calamares.utils})
code = pathlib.Path(f"{root}/usr/lib/calamares/modules/bootloader/main.py")
module = types.ModuleType("bootloader")
start = code.read_text().index("def update_limine_config")
end = code.read_text().index("def install_limine")
exec("import os, shutil, hashlib, libcalamares\n" + code.read_text()[start:end], module.__dict__)
module.get_uuid = lambda: "uuid"
module.get_kernel_params = lambda uuid: ["quiet"]
module.get_machine_id = lambda path: "0123"
new = pathlib.Path(tmp, "installed")
(new / "boot").mkdir(parents=True)
(new / "etc/default").mkdir(parents=True)
(new / picture[1:]).parent.mkdir(parents=True)
(new / picture[1:]).write_bytes(pathlib.Path("settings/rootfs" + picture).read_bytes())
module.update_limine_config("/boot", str(new), "efi")
menu = (new / "boot/limine.conf").read_text()
name = re.search(r"PRETTY_NAME '\"(.*)\"'", pathlib.Path("settings/rootfs/usr/share/libalpm/scripts/dsnakesos-branding").read_text())[1]
assert re.findall(r"(?m)^/.*", menu) == ["/+" + name], menu
assert "default_entry: 2" in menu and "timeout: 5" in menu and "wallpaper: boot():/start-menu.png#" in menu, menu
PY
# Drivers that can't be downloaded: three tries, then on, with a note for the user
mkdir "$tmp/bin"
# shellcheck disable=SC2016
printf '#!/bin/sh\necho "$2" >> %s/tries\n[ "$2" != chwd ]\n' "$tmp" > "$tmp/bin/arch-chroot"; chmod +x "$tmp/bin/arch-chroot"
WAIT=0 PATH="$tmp/bin:$PATH" settings/live-rootfs/usr/bin/dsnakesos-install-drivers "$r" > /dev/null
[ "$(grep -c chwd "$tmp/tries")" = 3 ] || fail "driver step: not three tries"
[ -s "$r/var/lib/dsnakesos/drivers-missing" ] || fail "driver step: nothing remembered"
# A tiny Hyper-V screen gets bigger; no other PC is touched
# shellcheck disable=SC2016
printf '#!/bin/sh\necho "$VIRT"\n' > "$tmp/bin/systemd-detect-virt"
cat > "$tmp/bin/kscreen-doctor" <<'SH'
#!/bin/sh
[ "$1" = -o ] || { echo "$1" >> "$SAID"; exit; }
printf '\033[01;32mOutput: \033[0;0m1 Virtual-1 enabled connected\n  Modes:  1:1024x768@60.00*!  2:1920x1080@60.00  3:1440x900@59.89  4:1280x800@59.81\n'
SH
chmod +x "$tmp"/bin/*; export SAID="$tmp/screen"; : > "$SAID"
for VIRT in none kvm microsoft; do VIRT=$VIRT PATH="$tmp/bin:$PATH" settings/live-rootfs/usr/bin/dsnakesos-live-screen; done
[ "$(cat "$SAID")" = output.Virtual-1.mode.3 ] || fail "screen size: $(cat "$SAID")"
# The clock: English with an American place becomes 24 hours, others stay
# shellcheck disable=SC2016
clock="$(sed -n '/^if \[ -f "$target\/etc\/locale.conf"/,/^fi/p' settings/live-rootfs/usr/bin/dsnakesos-install-target)"
[ -n "$clock" ] || fail "clock step not found"
for pair in "LANG=en_US.UTF-8 C.UTF-8" "LANG=en_US.UTF-8;LC_TIME=nl_NL.UTF-8 nl_NL.UTF-8" "LANG=pl_PL.UTF-8;LC_TIME=en_US.UTF-8 C.UTF-8" "LANG=pl_PL.UTF-8 "; do
    mkdir -p "$tmp/clock/etc"; tr ';' '\n' <<< "${pair% *}" > "$tmp/clock/etc/locale.conf"
    target="$tmp/clock" bash -euo pipefail -c "$clock"
    [ "$(sed -n 's/^LC_TIME=//p' "$tmp/clock/etc/locale.conf")" = "${pair#* }" ] || fail "clock for ${pair% *}"
done
# An upstream change must be an error, not a silent skip
sed -i '/plymouthcfg\|shellprocess@greetd\|btrfs_snapshot\|cleanup_calamares\|umount/d; /dsnakesos/d' "$r/usr/share/calamares/settings_online.conf"
if "$prepare" "$r" 2>/dev/null; then fail "changed upstream files went unnoticed"; fi
echo "overlay and installer OK"
