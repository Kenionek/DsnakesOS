#!/usr/bin/env bash
# Builds the DsnakesOS packages into packaging/out/repo, a local pacman repo.
# Run on Arch/CachyOS (or in the CI container). makepkg refuses to run as root.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
out="$here/out/repo"
rm -rf "$out" && mkdir -p "$out"

# Every build gets a higher number, or PCs would never see it as an update
release="${DSNAKESOS_RELEASE:-$(git -c safe.directory='*' -C "$here" log -1 --format=%cd --date=format:%Y%m%d%H%M 2>/dev/null || echo 1)}"

build=(env DSNAKESOS_RELEASE="$release" PKGDEST="$out" BUILDDIR=/tmp/dsnakesos-makepkg PKGEXT=.pkg.tar.zst makepkg --force --nodeps --cleanbuild)
if [ "$(id -u)" = 0 ]; then
    chown -R nobody: "$out" "$here/dsnakesos"
    (cd "$here/dsnakesos" && setpriv --reuid=nobody --regid=nobody --clear-groups env HOME=/tmp "${build[@]}")
else
    (cd "$here/dsnakesos" && "${build[@]}")
fi
# DSnakes Browse is made elsewhere; here it only becomes a package. makepkg
# downloads it from browse.dsnakes.com and checks its SHA-256.
if [ "${WITH_BROWSE:-1}" = 1 ]; then
    browse=(env PKGDEST="$out" BUILDDIR=/tmp/dsnakesos-makepkg PKGEXT=.pkg.tar.zst makepkg --force --nodeps --cleanbuild)
    if [ "$(id -u)" = 0 ]; then
        chown -R nobody: "$here/dsnakes-browse"
        (cd "$here/dsnakes-browse" && setpriv --reuid=nobody --regid=nobody --clear-groups env HOME=/tmp "${browse[@]}")
    else
        (cd "$here/dsnakes-browse" && "${browse[@]}")
    fi
fi
repo-add -q "$out/dsnakesos.db.tar.gz" "$out"/*.pkg.tar.zst
