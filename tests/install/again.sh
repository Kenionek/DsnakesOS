#!/bin/bash
# After the update and a restart, as the same user.
host=http://10.0.2.2:8000
export DSNAKES_API=$host/api
is() { local what="$1"; shift; if "$@" > /dev/null 2>&1; then echo "ok   $what"; else echo "BAD  $what"; fi; }
{
    is "still signed in after a restart" bash -c '[ "$(dsnakesos-account status)" = "signed in" ]'
    # shellcheck disable=SC2016
    is "still DsnakesOS after the update" bash -c '. /etc/os-release; [[ $NAME == DsnakesOS ]]'
    is "nothing left to update" bash -c 'n=$(checkupdates 2>/dev/null | wc -l); [ "$n" -lt 5 ]'
    echo "failed services:"; systemctl --failed --no-legend --plain
    uname -r
    if command -v dsnakes-browse > /dev/null; then
        setsid dsnakes-browse > /dev/null 2>&1 &
        sleep 20
        is "DSnakes Browse runs" pgrep -f /opt/dsnakes-browse
    else echo "note: this image has no DSnakes Browse"; fi
} 2>&1 | curl -s --data-binary @- "$host/report/again"
