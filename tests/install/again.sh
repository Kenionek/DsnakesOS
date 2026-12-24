#!/bin/bash
# After the update and a restart, as the same user.
host=http://10.0.2.2:8000
export DSNAKES_API=$host/api DSNAKES_SOCIAL_API=$host/api
is() { local what="$1"; shift; if "$@" > /dev/null 2>&1; then echo "ok   $what"; else echo "BAD  $what"; fi; }
{
    is "the sign-in is still in the password store" bash -c 'secret-tool lookup service dsnakes-network kind refresh-token | grep -q refresh'
    is "still signed in after a restart" bash -c '[ "$(dsnakesos-account status)" = "signed in" ]'
    # shellcheck disable=SC2016
    is "still DsnakesOS after the update" bash -c '. /etc/os-release; [[ $NAME == DsnakesOS ]]'
    is "nothing left to update" bash -c 'n=$(checkupdates 2>/dev/null | wc -l); [ "$n" -lt 5 ]'
    systemctl --user show-environment | grep DSNAKES
    journalctl --user -b -u dsnakesos-notify-sync --no-pager -n 8
    echo "failed services:"; systemctl --failed --no-legend --plain
    uname -r; pacman -Q | grep -E '^(linux|linux-cachyos|glibc|plasma-workspace|qt6-base) '
    if pacman -Q linux > /dev/null 2>&1; then  # the test with a big update
        is "the new kernel has its files" bash -c 'ls -d /usr/lib/modules/*/pkgbase | xargs grep -lx linux'
        is "the new kernel is in the start menu" bash -c 'echo snake-disk-42 | sudo -S -p "" grep -qE "linux( |$|/)" /boot/limine.conf'
        echo snake-disk-42 | sudo -S -p "" grep -E "^ *//|^default" /boot/limine.conf | head -12
    fi
    if [ -x /usr/lib/dsnakesos/family ]; then
        admin() { echo snake-disk-42 | sudo -S -p '' "$@"; }
        admin useradd -m kid
        kid() { admin runuser -u kid -- "$@"; }
        is "a child can use Firefox" kid test -x /usr/bin/firefox
        is "a child can get limits" admin /usr/lib/dsnakesos/family set kid '{"school":60,"weekend":60,"from":7,"until":20,"block":["web"]}'
        is "Firefox is closed for the child" bash -c '! echo snake-disk-42 | sudo -S -p "" runuser -u kid -- test -x /usr/bin/firefox'
        is "and still open for you" test -x /usr/bin/firefox
        is "the clock for screen time runs" systemctl is-active dsnakesos-family.timer
        is "an administrator can't be limited" bash -c '! echo snake-disk-42 | sudo -S -p "" /usr/lib/dsnakesos/family set "$USER" "{}"'
        is "the limits can go off" admin /usr/lib/dsnakesos/family off kid
        is "Firefox is open for the child again" kid test -x /usr/bin/firefox
        is "the clock for screen time stopped" bash -c '! systemctl is-active dsnakesos-family.timer'
    fi
    if command -v dsnakes-browse > /dev/null; then
        setsid dsnakes-browse > /dev/null 2>&1 &
        sleep 20
        is "DSnakes Browse runs" pgrep -f /opt/dsnakes-browse
    else echo "note: this image has no DSnakes Browse"; fi
} 2>&1 | curl -s --data-binary @- "$host/report/again"
