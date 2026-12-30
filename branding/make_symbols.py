#!/usr/bin/env python3
"""Line icons in the style of DSnakes Browse: thin round lines on a 16 px grid,
with the diamond of the logo in them. They take the colour of the text.
    make_symbols.py"""
from make_themes import ROOT


def gem(x, y, r=1.5):
    w = r * .85
    return f'<path fill="currentColor" stroke="none" d="M{x} {y - r:g}l{w:g} {r:g}-{w:g} {r:g}-{w:g}-{r:g}z"/>'


def line(d):
    return f'<path d="{d}"/>'


RING = line("M8 2a6 6 0 1 0 0 12A6 6 0 0 0 8 2z")
SLASH = line("M2.5 2.5l11 11")
SPEAKER = line("M2 6.2h2.300L7.5 3.300v9.400L4.3 9.800H2z")
MICROPHONE = line("M8 1.800a2.1 2.1 0 0 0-2.1 2.100v3.300a2.1 2.1 0 0 0 4.2 0V3.900A2.1 2.1 0 0 0 8 1.800zM3.6 7.200a4.4 4.4 0 0 0 8.8 0M8 11.600v2.6")
BATTERY = line("M1.5 5h11v6h-11zM14.5 7v2")
SYMBOLS = {
    "wifi": line("M1.5 6.200a9.3 9.3 0 0 1 13 0M4 8.900a5.7 5.7 0 0 1 8 0") + gem(8, 12, 1.9),
    **{f"wifi-{n}": "".join(line(d) if n > i else line(d).replace("<path", '<path opacity=".35"')
                            for i, d in ((2, "M1.5 6.2a9.3 9.3 0 0 1 13 0"), (1, "M4 8.9a5.7 5.7 0 0 1 8 0"))) + gem(8, 12, 1.9) for n in (1, 2)},
    "wifi-off": line("M1.5 6.200a9.3 9.3 0 0 1 3.3-2.100M7.7 3.500a9.3 9.3 0 0 1 6.8 2.700M4 8.900a5.7 5.7 0 0 1 3-1.6") + SLASH + gem(8, 12.3, 1.6),
    "cable": line("M2 3h12v8H2zM5.5 13.800h5M8 11v2.8") + gem(8, 7, 1.9),
    "cable-off": line("M5.5 3H14v8M10.5 11H2V3M5.5 13.800h5M8 11v2.8") + SLASH,
    "bluetooth": line("M4.3 5l7.4 6L8 14V2l3.7 3-7.4 6") + gem(2.7, 8, 1.2) + gem(13.3, 8, 1.2),
    "quiet": line("M5.5 3.300A4 4 0 0 1 12 6.500V9l.7 1.300M10.5 11.500H2.800L4 9V6.500c0-.5.1-.9.2-1.300M6.7 13.800h2.6") + SLASH,
    "game": line("M4.7 4h6.600a3.2 3.2 0 0 1 3.1 2.500l.7 3.600a2 2 0 0 1-3.5 1.700L10.3 10H5.700l-1.3 1.800a2 2 0 0 1-3.5-1.700l.7-3.600A3.2 3.2 0 0 1 4.7 4zM5.2 5.700v2.600M3.9 7h2.6") + gem(10.8, 7, 1.5),
    "night": line("M13.6 9.700A6 6 0 1 1 6.5 2.300a4.8 4.8 0 0 0 7.1 7.400z") + gem(12.2, 4, 1.7),
    "light": line("M8 1.300v1.200M8 13.500v1.200M1.3 8h1.200M13.5 8h1.200M3.3 3.300l.8.8M11.9 11.900l.8.8M3.3 12.700l.8-.8M11.9 4.100l.8-.8M8 4.800A3.2 3.2 0 1 0 8 11.2 3.2 3.2 0 0 0 8 4.800z") + gem(8, 8, 1.5),
    "saver": line("M3 13.500c.5-3 2.3-5.3 5.2-6.700M4 10.800C2.8 6 6 2.7 13.7 2.500c.2 7.2-3.2 10.5-8.2 9.2") + gem(9.7, 6, 1.3),
    "microphone": MICROPHONE + gem(8, 5.3, 1.1),
    "microphone-off": MICROPHONE + SLASH,
    "volume-off": SPEAKER + line("M10.3 6.200l3.6 3.600M13.9 6.200l-3.6 3.6"),
    "volume-low": SPEAKER + gem(10.3, 8, 1.4),
    "volume-medium": SPEAKER + gem(10.3, 8, 1.4) + line("M11.9 5.200a4.2 4.2 0 0 1 0 5.6"),
    "volume-high": SPEAKER + gem(10.3, 8, 1.4) + line("M11.7 5.600a3.7 3.7 0 0 1 0 4.800M13.4 3.700a6.4 6.4 0 0 1 0 8.6"),
    "brightness": line("M8 1.300v1.500M8 13.200v1.500M1.3 8h1.500M13.2 8h1.500M3.3 3.300l1 1M11.7 11.700l1 1M3.3 12.700l1-1M11.7 4.300l1-1") + gem(8, 8, 3.5),
    "screenshot": line("M2 5V2h3M11 2h3v3M14 11v3h-3M5 14H2v-3") + gem(8, 8, 2.7),
    "text": line("M2 4.700V2.500h9v2.200M6.5 2.500v11M4.7 13.500h3.6") + gem(12.4, 11.5, 2),
    "lock": line("M3 7h10v7H3zM5 7V4.900a3 3 0 0 1 6 0V7") + gem(8, 10.5, 1.7),
    "settings": line("M2 4.200h5.600M12 4.200h2M2 11.800h2M8.4 11.800H14") + gem(9.8, 4.2, 2.1) + gem(6.2, 11.8, 2.1),
    "music": line("M6 12V3.700l7-1.500v8.3") + gem(4.4, 12, 2) + gem(11.4, 10.5, 2),
    "play": '<path fill="currentColor" d="M5 3l7.5 5L5 13z"/>',
    "pause": line("M5.5 3.500v9M10.5 3.500v9").replace("<path", '<path stroke-width="2.4"'),
    "next": '<path fill="currentColor" d="M3.5 3.500L10 8l-6.5 4.500z"/>' + line("M12.5 3.500v9"),
    "previous": '<path fill="currentColor" d="M12.5 3.500L6 8l6.5 4.500z"/>' + line("M3.5 3.500v9"),
    "home": line("M1.7 7.7 8 2l6.3 5.7M3.3 6.6v7.1h9.4V6.6") + gem(8, 9.9, 2),
    "wallpaper": line("M2 3h12v10H2zM2 11l3.5-3.5 3 3 2-2L14 12") + gem(10.7, 5.9, 1.3),
    "colours": line("M8 2a6 6 0 1 0 0 12c1.3 0 1.6-.9 1-1.8-.6-1 .1-2 1.2-2H12a2 2 0 0 0 2-2.200A6 6 0 0 0 8 2z") + gem(4.9, 7.2, 1.1) + gem(7.5, 4.7, 1.1) + gem(10.7, 5.8, 1.1),
    "update": line("M13.5 7A5.6 5.6 0 0 0 3.4 4.800M2.5 9a5.6 5.6 0 0 0 10.1 2.200M3.2 2v3h3M12.8 14v-3h-3") + gem(8, 8, 1.9),
    "pc": line("M3.5 2h9v12h-9zM6 4.700h4M6 7h4") + gem(8, 10.7, 1.5),
    "close": line("M4 4l8 8M12 4l-8 8"),
    "bell": line("M4 9V6.500a4 4 0 0 1 8 0V9l1.2 2.500H2.800zM6.7 13.800h2.6") + gem(8, 7.3, 1.7),
    "speed": line("M3.3 12.800a6 6 0 1 1 9.4 0M8 9.300l2.9-3.4") + gem(8, 9.6, 1.7),
    "mouse": line("M8 1.800a3.8 3.8 0 0 1 3.8 3.800v4.800a3.8 3.8 0 0 1-7.6 0V5.600A3.8 3.8 0 0 1 8 1.800z") + gem(8, 5.7, 1.7),
    "touchpad": line("M2 3h12v10H2zM2 10h12M8 10v3") + gem(8, 6.5, 1.6),
    "keyboard": line("M1.5 4h13v8h-13zM5 9.500h6M4 6.700h.01M12 6.700h.01") + gem(8, 6.7, 1.2),
    "tablet": line("M4 1.800h8v12.400H4zM7 11.800h2") + gem(8, 6.5, 1.9),
    "pen": line("M10.8 2.200l3 3L5.5 13.5 2 14l.5-3.500zM9 4l3 3") + gem(12.7, 12.3, 1.5),
    "printer": line("M4.5 5.500V2h7v3.500M4.5 11.500H2v-6h12v6h-2.500M4.5 9h7v5h-7z") + gem(4.5, 7.3, .9),
    "window": line("M2 3h12v10H2zM2 5.800h12") + gem(8, 9.5, 1.8),
    "desktops": line("M2 2.500h5V7H2zM9 2.500h5V7H9zM2 9h5v4.500H2z") + gem(11.5, 11.2, 2.3),
    "apps": line("M2.5 2.500h4v4h-4zM9.5 2.500h4v4h-4zM2.5 9.500h4v4h-4z") + gem(11.5, 11.5, 2.5),
    "search": line("M7 2.200a4.8 4.8 0 1 0 0 9.6 4.8 4.8 0 0 0 0-9.600zM10.5 10.500L14 14") + gem(7, 7, 1.8),
    "clock": RING + line("M8 4.700V8l2.3 1.4") + gem(8, 8, 1.1),
    "globe": RING + line("M2 8h12M8 2c-3.7 3.5-3.7 8.5 0 12M8 2c3.7 3.5 3.7 8.5 0 12") + gem(8, 8, 1.7),
    "info": RING + line("M8 7.600v3.4") + gem(8, 5, 1.1),
    "help": RING + line("M6.2 6.300a1.9 1.9 0 1 1 2.7 1.700c-.6.3-.9.6-.9 1.1") + gem(8, 11.2, 1),
    "check": RING + line("M5.2 8.200l2 2 3.7-4.2"),
    "weather": line("M4.8 13a2.9 2.9 0 0 1-.3-5.8 4 4 0 0 1 7.7.8 2.5 2.5 0 0 1-.4 5z") + gem(12.7, 3.5, 1.7),
    "cloud": line("M4.5 12.300a3.2 3.2 0 0 1-.3-6.3 4.2 4.2 0 0 1 8.1.7 2.8 2.8 0 0 1-.4 5.600z") + gem(8, 8.8, 1.7),
    "pointer": line("M3 2l9.5 5-4.2 1.300L6.3 12.500z") + gem(12, 12, 1.7),
    "effects": gem(6.5, 9, 4.2) + gem(12, 4, 2.2) + gem(12.7, 12, 1.5),
    "power": line("M5.2 3.800a5.3 5.3 0 1 0 5.6 0M8 1.800v4.7") + gem(8, 9.3, 1.3),
    "person": line("M8 2a2.9 2.9 0 1 0 0 5.800A2.9 2.9 0 0 0 8 2zM2.8 14a5.2 5.2 0 0 1 10.4 0") + gem(8, 12.5, 1.4),
    "people": line("M5.8 3a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5zM1.5 13.500a4.3 4.3 0 0 1 8.6 0M10.8 3.300a2.4 2.4 0 0 1 0 4.500M12.2 9.800a4.3 4.3 0 0 1 2.3 3.7") + gem(5.8, 12.3, 1.2),
    "undo": line("M5.5 2.500l-3 3 3 3M2.5 5.500h6.700a4 4 0 0 1 0 8H5") + gem(8.7, 9.5, 1.4),
    "redo": line("M10.5 2.500l3 3-3 3M13.5 5.500H6.800a4 4 0 0 0 0 8H11") + gem(7.3, 9.5, 1.4),
    "store": line("M3 5.500h10l.8 8.500H2.200zM5.5 7.300V4.500a2.5 2.5 0 0 1 5 0v2.8") + gem(8, 10.8, 1.5),
    "shield": line("M8 1.800l5.5 2v4c0 3.2-2.3 5.5-5.5 6.5-3.2-1-5.5-3.3-5.5-6.500v-4z") + gem(8, 7.8, 2.2),
    "key": line("M5 7.200a2.9 2.9 0 1 0 0 5.8 2.9 2.9 0 0 0 0-5.800zM7.2 8.200l6.3-5.700M11 4.800l1.8 2") + gem(5, 10.1, 1.1),
    "download": line("M8 2v7.500M5 6.700l3 3 3-3M2.5 11v2.700h11V11") + gem(12.7, 3.7, 1.4),
    "folder": line("M1.8 12.800V3.500h4.500l1.5 2h6.400v7.300z") + gem(8, 9.2, 1.7),
    "file": line("M3.5 1.800h6l3 3v9.400h-9zM9.3 2v3h3") + gem(8, 9.5, 1.9),
    "list": line("M3.5 1.800h9v12.400h-9zM6 4.800h4M6 7.300h4") + gem(8, 10.9, 1.4),
    "plus": line("M8 2.500v11M2.5 8h3.200M10.3 8h3.200") + gem(8, 8, 1.9),
    "pin": line("M5 2h6M6 2v4.500L4 9.500h8L10 6.500V2M8 9.500V14") + gem(8, 6.4, 1.3),
    "note": line("M2.5 2.500h11V9.500l-4 4h-7zM13.5 9.500h-4v4M5 5.500h6") + gem(5.9, 8.8, 1.6),
    "record": RING + gem(8, 8, 3),
    "stop": line("M3.5 3.500h9v9h-9z") + gem(8, 8, 1.9),
    "trash": line("M2.5 4.200h11M6 4V2.200h4V4M3.8 4.200l.7 9.800h7l.7-9.8") + gem(8, 9, 1.8),
    "disk": line("M2 9.300L4 3h8l2 6.300V13H2zM2 9.300h12") + gem(11.2, 11.2, 1),
    "box": line("M2 4.800L8 2l6 2.800v6.400L8 14l-6-2.800zM2 4.800l6 2.8 6-2.800M8 7.600V14") + gem(11, 9, 1.2),
    "warning": line("M8 2l6.5 11.500h-13zM8 6.200v2.6") + gem(8, 11.2, 1.1),
    "chip": line("M4 4h8v8H4zM6 1.800V4M10 1.800V4M6 12v2.200M10 12v2.200M1.8 6H4M1.8 10H4M12 6h2.200M12 10h2.2") + gem(8, 8, 2.1),
    "server": line("M2.5 2.500h11V7h-11zM2.5 9h11v4.500h-11zM8.5 4.700H11M8.5 11.200H11") + gem(5.3, 4.7, 1.2) + gem(5.3, 11.2, 1.2),
    "access": gem(8, 3, 1.8) + line("M3 6.300l5 1 5-1M8 7.300v2.500M5.5 14.200L8 9.800l2.5 4.4"),
    "terminal": line("M2 3h12v10H2zM4.5 6l2 2-2 2") + gem(10, 9.8, 1.3),
    "usb": line("M5.5 6V2h5v4M4 6h8v5a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3z") + gem(8, 9.8, 1.7),
    "heat": line("M6.2 9V3.800a1.8 1.8 0 0 1 3.6 0V9a3 3 0 1 1-3.6 0z") + gem(8, 11.4, 1.5),
    "pie": line("M7.3 2.700a5.8 5.8 0 1 0 6 6h-6z") + gem(11.3, 4.7, 2.2),
    "unlock": line("M3 7h10v7H3zM5 7V4.900a3 3 0 0 1 5.8-1") + gem(8, 10.5, 1.7),
    "call": line("M3.2 2.500h2.600l1.2 3-1.7 1.300a8 8 0 0 0 3.9 3.900l1.3-1.7 3 1.200v2.600a1.2 1.2 0 0 1-1.3 1.200A11.2 11.2 0 0 1 2 3.800a1.2 1.2 0 0 1 1.2-1.300z") + gem(11.7, 4.3, 1.7),
    "bug": line("M8 5a3.2 3.2 0 0 1 3.2 3.200v2a3.2 3.2 0 0 1-6.4 0v-2A3.2 3.2 0 0 1 8 5zM6 5L4.8 3M10 5l1.2-2M4.8 9H2M14 9h-2.800M5 12l-2 1.500M11 12l2 1.5") + gem(8, 9, 1.6),
    "camera": line("M2 4.500h2.800L6 2.800h4l1.2 1.700H14V13H2zM8 6a2.7 2.7 0 1 0 0 5.400A2.7 2.7 0 0 0 8 6z") + gem(8, 8.7, 1.2),
    "chat": line("M2 3.200h12v7.600H7.600l-3.2 2.700v-2.700H2z") + gem(5.2, 7, 1.2) + gem(8, 7, 1.2) + gem(10.8, 7, 1.2),
    "poll": line("M2 13.800h12M4 11V8M8 11V3.500M12 11V7") + gem(12, 3.8, 1.5),
    "goal": RING + line("M8 4.500a3.5 3.5 0 1 0 0 7 3.5 3.5 0 0 0 0-7z") + gem(8, 8, 1.6),
    "countdown": line("M4 2h8M4 14h8M5 2v2.500L8 8l3-3.500V2M5 14v-2.500L8 8l3 3.500V14") + gem(8, 11.9, 1.2),
    "learn": line("M8 3L1.5 6.2 8 9.400l6.5-3.200zM4 7.700v3.500c1.2 1.1 2.6 1.6 4 1.600s2.8-.5 4-1.600V7.7") + gem(8, 6.2, 1.2),
    "book": line("M8 4C6.5 2.8 4.5 2.5 2 2.500v10c2.5 0 4.5.3 6 1.5 1.5-1.2 3.5-1.5 6-1.500v-10c-2.5 0-4.5.3-6 1.500zM8 4v10") + gem(11, 7.4, 1.3),
    "battery-charging": BATTERY + '<path fill="currentColor" stroke="none" d="M7.9 5.900L4.7 8.500h2.100l-.7 1.7 3.2-2.600H7.200z"/>',
    **{f"battery-{n}": BATTERY + (f'<path fill="currentColor" stroke="none" d="M3 6.500h{2 * n}v3H3z"/>' if n else "") for n in range(5)}}


def taskbar():
    """The names the taskbar asks for: the same drawings, so it matches the quick settings."""
    names = {}
    for level in range(0, 101, 5):
        wifi = "wifi-1" if level < 40 else "wifi-2" if level < 75 else "wifi"
        for name in (f"network-wireless-{level:02}", f"network-wireless-connected-{level:02}"):
            names |= {name: wifi, f"{name}-locked": wifi}
        if level % 10 == 0:
            names |= {f"battery-{level:03}": f"battery-{round(level / 25)}", f"battery-{level:03}-charging": "battery-charging"}
    names |= {f"network-wireless-signal-{n}": w for n, w in (("none", "wifi-1"), ("weak", "wifi-1"), ("ok", "wifi-2"), ("good", "wifi"), ("excellent", "wifi"))}
    names |= {"network-wireless": "wifi", "network-wireless-connected": "wifi", "network-wireless-available": "wifi-1", "network-wireless-disconnected": "wifi-off", "network-wireless-off": "wifi-off",
              "network-wired": "cable", "network-wired-activated": "cable", "network-wired-available": "cable", "network-wired-unavailable": "cable-off", "network-wired-disconnected": "cable-off",
              "network-bluetooth": "bluetooth", "network-bluetooth-activated": "bluetooth", "bluetooth-active": "bluetooth", "notifications-disabled": "quiet", "notification-disabled": "quiet",
              "audio-volume-muted": "volume-off", "audio-volume-low": "volume-low", "audio-volume-medium": "volume-medium", "audio-volume-high": "volume-high",
              "microphone-sensitivity-muted": "microphone-off", "microphone-sensitivity-high": "microphone", "microphone-sensitivity-medium": "microphone", "microphone-sensitivity-low": "microphone",
              "brightness-high": "brightness", "brightness-low": "brightness", "video-display-brightness": "brightness", "redshift-status-on": "night", "redshift-status-off": "light"}
    out = ROOT / "icons/dsnakes/status/scalable"
    out.mkdir(parents=True, exist_ok=True)
    for name, symbol in names.items():
        for link in (out / f"{name}.svg", out / f"{name}-symbolic.svg"):
            link.unlink(missing_ok=True)
            link.symlink_to(f"../../../hicolor/scalable/actions/dsnakes-sym-{symbol}.svg")


def main():
    out = ROOT / "icons/hicolor/scalable/actions"
    out.mkdir(parents=True, exist_ok=True)
    for name, body in SYMBOLS.items():
        (out / f"dsnakes-sym-{name}.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16"><style id="current-color-scheme" type="text/css">.ColorScheme-Text { color:#eceeed; }</style>'
            f'<g class="ColorScheme-Text" color="#eceeed" fill="none" stroke="currentColor" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>\n')
    taskbar()


if __name__ == "__main__":
    main()
