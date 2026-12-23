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

- **Updates for our own package are built but not switched on.** See below.
- ARM.

## Start menu, Settings, Hello and help pages

- `plasmoids/com.dsnakes.start`: `StartView.qml` is the menu itself in plain QtQuick, so `tests/test-start.py` can use it without Plasma. `main.qml` connects it to KDE's app list, search and power actions.
- `dsnakesos-hello` and `dsnakesos-control` share `dsnakes_ui.py` and the QML parts in `dsnakesos/control/`. Apps to offer are in `apps.json`, looks in `looks.json`. The build checks that every offered package exists.
- `dsnakesos-control` shows `dsnakesos/control/pages.json`. To add a setting, add an entry there: `kcm` opens a KDE settings page, `run` starts a program, `terminal` runs a command in a visible terminal, `check`/`on`/`off` makes a switch.
- Switches that need administrator rights go through `/usr/lib/dsnakesos/admin`, which only accepts a fixed list of words.
- The help pages are written in `docs/guide/`. Run `settings/make-help.py` after changing it.

## Updates for DsnakesOS itself

CachyOS's sources update everything except our own package. That one comes from `https://os.dsnakes.com/repo`:

1. `packaging/make-key.sh` makes the signing key, once. The public half goes in the package. The private half is never in this repository.
2. The workflow *Release DsnakesOS packages* builds, signs and publishes a release here, from `main` only.
3. The update server puts a release online only if every file has our signature.
4. The installer adds the source to new PCs, but **only when the public key is in the package**. The order matters: a source that doesn't answer stops *all* updates on a PC. So first the server, then an image with the key.
