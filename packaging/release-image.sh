#!/usr/bin/env bash
# Makes a release of the image in packaging/out/iso. A file in a release can be
# 2 GB at most, so the image goes in parts. Joining them on Linux:
#   cat dsnakesos-*.iso.part* > dsnakesos.iso
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/out/iso"
sudo chown -R "$(id -u)" .
iso="$(ls dsnakesos-*.iso)"
split -b 450M -d -a 1 "$iso" "$iso.part"
tag="image-$(date -u +%Y%m%d-%H%M)"
# A draft until every part is there, so nobody downloads half an image
gh release create "$tag" "$iso.sha256" ./*-packages.txt --repo "$GITHUB_REPOSITORY" --target "$GITHUB_SHA" --prerelease --draft \
    --title "DsnakesOS $tag (alpha)" --notes "Alpha. Try it in a virtual machine or on a spare PC. Installing it erases the disk you choose.

Known: after a restart you have to sign in to your DSnakes account again."
for part in "$iso".part*; do
    for try in 1 2 3 4; do
        echo "$(date +%T) $part, try $try"
        timeout 240 gh release upload "$tag" "$part" --repo "$GITHUB_REPOSITORY" --clobber && break
        [ "$try" -lt 4 ] || { echo "::error::$part could not be uploaded"; exit 1; }
    done
done
gh release edit "$tag" --repo "$GITHUB_REPOSITORY" --draft=false
rm "$iso".part*
