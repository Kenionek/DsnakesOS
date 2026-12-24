#!/bin/bash
# Sets this installed PC back to about five weeks ago, with Arch's archive, and
# adds an older kernel. So the update that follows is a big one.
host=http://10.0.2.2:8000
admin() { echo snake-disk-42 | sudo -S -p '' "$@"; }
day="$(date -d '35 days ago' +%Y/%m/%d)"
{
    echo "back to $day"
    cat > /tmp/older.conf <<CONF
[options]
HoldPkg = pacman glibc
Architecture = auto
SigLevel = Required DatabaseOptional
ParallelDownloads = 8
$(for repo in core extra multilib; do printf '[%s]\nServer = https://archive.archlinux.org/repos/%s/$repo/os/$arch\n' "$repo" "$day"; done)
CONF
    before="$(pacman -Q | sort)"
    for _ in 1 2 3; do admin pacman --config /tmp/older.conf -Syyuu --noconfirm > /tmp/older.log 2>&1 && break; sleep 10; done
    admin pacman --config /tmp/older.conf -S --noconfirm linux >> /tmp/older.log 2>&1
    changed="$(comm -13 <(echo "$before") <(pacman -Q | sort) | wc -l)"
    echo "set back: $changed packages"; pacman -Q linux
    if [ "$changed" -ge 100 ] && pacman -Q linux > /dev/null; then echo "ok   an old system"; else echo "BAD  an old system"; tail -n 40 /tmp/older.log; fi
} 2>&1 | curl -s --data-binary @- "$host/report/older"
