#!/bin/bash
# Typed on a text screen when the desktop stays black: what went wrong.
{
    systemctl --failed --no-pager
    pacman -Q linux linux-cachyos mesa kwin plasma-login-manager sddm 2>&1
    uname -r
    echo snake-disk-42 | sudo -S -p '' journalctl -b --no-pager -p warning | tail -n 200
} 2>&1 | curl -s --data-binary @- http://10.0.2.2:8000/report/why
