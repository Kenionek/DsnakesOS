#!/bin/bash
# Runs on the USB desktop: opens the installer and sends its log to the test.
host=http://10.0.2.2:8000
send() { curl -s -o /dev/null --data-binary @- "$host/report/$1"; }
if [ ! -e /usr/bin/dsnakesos-repair-installer ]; then  # images from before 23/12/2026
    curl -s "$host/repair" | sudo install -m 755 /dev/stdin /usr/bin/dsnakesos-repair-installer
    sudo sed -i 's/{ *sudo dsnakesos-prepare/{ sudo dsnakesos-prepare/; s/sudo dsnakesos-prepare-installer/sudo dsnakesos-repair-installer \&\& &/' /usr/local/bin/calamares-online.sh
fi
setsid dsnakesos-install > /dev/null 2>&1 &
echo ok | send live-started
for _ in $(seq 100); do pgrep -x calamares > /dev/null && break; sleep 1; done
sleep 5
if ! pgrep -x calamares > /dev/null; then
    {   # its window closes with the reason in it, so ask again and listen
        command -v dbus-launch pkexec calamares
        timeout 15 pkexec-wrapper calamares -D6 2>&1 | tail -n 60
        echo "--- crashes"; coredumpctl --no-pager 2>&1 | tail -n 5
        sudo journalctl -b --no-pager -n 60 -g 'calamares|pkexec|polkit|dsnakesos'
    } 2>&1 | send installer-problem
fi
while sleep 5; do
    for log in /home/liveuser/.cache/calamares/session.log /root/.cache/calamares/session.log; do
        if sudo test -s "$log"; then sudo tail -n 1500 "$log" | send installer-log; break; fi
    done
done
