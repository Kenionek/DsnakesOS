#!/usr/bin/env bash
# A rehearsal of our updates on a clean system, with throw-away keys: build,
# sign, put online, and a PC with the old versions gets the new ones. Then
# everything that must be refused, and everything that can go wrong.
# Run as root in a throw-away archlinux:base-devel container (--privileged for
# the small disk and the missing network), see .github/workflows/check.yml.
# shellcheck disable=SC2016 # the $ are for pacman.conf and other shells
set -euo pipefail
[ -f /.dockerenv ] || { echo "only in a container: it changes the whole system" >&2; exit 2; }
repo="$(cd "$(dirname "$0")/.." && pwd)"
export LC_ALL=C
step() { echo "::endgroup::"; echo "::group::$*"; }
bad() { echo "::endgroup::"; echo "::error::$*"; tail -n 40 /var/log/dsnakesos-update.log 2>/dev/null || true; exit 1; }
ok() { echo "ok   $*" | tee -a /tmp/results; }

echo "::group::A clean system"
pacman-key --init > /dev/null 2>&1; pacman-key --populate archlinux > /dev/null 2>&1
printf '\n[cachyos]\nSigLevel = Never\nServer = https://mirror.cachyos.org/repo/$arch/$repo\n' >> /etc/pacman.conf
sed -i '/^NoExtract\|^NoProgressBar/d' /etc/pacman.conf
pacman -Syu --noconfirm --needed git python cachyos-keyring > /tmp/setup.log 2>&1 || { tail /tmp/setup.log; exit 1; }
sed -i '/^\[cachyos\]/,$ s/^SigLevel = Never/#&/' /etc/pacman.conf
pacman -Sy > /dev/null
echo "Discover and the system: $(pacman -Si discover | sed -n '/^Optional Deps/,/^Conflicts/p' | grep -i packagekit || echo 'no packagekit')"

step "The old versions, as on a PC with the alpha: no key, no source"
work=/tmp/work; cp -a "$repo" "$work"; chmod 755 "$work"; keyrings="$work/settings/rootfs/usr/share/pacman/keyrings"; rm -f "$keyrings"/dsnakesos*
sed -i 's|^Server = https://os.dsnakes.com.*|Server = http://127.0.0.1:8001/repo/$arch|; s|^Server = https://github.com.*|Server = http://127.0.0.1:8002/latest|' "$work/settings/rootfs/usr/share/dsnakesos/update-source.conf"
[ "$(grep -c '127.0.0.1' "$work/settings/rootfs/usr/share/dsnakesos/update-source.conf")" = 2 ]
build() { (cd "$work" && DSNAKESOS_RELEASE="$1" BROWSE_RELEASE="$1" packaging/build-packages.sh) > /tmp/build.log 2>&1 || { tail -30 /tmp/build.log; bad "build $1"; }; }
build 1
pacman -U --noconfirm "$work"/packaging/out/repo/{dsnakesos-settings,dsnakes-browse}-*.pkg.tar.zst > /tmp/old.log 2>&1 || { tail -20 /tmp/old.log; bad "installing the old versions"; }
has() { [ "$(pacman -Q dsnakesos-settings dsnakes-browse | sed 's/.*-//' | sort -u)" = "$1" ]; }
if has 1; then ok "a PC with version 1 of both"; else bad "a PC with version 1 of both"; fi
grep -qx 'NAME="DsnakesOS"' /etc/os-release

step "Keys, and version 2 signed and online"
mkdir -p /tmp/one/repo /tmp/two
serve() { python3 -m http.server "$1" --bind 127.0.0.1 --directory "$2" > /dev/null 2>&1 & echo $! > "/tmp/server-$1"; for _ in $(seq 50); do curl -s -o /dev/null "http://127.0.0.1:$1/" && return; sleep 0.1; done; bad "no server"; }
down() { kill "$(cat "/tmp/server-$1")"; sleep 0.3; }
"$work/packaging/make-key.sh" /tmp/keys > /dev/null 2>&1
sign() { PACKAGE_SIGNING_KEY="$(cat "$1")" "$work/packaging/sign-repo.sh" > /tmp/sign.log 2>&1 || { cat /tmp/sign.log; bad "signing"; }; }
publish() { rm -rf /tmp/one/repo/x86_64 /tmp/two/latest; cp -R "$work/packaging/out/x86_64" /tmp/one/repo/; cp -R "$work/packaging/out/x86_64" /tmp/two/latest; }
release() { build "$1"; sign /tmp/keys/signing-key.asc; publish; }
release 2
join="$work/packaging/out/x86_64/get-updates.sh"
cp /etc/pacman.conf /tmp/pacman.conf.first
if bash "$join" --yes > /tmp/join.log 2>&1; then bad "added a source that is not online"; fi
if cmp -s /etc/pacman.conf /tmp/pacman.conf.first; then ok "way in: refuses while the source is offline, changes nothing"; else bad "way in: refuses while the source is offline, changes nothing"; fi
serve 8001 /tmp/one; serve 8002 /tmp/two
echo x >> /tmp/one/repo/x86_64/dsnakesos.db; echo x >> /tmp/two/latest/dsnakesos.db
if bash "$join" --yes > /tmp/join.log 2>&1; then bad "added a source with a changed list"; fi
if cmp -s /etc/pacman.conf /tmp/pacman.conf.first; then ok "way in: refuses a changed source, changes nothing"; else bad "way in: refuses a changed source, changes nothing"; fi
publish
bash "$join" --yes > /tmp/join.log 2>&1 || { cat /tmp/join.log; bad "the way in"; }
cat /tmp/join.log; cp /etc/pacman.conf /tmp/pacman.conf.second
[[ "$(bash "$join" --yes)" == *"Nothing to do"* ]] || bad "the second time"; if cmp -s /etc/pacman.conf /tmp/pacman.conf.second; then ok "way in: works, and the second time does nothing"; else bad "way in: works, and the second time does nothing"; fi

step "A normal update"
pacman -Syu --noconfirm > /tmp/update.log 2>&1 || { tail -30 /tmp/update.log; bad "pacman -Syu"; }
if has 2; then ok "pacman -Syu brings version 2 of DsnakesOS and Browse"; else bad "pacman -Syu brings version 2 of DsnakesOS and Browse"; fi
[ "$(wc -l < /usr/share/pacman/keyrings/dsnakesos-trusted)" = 2 ] || bad "both public keys in the package"

step "The Update button's work"
button() { rm -f /var/cache/pacman/pkg/dsnake*; /usr/lib/dsnakesos/update run || true; said="$(cat /run/dsnakesos-update/state)"; echo "state: $said"; }
release 3; button
if has 3 && [[ "$said" == done* && "$said" != *no-dsnakes* ]]; then ok "the button brings version 3"; else bad "button: $said"; fi
button; [[ "$said" == "done" || "$said" == "done restart" ]] || bad "nothing to do: $said"

step "Our server freezes halfway a package"
# Set like CachyOS does it: wait for ever. The button must get past that.
grep -q '^DisableDownloadTimeout' /etc/pacman.conf || sed -i 's/^\[options\]/&\nDisableDownloadTimeout/' /etc/pacman.conf
release 3.5; down 8001; down 8002
cat > /tmp/freeze.py <<'PY'
import http.server
import os
import sys
import time


class Resume(http.server.SimpleHTTPRequestHandler):
    """Goes on where a download stopped, like GitHub and the mirrors do."""
    def do_GET(self):
        if "Range" not in self.headers:
            return super().do_GET()
        with open(self.translate_path(self.path), "rb") as f:
            data, start = f.read(), int(self.headers["Range"].split("=")[1].split("-")[0])
        open("/tmp/resumed", "w").close()
        self.send_response(206)
        self.send_header("Content-Range", f"bytes {start}-{len(data) - 1}/{len(data)}")
        self.send_header("Content-Length", str(len(data) - start))
        self.end_headers()
        self.wfile.write(data[start:])


class Freeze(http.server.SimpleHTTPRequestHandler):
    def copyfile(self, source, outputfile):
        if not self.path.endswith(".pkg.tar.zst"):
            return super().copyfile(source, outputfile)
        outputfile.write(source.read(os.fstat(source.fileno()).st_size // 2))
        outputfile.flush()
        open("/tmp/frozen", "w").close()
        time.sleep(3600)


port = int(sys.argv[1])
kind, place = {8001: (Freeze, "/tmp/one"), 8002: (Resume, "/tmp/two")}[port]
http.server.ThreadingHTTPServer(("127.0.0.1", port), lambda *a: kind(*a, directory=place)).serve_forever()
PY
for port in 8001 8002; do python3 /tmp/freeze.py "$port" > /dev/null 2>&1 & echo $! > "/tmp/server-$port"; done
sleep 1; began=$SECONDS
rm -f /var/cache/pacman/pkg/dsnake*; timeout 240 /usr/lib/dsnakesos/update run || true
said="$(cat /run/dsnakesos-update/state)"; echo "state: $said, $((SECONDS - began)) seconds"
if ! [ -e /tmp/frozen ] || ! [ -e /tmp/resumed ]; then bad "no server froze or went on, so this tested nothing"; fi
if has 3.5; then ok "a server that freezes: the rest comes from the second place"; else bad "a server that freezes: $said"; fi
down 8001; down 8002; serve 8001 /tmp/one; serve 8002 /tmp/two

step "Our server is down"
release 4; down 8001; button
if has 4 && [[ "$said" != *no-dsnakes* ]]; then ok "our server down: version 4 comes from the second place"; else bad "second place: $said"; fi
# Both down: everything else must still update. A small package plays Arch's part.
mkdir -p /tmp/other/pkg && cd /tmp/other
other() { printf 'pkgname=other-part\npkgver=%s\npkgrel=1\narch=(any)\npackage() { install -d "$pkgdir/usr/share/other-part"; }\n' "$1" > pkg/PKGBUILD; chown -R nobody: /tmp/other
    (cd pkg && setpriv --reuid=nobody --regid=nobody --clear-groups env HOME=/tmp PKGDEST=/tmp/other BUILDDIR=/tmp/other-build makepkg -f --nodeps > /tmp/other.log 2>&1) || { cat /tmp/other.log; bad other; }
    rm -f other.db* other.files*; repo-add -q other.db.tar.gz "other-part-$1-1-any.pkg.tar.zst"; }
other 1; printf '\n[other]\nSigLevel = Never\nServer = file:///tmp/other\n' >> /etc/pacman.conf
pacman -Sy --noconfirm other-part > /dev/null 2>&1; other 2
down 8002; build 5
if pacman -Syu --noconfirm > /tmp/plain.log 2>&1; then echo "note: plain pacman goes on without us"; else echo "note: plain pacman -Syu stops while both places are down"; fi
button
if [ "$(pacman -Q other-part)" = "other-part 2-1" ] && [[ "$said" == *no-dsnakes* ]] && has 4; then ok "both places down: everything else is updated, and it says so"; else bad "both down: $said"; fi
serve 8001 /tmp/one; serve 8002 /tmp/two

step "What must be refused"
sign /tmp/keys/signing-key.asc; publish
refused() { # what, and it must hold for plain pacman and for the button
    rm -f /var/cache/pacman/pkg/dsnake* /var/lib/pacman/sync/dsnakesos*
    if pacman -Syu --noconfirm > /tmp/refused.log 2>&1; then bad "pacman accepted: $1"; fi
    has 4 || bad "installed: $1"
    grep -E '^error' /tmp/refused.log | head -3
    button; has 4 || bad "the button installed: $1"
    [[ "$said" == *no-dsnakes* ]] || bad "$1: $said"
    ok "refused: $1"; publish; }
both() { for d in /tmp/one/repo/x86_64 /tmp/two/latest; do (cd "$d" && "$@"); done; }
# shellcheck disable=SC2016
both bash -c 'printf x >> "$(ls dsnakesos-settings-*.zst)"'; refused "a changed package"
both bash -c 'printf x >> dsnakesos.db'; refused "a changed package list"
both rm dsnakesos.db.sig; refused "a package list without signature"
# The list carries the signatures of the packages too, so make one that doesn't
cp -R "$work/packaging/out/x86_64" /tmp/unsigned; cd /tmp/unsigned; rm -f dsnakesos.* ./*.zst.sig
repo-add -q dsnakesos.db.tar.gz ./*.pkg.tar.zst; rm dsnakesos.db; mv dsnakesos.db.tar.gz dsnakesos.db
GNUPGHOME=/tmp/gpg-test; export GNUPGHOME; mkdir -m 700 "$GNUPGHOME"; gpg --batch --quiet --import /tmp/keys/signing-key.asc; gpg --batch --detach-sign dsnakesos.db; gpgconf --kill gpg-agent; unset GNUPGHOME
both bash -c 'rm -f ./*; cp /tmp/unsigned/* .'; refused "a package without signature"
# Somebody else's key, for everything
cp -R "$work" /tmp/thief; rm "$keyrings"/dsnakesos*; mv "$work" /tmp/real; mv /tmp/thief "$work"; rm "$keyrings"/dsnakesos*
"$work/packaging/make-key.sh" /tmp/thief-keys > /dev/null 2>&1; sign /tmp/thief-keys/signing-key.asc
cp "$keyrings/dsnakesos-trusted" /tmp/thief-trusted; mkdir -m 700 /tmp/thief-gpg
both bash -c 'rm -f ./*; cp /tmp/work/packaging/out/x86_64/* .'
rm -rf "$work"; mv /tmp/real "$work"
mkdir -p "$keyrings"; cp /usr/share/pacman/keyrings/dsnakesos* "$keyrings/"
cp -R /tmp/one/repo/x86_64 /tmp/thief-files
refused "another key"
# pacman offers to fetch unknown keys from the internet. Having one isn't trusting it.
gpg --batch --quiet --homedir /tmp/thief-gpg --import /tmp/thief-keys/signing-key.asc 2>/dev/null; gpg --batch --homedir /tmp/thief-gpg --export > /tmp/thief.gpg
pacman-key --add /tmp/thief.gpg > /dev/null 2>&1; [[ "$(pacman-key --list-keys 2>/dev/null)" == *"$(cut -d: -f1 /tmp/thief-trusted | head -n 1)"* ]] || bad "the test key wasn't added"
both bash -c 'rm -f ./*; cp /tmp/thief-files/* .'; refused "another key, even when this PC has fetched it"
button; if has 5; then ok "and the real version 5 still comes after all that"; else bad "after refusals: $said"; fi

step "A stolen or lost key: the reserve key takes over"
print="$(head -n 1 "$keyrings/dsnakesos-trusted" | cut -d: -f1)"
echo "$print" > "$keyrings/dsnakesos-revoked"
build 6; sign /tmp/keys/reserve-key.asc; publish; button
has 6 || bad "reserve key: $said"
build 7; sign /tmp/keys/signing-key.asc; publish; rm -f /var/cache/pacman/pkg/dsnake*
if pacman -Syu --noconfirm > /tmp/refused.log 2>&1 || has 7; then bad "the withdrawn key still works"; fi
ok "the reserve key replaces the signing key, and the old one is refused from then on"
sign /tmp/keys/reserve-key.asc; publish

step "Full disk, no internet, another update"
mount -t tmpfs -o size=300m tmpfs /var/cache/pacman/pkg; button
if [ "$said" = "failed full" ] && has 6; then ok "full disk: says so before anything changes"; else bad "full: $said"; fi
umount /var/cache/pacman/pkg
unshare -n /usr/lib/dsnakesos/update run || true; said="$(cat /run/dsnakesos-update/state)"
if [[ "$said" == "failed offline" || "$said" == "failed servers" ]] && has 6; then ok "no internet: $said, nothing changed"; else bad "offline: $said"; fi
exec 8> /var/lib/pacman/db.lck; button; if [ "$said" = "failed busy" ]; then ok "another update running: waits its turn"; else bad "busy: $said"; fi
exec 8>&-; [ -e /var/lib/pacman/db.lck ] || bad "no lock left to test with"
button; if has 7 && [ ! -e /var/lib/pacman/db.lck ]; then ok "a lock left by a power cut doesn't block the next update"; else bad "old lock: $said"; fi
echo "::endgroup::"; echo; cat /tmp/results; echo "updates OK"
