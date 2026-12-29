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
