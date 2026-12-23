# DsnakesOS

An operating system for PCs that feels familiar when you come from Windows, with
the [DSnakes Network](https://dsnakes.com/) built in. It is a thin layer on
[CachyOS](https://cachyos.org/) and Arch Linux, with the KDE Plasma desktop.

> **Alpha.** DsnakesOS is still being tested. Try it in a virtual machine or on a
> spare PC, and make a backup before you install it anywhere else. Installing an
> operating system can erase everything on a disk.

Website: [os.dsnakes.com](https://os.dsnakes.com/)

## What it adds

- a taskbar, Start menu and Settings that work the way Windows users know
- Windows programs through Wine, with a better choice shown first when there is one
- a Game Mode, app packs, and a way to copy files from a Windows disk
- DSnakes Search, News, Games and Music, and friends and messages for who signs in
- no statistics, and no account needed

## In this repository

| Path | What it is |
|---|---|
| [`docs/HOW-IT-WORKS.md`](docs/HOW-IT-WORKS.md) | How the parts fit together. Start here |
| [`docs/guide/`](docs/guide/) | The help pages that are also on the PC |
| [`docs/CHANGELOG.md`](docs/CHANGELOG.md) | What changed |
| [`docs/SOURCES.md`](docs/SOURCES.md) | Where the source of every part is |
| [`settings/`](settings/) | Every file DsnakesOS adds to a PC (`rootfs`) or to the installer (`live-rootfs`) |
| [`packaging/`](packaging/) | Builds the packages and the image |
| [`branding/`](branding/) | Logos and the scripts that make the pictures |
| [`tests/`](tests/) | Automatic checks, including an installation in a virtual machine |

## Build it yourself

On a computer with Docker and about 40 GB of free space:

```
docker run --rm --privileged -v "$PWD:/repo" archlinux:base-devel /repo/packaging/build-iso.sh
```

The image is then in `packaging/out/iso/`.

## Found a mistake?

Open an issue. For a security problem, please don't: mail
[info@dsnakes.com](mailto:info@dsnakes.com) first.

## Licence

GPL-3.0-or-later, see [LICENSE](LICENSE). The DSnakes names and logos are not part
of that licence: if you pass on a changed version, please give it your own name.
DSnakes Browse, which is on the image, has its own licence.

DsnakesOS is a separate project. It is not made or endorsed by CachyOS, Arch
Linux, KDE or Microsoft. Please don't ask them for help with it. Windows is a
trademark of Microsoft.
