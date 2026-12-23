# Where the source is

**What we made** is in this repository. A release names the commit it was built from.

**Everything else** on the image are packages of CachyOS and Arch Linux, unchanged.
Each release has a list of them with their versions (`dsnakesos-*-packages.txt`).

| Packages from | Build files | Source |
|---|---|---|
| Arch Linux | [gitlab.archlinux.org/archlinux/packaging/packages](https://gitlab.archlinux.org/archlinux/packaging/packages) | named in each `PKGBUILD`; older versions in the [Arch Linux Archive](https://archive.archlinux.org/) |
| CachyOS | [github.com/CachyOS](https://github.com/CachyOS) | named in each `PKGBUILD` |

The image itself is made with [CachyOS-Live-ISO](https://github.com/CachyOS/CachyOS-Live-ISO).

DSnakes Browse is a separate program with its own licence. The changes to Mozilla's
files are in the folder `engine-changes` of every download.

Can't find the source of something? Mail [info@dsnakes.com](mailto:info@dsnakes.com)
and we will send it.
