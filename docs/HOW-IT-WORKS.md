# How DsnakesOS is put together

DsnakesOS is a thin layer on CachyOS: its repos, kernel and installer, plus two packages of our own.

| Package | Where it goes | What's in it |
|---|---|---|
| `dsnakesos-settings` | live image **and** installed PC | desktop, DSnakes Network defaults, tools (`settings/rootfs`) |
| `dsnakesos-live` | live image only | installer look and integration (`settings/live-rootfs`) |

**Why a package?** The CachyOS installer doesn't copy the live system to the disk. It downloads a fresh one. Until 0.2.0 our changes were only files on the live image, so an installed PC would have been plain CachyOS. Now `dsnakesos-prepare-installer` adds a step to the installer that puts `dsnakesos-settings` on the new system.

## DSnakes Network defaults

All of these can be changed by the user; nothing is locked.

| What | How |
|---|---|
| Social, Games, News on the taskbar; plus Search, Tools, Music in the Start menu | `usr/share/applications/dsnakes-*.desktop`, opened in the default browser |
| DSnakes Today widget: game of the day and news | `usr/share/plasma/plasmoids/com.dsnakes.today`, public pages only, every 30 minutes |
| Start menu search ends with "Search DSnakes for ..." | `dsnakesos-search-runner`. What you type is only sent when you pick that result |
| `ds:something` in the Start menu or file manager | `usr/share/kf6/searchproviders/dsnakes.desktop` |
| Firefox: search engine, home page, bookmarks bar | `usr/lib/firefox/distribution/policies.json` |
| Optional account with desktop notifications | `dsnakesos-account` |

DSnakes Browse is on the taskbar and in Start. Firefox stays the default browser for now.

## How defaults are applied

`etc/xdg/plasma-workspace/env/05-dsnakesos.sh` puts `/usr/share/dsnakesos/xdg` ahead of the system settings. User settings in `~/.config` always win, and updates to our package reach existing users too, which files in `/etc/skel` never would.

`os-release` is rewritten by a pacman hook that runs after CachyOS's. `ID` stays `cachyos` because its hardware tools check it.

## Building and testing

- **Check** runs on every push: files, account and notification tests against a mock server, the search plugin, and our changes against the *current* CachyOS sources.
- **Build DsnakesOS ISO** is started by hand. It builds the image, boots it in a virtual machine, installs it on an empty disk there, and saves screenshots.
- Pictures come from `branding/make-assets.py`, which uses the network's logos in `branding/source`.

If upstream changes something we hook into, the build stops with a message saying what changed.

## Not there yet

- **Updates for our own packages are built and rehearsed, but not switched on.** See below.
- ARM.

## Start menu, Settings, Hello and help pages

- `plasmoids/com.dsnakes.start`: `StartView.qml` is the menu itself in plain QtQuick, so `tests/test-start.py` can use it without Plasma. `main.qml` connects it to KDE's app list, search and power actions.
- `dsnakesos-hello` and `dsnakesos-control` share `dsnakes_ui.py` and the QML parts in `dsnakesos/control/`. Apps to offer are in `apps.json`, looks in `looks.json`. The build checks that every offered package exists.
- `dsnakesos-control` shows `dsnakesos/control/pages.json`. To add a setting, add an entry there: `kcm` opens a KDE settings page, `run` starts a program, `terminal` runs a command in a visible terminal, `check`/`on`/`off` makes a switch.
- Switches that need administrator rights go through `/usr/lib/dsnakesos/admin`, which only accepts a fixed list of words.
- The help pages are written in `docs/guide/`. Run `settings/make-help.py` after changing it.

## Updates

**The Update button.** `dsnakesos-update` is only a window. After the password question it starts `dsnakesos-update.service`, which runs `/usr/lib/dsnakesos/update` as a system service: closing the window or updating the desktop can't stop it halfway, and turning the PC off waits for it. It first looks in a copy of the package lists, checks the free space, and then does one full `pacman -Syu`, followed by the store apps. It never updates single packages. The log is `/var/log/dsnakesos-update.log`.

**Who tells about updates.** The weekly check-up, and `dsnakesos-update --look` when DSnakes Browse or DsnakesOS has a new version. CachyOS's tray icon and Discover's message are switched off by `dsnakesos-branding`.

**DsnakesOS and DSnakes Browse** come from our own source, `update-source.conf`:

1. `packaging/make-key.sh` makes two keys, once: one for signing, one in reserve. The public halves go in the package. The private halves are never in this repository.
2. The workflow *Release DsnakesOS packages* builds, waits for approval, signs, tries the result with pacman, and publishes. Only the signing step sees the key.
3. The files are online twice: on `os.dsnakes.com` and as the latest release on GitHub. PCs use the second when the first doesn't answer. Both hold the same signed files, and a PC refuses everything without our signature, so neither place has to be trusted.
4. When both are down or wrong, the Update button updates everything else and says that ours were skipped. Plain `pacman -Syu` in a terminal stops in that case.
5. The installer adds the source to new PCs, but **only when the public keys are in the package**. So first the packages online, then an image with the keys.
6. PCs with an older DsnakesOS use `get-updates.sh`, which is published with the packages.

`tests/rehearse-updates.sh` tries all of this on a clean system with keys made for the test. The installation test does it once more with the real window.

**A new version of DSnakes Browse:** put the Linux file in the branch `browse-files`, change `pkgver` and `sha256sums` in `packaging/dsnakes-browse/PKGBUILD` (and `pkgrel` to 1), merge to `main`, and run the workflow. Browse in `/opt` doesn't update itself; the system does.

**The signing key is lost:** put the reserve key in its place and release again. PCs trust it already. Then make a new reserve key and add its public half to `dsnakesos.gpg` and `dsnakesos-trusted`.

**The signing key is stolen:** the same, and in that release also put the fingerprint of the stolen key in `settings/rootfs/usr/share/pacman/keyrings/dsnakesos-revoked`. Every PC that installs it refuses the old key from then on. Also replace the key ring on the update server, and tell people to update.
