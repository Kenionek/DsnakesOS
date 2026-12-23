#!/usr/bin/env bash
# Makes a release of the image in packaging/out/iso. A file in a release can be
# 2 GB at most, so the image goes in parts. Joining them on Linux:
#   cat dsnakesos-*.iso.part* > dsnakesos.iso
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/out/iso"
sudo chown -R "$(id -u)" .
iso="$(ls dsnakesos-*.iso)"
split -b 1900M -d -a 1 "$iso" "$iso.part"
tag="image-$(date -u +%Y%m%d-%H%M)"
gh release create "$tag" "$iso".part* "$iso.sha256" ./*-packages.txt --repo "$GITHUB_REPOSITORY" --target "$GITHUB_SHA" --prerelease \
    --title "DsnakesOS $tag (alpha)" --notes "Alpha. Try it in a virtual machine or on a spare PC. Installing it erases the disk you choose.

Known: after a restart you have to sign in to your DSnakes account again."
rm "$iso".part*
