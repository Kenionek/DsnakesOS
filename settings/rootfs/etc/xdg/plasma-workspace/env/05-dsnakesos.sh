# DsnakesOS defaults. Earlier entries win, so ours beat both /etc/xdg and the
# CachyOS set (10-cachyos-kde-settings.sh appends its own). A user's own
# ~/.config always beats all of them, so every default here can be changed.
case ":${XDG_CONFIG_DIRS:-/etc/xdg}:" in
    *:/usr/share/dsnakesos/xdg:*) ;;
    *) export XDG_CONFIG_DIRS="/usr/share/dsnakesos/xdg:${XDG_CONFIG_DIRS:-/etc/xdg}" ;;
esac
