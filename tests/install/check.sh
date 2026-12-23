#!/bin/bash
# Runs on the freshly installed desktop, as the new user.
host=http://10.0.2.2:8000
export LC_ALL=C.UTF-8
send() { curl -s --data-binary @- "$host/report/$1"; }
is() { local what="$1"; shift; if "$@" > /dev/null 2>&1; then echo "ok   $what"; else echo "BAD  $what"; fi; }
gone() { ! "$@"; }
admin() { echo snake-disk-42 | sudo -S -p '' "$@"; }
{
    # shellcheck disable=SC2016
    is "it calls itself DsnakesOS" bash -c '. /etc/os-release; [[ $NAME == DsnakesOS ]]'
    is "our package is installed" pacman -Q dsnakesos-settings
    is "the USB package is not" gone pacman -Q dsnakesos-live
    is "our Start menu is on the taskbar" grep -q com.dsnakes.start "$HOME/.config/plasma-org.kde.plasma.desktop-appletsrc"
    is "Windows programs can run" command -v wine
    is ".exe opens with ours" bash -c 'xdg-mime query default application/x-msdownload | grep -q dsnakes || xdg-mime query default application/vnd.microsoft.portable-executable | grep -q dsnakes'
    for app in firefox plasma-discover flatpak gwenview kcalc kolourpaint okular spectacle dsnakesos-hello dsnakesos-control; do is "$app is there" command -v "$app"; done
    is "links open in Firefox for now" bash -c '[ "$(xdg-settings get default-web-browser)" = firefox.desktop ]'
    is "it can be an administrator" admin true
    is "the firewall is on" admin systemctl is-active ufw
    is "no CachyOS welcome window" gone test -e "$HOME/.config/autostart/cachyos-hello.desktop"
    is "DSnakes picture for the user" test -s "$HOME/.face.icon"
    # shellcheck disable=SC2016
    is "24-hour clock" bash -c '[[ "$(date +%X)" != *[AP]M* ]]'
    # Every button in Settings must have its page; by file, as some aren't in kcmshell6 --list
    for page in $(grep -oE '"kcm_[a-zA-Z_-]+"' /usr/share/dsnakesos/control/pages.json | tr -d '"' | sort -u); do
        compgen -G "/usr/lib/qt6/plugins/plasma/kcms/*/$page.so" > /dev/null || compgen -G "/usr/lib/qt6/plugins/plasma/kcms/$page.so" > /dev/null || echo "BAD  no settings page $page"
    done
    echo; echo "failed services:"; systemctl --failed --no-legend --plain; systemctl --user --failed --no-legend --plain
    echo; uname -r; free -h | head -2; df -h / | tail -1; systemd-analyze | head -1
} 2>&1 | send system
{
    if admin pacman -Syu --noconfirm > /tmp/update.log 2>&1; then echo "ok   pacman -Syu"; else echo "BAD  pacman -Syu"; fi
    tail -n 25 /tmp/update.log
} | send update
export DSNAKES_API=$host/api DSNAKES_SOCIAL_API=$host/api
# Also for what runs in the background after the next start: the real server
# would refuse this made-up sign-in, and then the PC rightly forgets it.
mkdir -p ~/.config/environment.d
printf 'DSNAKES_API=%s\nDSNAKES_SOCIAL_API=%s\n' "$DSNAKES_API" "$DSNAKES_SOCIAL_API" > ~/.config/environment.d/90-test.conf
timeout 120 dsnakesos-account
{
    is "signed in" bash -c '[ "$(dsnakesos-account status)" = "signed in" ]'
    is "level from the account" grep -q '"level": 7' "$HOME/.cache/dsnakesos/profile.json"
    is "the session is in the password store" bash -c 'secret-tool lookup service dsnakes-network kind refresh-token | grep -q refresh'
} | send account
