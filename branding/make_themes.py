#!/usr/bin/env python3
"""The DSnakes themes: colour schemes and the Plasma "global themes" that
bring colours, glass, icons and wallpaper together. The ribbon colours are
shared with the wallpapers (make-assets.py) and live wallpaper (make-motion.py)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent / "settings/rootfs/usr/share"
RIBBONS = {  # ground, then the ribbons from back to front
    "green": ((7, 12, 10), ((10, 74, 44), (18, 120, 66), (46, 170, 88), (96, 214, 124), (178, 246, 190))),
    "neon": ((11, 6, 20), ((58, 12, 112), (112, 22, 178), (205, 38, 190), (64, 196, 240), (206, 240, 255))),
    "ocean": ((5, 13, 15), ((6, 62, 70), (10, 110, 114), (30, 172, 162), (110, 230, 210), (204, 255, 246))),
    "ice": ((7, 11, 18), ((14, 44, 88), (22, 84, 146), (58, 146, 204), (132, 214, 242), (228, 250, 255))),
    "light": ((236, 243, 238), ((206, 232, 213), (176, 220, 189), (140, 206, 160), (104, 190, 130), (255, 255, 255)))}
# id: colour scheme, name, glass, ribbons, wallpaper, accent, (window, view, button, ground)
THEMES = {
    "neon": ("DsnakesOSNeon", "DSnakes Gaming", "dsnakes-glass-neon", "DsnakesOS-Neon", (199, 91, 255), ((21, 15, 33), (15, 10, 24), (42, 31, 62))),
    "ocean": ("DsnakesOSOcean", "DSnakes Social", "dsnakes-glass-ocean", "DsnakesOS-Ocean", (45, 201, 182), ((17, 28, 30), (12, 21, 23), (32, 48, 51))),
    "diamond": ("DsnakesOSDiamond", "DSnakes Diamond", "dsnakes-glass-diamond", "DsnakesOS-Diamond", (92, 194, 240), ((17, 23, 33), (12, 17, 25), (33, 44, 60))),
    "light": ("DsnakesOSLight", "DSnakes Light", "dsnakes-glass-light", "DsnakesOS-Light", (56, 142, 60), ((243, 246, 243), (255, 255, 255), (255, 255, 255)))}


def rgb(c):
    return ",".join(str(max(0, min(255, round(v)))) for v in c)


def scheme(ident, name, accent, grounds):
    window, view, button = grounds
    light = sum(window) > 380
    text = (18, 22, 15) if light else (238, 239, 243)
    dim = (86, 95, 86) if light else (164, 168, 178)
    shift = lambda c, n: tuple(v + (-n if light else n) for v in c)  # noqa: E731
    link = tuple(v * .82 for v in accent) if light else tuple(v + (255 - v) * .35 for v in accent)
    on = (255, 255, 255) if light else (12, 10, 18)
    sets = {"Button": (button, shift(button, 10)), "Complementary": (shift(window, 0) if light else shift(window, -6), window),
            "Header": (window, shift(window, 8)), "Tooltip": (shift(window, -9) if not light else (255, 255, 255), shift(window, 12)),
            "View": (view, shift(view, 6)), "Window": (window, shift(window, 8))}
    out = (ROOT / "color-schemes/DsnakesOSDark.colors").read_text().split("[Colors:Button]")[0]
    fore = (("ForegroundNormal", text), ("ForegroundInactive", dim), ("ForegroundActive", link), ("ForegroundLink", link),
            ("ForegroundVisited", (110, 90, 160) if light else (190, 180, 230)), ("ForegroundNegative", (192, 40, 36) if light else (239, 108, 100)),
            ("ForegroundNeutral", (160, 98, 0) if light else (236, 179, 84)), ("ForegroundPositive", (30, 120, 50) if light else (102, 204, 112)),
            ("DecorationFocus", accent), ("DecorationHover", accent))
    for key, (normal, alternate) in sets.items():
        out += f"[Colors:{key}]\nBackgroundNormal={rgb(normal)}\nBackgroundAlternate={rgb(alternate)}\n" + "".join(f"{k}={rgb(v)}\n" for k, v in fore) + "\n"
    out += (f"[Colors:Selection]\nBackgroundNormal={rgb(accent)}\nBackgroundAlternate={rgb(v * .8 for v in accent)}\n"
            + "".join(f"{k}={rgb(on)}\n" for k, _ in fore if k.startswith("Fore")) + f"DecorationFocus={rgb(accent)}\nDecorationHover={rgb(accent)}\n\n")
    out += f"[General]\nColorScheme={ident}\nName={name}\nshadeSortColumn=true\n\n[KDE]\ncontrast=4\n\n[WM]\n"
    out += f"activeBackground={rgb(window)}\nactiveBlend={rgb(text)}\nactiveForeground={rgb(text)}\ninactiveBackground={rgb(shift(window, 8))}\ninactiveBlend={rgb(dim)}\ninactiveForeground={rgb(dim)}\n"
    (ROOT / f"color-schemes/{ident}.colors").write_text(out)


def signin():
    """The sign-in screen can't look a colour scheme up: it gets the colours themselves."""
    colours = (ROOT / "color-schemes/DsnakesOSDark.colors").read_text().split("[General]")
    rest = "[" + colours[1].split("[", 1)[1] if "[" in colours[1] else ""
    (ROOT / "dsnakesos/signin/kdeglobals").write_text(colours[0] + "[General]\nColorScheme=DsnakesOSDark\nfont=Inter,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1\n\n"
                                                     "[Icons]\nTheme=dsnakes\n\n" + rest)


def main():
    signin()
    main_theme = ROOT / "plasma/look-and-feel/org.dsnakes.windowsmode"
    defaults = (main_theme / "contents/defaults").read_text()
    for key, (ident, name, glass, wall, accent, grounds) in THEMES.items():
        scheme(ident, name, accent, grounds)
        out = main_theme.parent / f"org.dsnakes.{key}"
        (out / "contents").mkdir(parents=True, exist_ok=True)
        text = defaults.replace("ColorScheme=DsnakesOSDark", f"ColorScheme={ident}").replace("__svg__DsnakesOSDark", f"__svg__{ident}").replace("name=dsnakes-glass\n", f"name={glass}\n").replace("Image=DsnakesOS\n", f"Image={wall}\n")
        if key == "light":
            text = text.replace("Theme=dsnakes\n", "Theme=dsnakes-light\n")
        text = re.sub(r"\n\[ksplashrc\].*?\n\n", "\n", text, flags=re.S)
        (out / "contents/defaults").write_text(text)
        (out / "metadata.json").write_text(json.dumps({"KPlugin": {
            "Authors": [{"Name": "DSnakes Network"}], "Description": "Colours, glass and wallpaper that belong together", "Id": f"org.dsnakes.{key}",
            "License": "GPL-3.0-or-later", "Name": name, "Version": "1.0", "Website": "https://dsnakes.com"}, "KPackageStructure": "Plasma/LookAndFeel"}, indent=4) + "\n")


if __name__ == "__main__":
    main()
