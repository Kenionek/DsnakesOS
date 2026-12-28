#!/bin/bash
# Runs on the freshly installed desktop, as the new user. "look" is
# only the look at the system, "update" everything after that.
host=http://10.0.2.2:8000
export LC_ALL=C.UTF-8
send() { curl -s --data-binary @- "$host/report/$1"; }
is() { local what="$1"; shift; if "$@" > /dev/null 2>&1; then echo "ok   $what"; else echo "BAD  $what"; fi; }
gone() { ! "$@"; }
admin() { echo snake-disk-42 | sudo -S -p '' "$@"; }
[ "${1:-}" = update ] ||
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
    is "a dead download is not waited for" gone grep -q "^DisableDownloadTimeout" /etc/pacman.conf
    is "the firewall is on" admin systemctl is-active ufw
    is "no CachyOS welcome window" gone test -e "$HOME/.config/autostart/cachyos-hello.desktop"
    is "DSnakes picture for the user" test -s "$HOME/.face.icon"
    is "our windows open every time" bash -c 'for n in $(seq 20); do for page in look home; do
        DSNAKESOS_OPEN_ONLY=1 LC_ALL=pl_PL.UTF-8 timeout 25 dsnakesos-hello "$page" > /tmp/window.log 2>&1 || exit 1; done; done'
    grep -A12 "most recent call" /tmp/window.log
    ffmpeg -v error -y -f lavfi -i "color=c=white:s=700x120,drawtext=text='Snakes read this':fontsize=40:x=30:y=40" -frames:v 1 /tmp/words.png
    is "quick settings know this PC" bash -c 'dsnakesos-quick state | grep -q "\"cable\": true"'
    is "our window frames" test -e /usr/lib/qt6/plugins/org.kde.kdecoration3/org.kde.kwin.aurorae.v2.so
    is "picture on the sign-in screen" test -s "/var/lib/AccountsService/icons/$USER"
    is "colours of the sign-in screen" admin test -s /var/lib/plasmalogin/.config/kdeglobals
    is "it reads words in a picture" dsnakesos-text /tmp/words.png
    is "and copies them" bash -c 'busctl --user call org.kde.klipper /klipper org.kde.klipper.klipper getClipboardContents | grep -q "Snakes read this"'
    for one in tasks stream watch games friends music family backup phone update timer report instead webapps "share /usr/share/dsnakesos/control/diamond.png" "convert /usr/share/dsnakesos/control/diamond.png"; do
        # shellcheck disable=SC2086
        is "it opens: ${one%% *}" env DSNAKESOS_OPEN_ONLY=1 timeout 25 dsnakesos-$one
    done
    # shellcheck disable=SC2016
    is "it can copy files as a service" python3 - <<'PY'
import importlib.machinery, importlib.util, os, time
loader = importlib.machinery.SourceFileLoader("backup", "/usr/bin/dsnakesos-backup")
backup = importlib.util.module_from_spec(importlib.util.spec_from_loader("backup", loader))
loader.exec_module(backup)
os.makedirs("/var/tmp/disk", exist_ok=True)
open(os.path.expanduser("~/backup-me.txt"), "w").write("hello")
assert backup.begin("copy", "/var/tmp/disk")
for _ in range(30):
    time.sleep(1)
    if backup.load(backup.STATE).get("state") == "done":
        break
assert os.path.exists(f"/var/tmp/disk/{backup.FOLDER}/{backup.mine()}/Files/backup-me.txt")
PY
    # DSnakes Live without its window: a picture with sound, made into H.264
    is "it can make a stream" python3 - <<'PY'
import json, os, struct, subprocess, time
r, w = os.pipe()
engine = subprocess.Popen(["/usr/lib/dsnakesos/stream-engine", str(w)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, pass_fds=[w], text=True, env={**os.environ, "DSNAKES_LIVE_TEST": "1"})
os.close(w)
film = "/var/tmp/dsnakes-live.mp4"
for order in ({"do": "scene", "items": [{"name": "screen", "x": 0, "y": 0, "w": 1}, {"name": "camera", "x": 0.7, "y": 0.6, "w": 0.2}]}, {"do": "test", "name": "screen"},
              {"do": "camera", "name": "camera", "device": "", "shape": "circle"}, {"do": "sound", "name": "mic", "on": True}, {"do": "record", "path": film}):
    engine.stdin.write(json.dumps(order) + "\n")
engine.stdin.flush()
with os.fdopen(r, "rb") as frames:
    for _ in range(90):
        assert frames.read(struct.unpack(">I", frames.read(4))[0])[:2] == b"\xff\xd8"
engine.stdin.close()
engine.wait(10)
assert os.path.getsize(film) > 20000, "the recording"
PY
    for part in x264enc flvmux mp4mux shapewipe webrtcdsp rtmp2sink v4l2src pipewiresrc pulsesrc voaacenc avenc_aac fdkaacenc; do gst-inspect-1.0 "$part" > /dev/null 2>&1 && echo "stream part: $part" || echo "stream part missing: $part"; done
    is "it can connect a phone" command -v kdeconnect-cli
    is "24-hour clock" bash -c '[[ "$(date +%X)" != *[AP]M* ]]'
    # Every button in Settings must have its page; by file, as some aren't in kcmshell6 --list
    for page in $(grep -oE '"kcm_[a-zA-Z_-]+"' /usr/share/dsnakesos/control/pages.json | tr -d '"' | sort -u); do
        compgen -G "/usr/lib/qt6/plugins/plasma/kcms/*/$page.so" > /dev/null || compgen -G "/usr/lib/qt6/plugins/plasma/kcms/$page.so" > /dev/null || [ "$page/$(compgen -G '/usr/lib/qt6/plugins/plasma/kcms/*/kcm_kwin_taskswitching.so' | wc -l)" = kcm_kwintabbox/1 ] || echo "BAD  no settings page $page"
    done
    echo; echo "failed services:"; systemctl --failed --no-legend --plain; systemctl --user --failed --no-legend --plain
    echo; uname -r; free -h | head -2; df -h / | tail -1; systemd-analyze | head -1
} 2>&1 | send system
[ "${1:-}" != look ] || exit 0
{
    pacman -Q dsnakesos-settings dsnakes-browse
    # An image that knows the real source uses the test's one from here on
    awk '/^\[/ { skip = ($0 ~ /^\[dsnakesos\]/) } !skip' /etc/pacman.conf > /tmp/pacman.conf && admin cp /tmp/pacman.conf /etc/pacman.conf
    curl -s "$host/source/get-updates.sh" > /tmp/get-updates.sh
    is "a PC from before our update source can add it" admin bash /tmp/get-updates.sh --yes
    echo; echo "who else tells about updates:"; ls ~/.config/autostart 2>/dev/null; grep -lE 'arch-update|cachy-update|discover' /etc/xdg/autostart/* | xargs -r grep -H Hidden
    pgrep -af 'arch-update|cachy-update|DiscoverNotifier' | cut -c1-120
} | send source
# The Update window; the test clicks the button and types the password
setsid dsnakesos-update > /tmp/window.log 2>&1 &
for _ in $(seq 3300); do
    grep -qE '^(done|failed)' /run/dsnakesos-update/state 2>/dev/null && break
    sleep 1
done
sleep 12  # the test takes a picture of the result
{
    echo "state: $(cat /run/dsnakesos-update/state)"
    is "the Update button updates the PC" grep -q '^done' /run/dsnakesos-update/state
    is "it didn't skip ours" gone grep -q no-dsnakes /run/dsnakesos-update/state
    is "it got the newer DsnakesOS" bash -c 'pacman -Q dsnakesos-settings | grep -q -- -999999999999'
    is "it got the newer DSnakes Browse" bash -c 'pacman -Q dsnakes-browse | grep -q -- -99'
    is "nothing is left to update" bash -c '[ "$(checkupdates 2>/dev/null | wc -l)" -lt 5 ]'
    cat /tmp/window.log; grep -c "^NEW " /var/log/dsnakesos-update.log; grep -E "^(error|warning)|==> (ERROR|WARNING)|pacnew" /var/log/dsnakesos-update.log | sort | uniq -c | head -20; tail -n 30 /var/log/dsnakesos-update.log
} | send update
pkill -f /usr/bin/dsnakesos-update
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
