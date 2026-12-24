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
$(for repo in core extra multilib; do echo "[$repo]"; echo "Server = https://archive.archlinux.org/repos/$day/$repo/os/x86_64"; done)
CONF
    before="$(pacman -Q | sort)"
    # CachyOS's own packages can't go back, so some of them miss the version they
    # ask for until the update. The second try allows that.
    : > /tmp/older.log
    for loose in "" -dd -dd; do
        echo "== set back $loose" >> /tmp/older.log
        # shellcheck disable=SC2086
        admin pacman --config /tmp/older.conf -Syyuu $loose --noconfirm >> /tmp/older.log 2>&1 && break
        sleep 5
    done
    admin pacman --config /tmp/older.conf -S --noconfirm linux >> /tmp/older.log 2>&1
    changed="$(comm -13 <(echo "$before") <(pacman -Q | sort) | wc -l)"
    echo "set back: $changed packages"; pacman -Q linux
    if [ "$changed" -ge 100 ] && pacman -Q linux > /dev/null; then echo "ok   an old system"; else echo "BAD  an old system"; fi
    grep -nE "^==|error|conflict|breaks|exists in filesystem|required by" /tmp/older.log | head -n 60
} 2>&1 | curl -s --data-binary @- "$host/report/older"
# The update takes longer than the screen lock waits, and the test must see it
kwriteconfig6 --file kscreenlockerrc --group Daemon --key Autolock false
kwriteconfig6 --file powerdevilrc --group AC --group Display --key TurnOffDisplayWhenIdle false
kwriteconfig6 --file powerdevilrc --group AC --group SuspendAndShutdown --key AutoSuspendAction 0
sync
admin systemctl poweroff
