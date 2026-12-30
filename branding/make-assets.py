#!/usr/bin/env python3
"""Generates every DsnakesOS picture from the network's own logos in source/.
Needs Pillow and numpy. Run it after changing a logo or colour and commit the result."""
import json
import sys
from pathlib import Path

import numpy as np
from make_themes import RIBBONS
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).parent
SRC = HERE / "source"
ROOT = HERE.parent / "settings/rootfs/usr/share"
LIVE = HERE.parent / "settings/live-rootfs/usr/share/calamares/branding/dsnakesos"
BOOT = HERE / "boot"
DARK = (8, 13, 9)


def logo(name, height):
    im = Image.open(SRC / name).convert("RGBA")
    im = im.crop(im.getbbox())
    return im.resize((round(im.width * height / im.height), height), Image.LANCZOS)


def tile(name, box, size=1024):
    """App icon: the snake, cropped, on a rounded dark tile."""
    im = Image.open(SRC / name).convert("RGBA")
    w, h = im.size
    art = im.crop(tuple(round(v * s) for v, s in zip(box, (w, h, w, h))))
    art = art.resize((round(art.width * size * 0.92 / art.height), round(size * 0.92)), Image.LANCZOS)
    y = np.linspace(0, 1, size)[:, None, None]
    grad = np.broadcast_to(np.array((40, 82, 45)) * (1 - y) + np.array((13, 24, 15)) * y, (size, size, 3))
    out = Image.fromarray(grad.astype("uint8")).convert("RGBA")
    out.alpha_composite(art, (max(0, (size - art.width) // 2), size - art.height)
                        if art.width <= size else (0, size - art.height))
    mask = Image.new("L", (size, size))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), size * 0.235, fill=255)
    out.putalpha(mask)
    return out


def symbol(kind, top, bottom, size=1024):
    """App icon: one plain symbol per app, readable at taskbar size."""
    y = np.linspace(0, 1, size)[:, None, None]
    grad = np.broadcast_to(np.array(top) * (1 - y) + np.array(bottom) * y, (size, size, 3))
    out = Image.fromarray(grad.astype("uint8")).convert("RGBA")
    g = Image.new("L", (size, size))  # drawn on a 0..100 grid
    d = ImageDraw.Draw(g)
    k = size / 100

    def box(*v):
        return [n * k for n in v]

    if kind == "social":
        d.rounded_rectangle(box(18, 22, 82, 66), 14 * k, fill=255)
        d.polygon(box(32, 62, 54, 62, 32, 82), fill=255)
        for x in (36, 50, 64):
            d.ellipse(box(x - 5, 39, x + 5, 49), fill=0)
    elif kind == "games":
        d.rounded_rectangle(box(12, 32, 88, 70), 19 * k, fill=255)
        d.rounded_rectangle(box(23, 47, 45, 54), 2 * k, fill=0)
        d.rounded_rectangle(box(30.5, 39.5, 37.5, 61.5), 2 * k, fill=0)
        d.ellipse(box(58, 50, 67, 59), fill=0)
        d.ellipse(box(69, 41, 78, 50), fill=0)
    elif kind == "news":
        d.rounded_rectangle(box(20, 18, 80, 82), 6 * k, fill=255)
        d.rectangle(box(28, 27, 72, 36), fill=0)
        d.rectangle(box(28, 44, 47, 62), fill=0)
        for y0 in (44, 51, 58):
            d.rectangle(box(53, y0, 72, y0 + 3.5), fill=0)
        for y0 in (67, 73.5):
            d.rectangle(box(28, y0, 72, y0 + 3.5), fill=0)
    elif kind == "search":
        d.ellipse(box(18, 18, 66, 66), fill=255)
        d.ellipse(box(28, 28, 56, 56), fill=0)
        d.line(box(60, 60, 78, 78), fill=255, width=round(12 * k))
        d.ellipse(box(72, 72, 84, 84), fill=255)
    elif kind == "tools":
        for n, x in enumerate((28, 50, 72)):
            d.rounded_rectangle(box(x - 3, 18, x + 3, 82), 3 * k, fill=255)
            cy = (36, 62, 44)[n]
            d.ellipse(box(x - 11, cy - 11, x + 11, cy + 11), fill=255)
            d.ellipse(box(x - 5, cy - 5, x + 5, cy + 5), fill=0)
    elif kind == "music":
        d.ellipse(box(20, 62, 42, 80), fill=255)
        d.ellipse(box(56, 55, 78, 73), fill=255)
        d.rectangle(box(35, 25, 42, 71), fill=255)
        d.rectangle(box(71, 18, 78, 64), fill=255)
        d.polygon(box(35, 25, 78, 16, 78, 30, 35, 39), fill=255)
    elif kind == "window":
        d.rounded_rectangle(box(16, 22, 84, 78), 9 * k, fill=255)
        d.rounded_rectangle(box(23, 38, 77, 71), 4 * k, fill=0)
        for x in (24, 32, 40):
            d.ellipse(box(x, 27.5, x + 5, 32.5), fill=0)
        d.polygon(box(44, 45, 60, 54.5, 44, 64), fill=255)
    elif kind == "settings":
        for n in range(8):
            a = np.pi * n / 4
            ring = [(50 + r * np.cos(a + o), 50 + r * np.sin(a + o)) for r, o in ((26, -0.27), (36, -0.17), (36, 0.17), (26, 0.27))]
            d.polygon([(x * k, y0 * k) for x, y0 in ring], fill=255)
        d.ellipse(box(23, 23, 77, 77), fill=255)
        d.ellipse(box(39, 39, 61, 61), fill=0)
    elif kind == "help":
        d.arc(box(32, 17, 68, 53), 180, 400, fill=255, width=round(10 * k))
        d.line(box(62.5, 43, 50, 56), fill=255, width=round(10 * k))
        d.ellipse(box(27.5 + 4.5, 30, 42, 40), fill=255)
        d.ellipse(box(45, 51, 55, 61), fill=255)
        d.ellipse(box(43.5, 69, 56.5, 82), fill=255)
    elif kind == "timer":
        d.rectangle(box(44, 8, 56, 18), fill=255)
        d.ellipse(box(18, 20, 82, 84), fill=255)
        d.ellipse(box(26, 28, 74, 76), fill=0)
        d.pieslice(box(31, 33, 69, 71), 270, 30, fill=255)
    elif kind == "tasks":  # a pulse
        d.line(box(12, 54, 30, 54, 41, 26, 57, 78, 68, 44, 73, 54, 88, 54), fill=255, width=round(9 * k), joint="curve")
        for x in (12, 88):
            d.ellipse(box(x - 4.5, 49.5, x + 4.5, 58.5), fill=255)
    elif kind == "storage":  # a disk with a piece of pie
        d.rounded_rectangle(box(17, 12, 83, 88), 11 * k, fill=255)
        d.ellipse(box(27, 20, 73, 66), fill=0)
        d.pieslice(box(31, 24, 69, 62), 270, 30, fill=255)
        d.ellipse(box(27, 74, 34, 81), fill=0)
        d.rounded_rectangle(box(50, 75, 73, 80), 2 * k, fill=0)
    elif kind == "notes":  # a page with a folded corner
        d.polygon(box(18, 14, 82, 14, 82, 60, 58, 84, 18, 84), fill=255)
        d.line(box(58, 86, 58, 60, 84, 60), fill=0, width=round(4 * k))
        for y, x in ((29, 70), (43, 70), (57, 48)):
            d.rounded_rectangle(box(30, y - 3.5, x, y + 3.5), 3 * k, fill=0)
    elif kind == "fix":  # a plaster
        d.rounded_rectangle(box(10, 34, 90, 66), 16 * k, fill=255)
        for x, y in ((43, 43), (57, 43), (50, 50), (43, 57), (57, 57)):
            d.ellipse(box(x - 3, y - 3, x + 3, y + 3), fill=0)
        for x in (32, 66):
            d.rectangle(box(x - 1.5, 34, x + 1.5, 66), fill=0)
    elif kind == "recorder":  # a microphone
        d.rounded_rectangle(box(37, 10, 63, 56), 13 * k, fill=255)
        d.arc(box(25, 28, 75, 72), 0, 180, fill=255, width=round(7 * k))
        d.rectangle(box(46.5, 70, 53.5, 84), fill=255)
        d.rounded_rectangle(box(32, 81, 68, 88), 3 * k, fill=255)
    elif kind == "backup":  # an arrow going into a box
        d.rectangle(box(16, 56, 26, 84), fill=255)
        d.rectangle(box(74, 56, 84, 84), fill=255)
        d.rectangle(box(16, 74, 84, 84), fill=255)
        d.rectangle(box(44, 14, 56, 42), fill=255)
        d.polygon(box(29, 40, 71, 40, 50, 64), fill=255)
    elif kind == "watch":  # a screen with a play sign
        d.rounded_rectangle(box(12, 20, 88, 72), 9 * k, fill=255)
        d.polygon(box(42, 33, 42, 59, 64, 46), fill=0)
        d.rounded_rectangle(box(32, 78, 68, 85), 3 * k, fill=255)
    elif kind == "book":  # an open book
        d.polygon(box(12, 24, 47, 32, 47, 82, 12, 72), fill=255)
        d.polygon(box(88, 24, 53, 32, 53, 82, 88, 72), fill=255)
        for y0 in (40, 51):
            d.line(box(20, y0, 39, y0 + 4), fill=0, width=round(4 * k))
            d.line(box(80, y0, 61, y0 + 4), fill=0, width=round(4 * k))
    elif kind == "live":  # a dot that sends out waves
        d.ellipse(box(41, 41, 59, 59), fill=255)
        for r in (24, 39):
            for start in (-48, 132):
                d.arc(box(50 - r, 50 - r, 50 + r, 50 + r), start, start + 96, fill=255, width=round(7.5 * k))
    elif kind == "gamepad":
        d.rounded_rectangle(box(10, 30, 90, 66), 18 * k, fill=255)
        d.ellipse(box(8, 42, 36, 82), fill=255)
        d.ellipse(box(64, 42, 92, 82), fill=255)
        d.rectangle(box(22, 44, 40, 50), fill=0)
        d.rectangle(box(28, 38, 34, 56), fill=0)
        d.ellipse(box(62, 47, 70, 55), fill=0)
        d.ellipse(box(73, 39, 81, 47), fill=0)
    elif kind == "family":  # a grown-up and a child
        d.ellipse(box(22, 14, 50, 42), fill=255)
        d.pieslice(box(9, 47, 63, 123), 180, 360, fill=255)
        d.ellipse(box(62, 40, 82, 60), fill=255)
        d.pieslice(box(54, 64, 92, 106), 180, 360, fill=0)
        d.pieslice(box(56, 64, 90, 106), 180, 360, fill=255)
    elif kind == "phone":
        d.rounded_rectangle(box(27, 9, 73, 91), radius=9 * k, fill=255)
        d.rectangle(box(34, 20, 66, 73), fill=0)
        d.ellipse(box(46, 78, 54, 86), fill=0)
    elif kind == "friends":
        d.ellipse(box(55, 26, 77, 48), fill=255)
        d.pieslice(box(46, 53, 88, 101), 180, 360, fill=255)
        d.ellipse(box(22, 20, 50, 48), fill=0)
        d.ellipse(box(24, 22, 48, 46), fill=255)
        d.pieslice(box(7, 49, 65, 111), 180, 360, fill=0)
        d.pieslice(box(11, 53, 61, 107), 180, 360, fill=255)
    elif kind == "bolt":
        d.polygon(box(57, 14, 25, 55, 46, 55, 41, 86, 75, 43, 53, 43), fill=255)
    out.paste((255, 255, 255, 255), (0, 0), g)
    mask = Image.new("L", (size, size))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), size * 0.235, fill=255)
    out.putalpha(mask)
    return out


def wallpaper(folder, title, art, *look):
    wall = backdrop(3840, 2160, *look)
    if art:
        place(wall, art, 3840 * 0.5, 2160 * 0.44)
    save_wall(folder, title, wall.convert("RGB"))


def save_wall(folder, title, wall):
    out = ROOT / "wallpapers" / folder / "contents/images"
    out.mkdir(parents=True, exist_ok=True)
    wall.save(out / "3840x2160.jpg", quality=86, optimize=True)
    wall.resize((500, 281), Image.LANCZOS).save(out.parent / "screenshot.jpg", quality=88)
    (out.parent.parent / "metadata.json").write_text(json.dumps({"KPlugin": {
        "Authors": [{"Name": "DSnakes Network"}], "Id": folder, "License": "GPL-3.0-or-later", "Name": title}}, indent=4) + "\n")


def backdrop(w, h, ground=(7, 12, 10), colours=None):
    """Soft green ribbons of light, coiling over a near-black ground."""
    k = 2  # drawn at half size: it is all smooth, and four times faster
    hh, ww = h // k, w // k
    yy, xx = np.mgrid[0:hh, 0:ww].astype("float32")
    x, y = xx / ww, yy / hh
    img = np.stack([np.full_like(x, c) for c in ground], -1) + (1 - y)[..., None] * np.array((3, 7, 5))
    ribbons = [  # height, swing, bends, phase, width, colour, strength
        (0.98, 0.20, 1.15, 0.2, 0.34, (10, 74, 44), 0.90),
        (0.84, 0.22, 1.30, 1.1, 0.22, (18, 120, 66), 0.80),
        (0.72, 0.20, 1.45, 1.9, 0.15, (46, 170, 88), 0.75),
        (0.62, 0.17, 1.60, 2.6, 0.10, (96, 214, 124), 0.62),
        (0.55, 0.15, 1.75, 3.2, 0.06, (178, 246, 190), 0.42)]
    for n, (base, swing, bends, phase, width, colour, power) in enumerate(ribbons):
        colour = colours[n] if colours else colour
        t = x * bends * np.pi + phase
        mid = base + swing * np.sin(t) + 0.05 * np.sin(2.3 * t + phase)
        body = width * (0.65 + 0.35 * np.sin(t * 0.7 + 1))
        d = (y - mid) / body
        # sharp lit upper edge, long soft fade below: reads as a folded sheet
        light = np.where(d < 0, np.exp(-(d / 0.06) ** 2), np.exp(-np.abs(d) * 1.9))
        light = (light * power * (0.35 + 0.65 * np.sin(np.pi * np.clip(x * 0.9 + 0.08, 0, 1))))[..., None]
        img = img * (1 - light * 0.85) + np.array(colour) * light
    out = Image.fromarray(np.clip(img, 0, 255).astype("uint8")).resize((w, h), Image.BICUBIC)
    grain = np.random.default_rng(4).normal(0, 1.1, (h, w, 1))  # no banding
    return Image.fromarray(np.clip(np.asarray(out) + grain, 0, 255).astype("uint8")).convert("RGBA")


def place(bg, art, cx, cy):
    x, y = round(cx - art.width / 2), round(cy - art.height / 2)
    shadow = Image.new("RGBA", bg.size)
    shadow.paste((0, 0, 0, 150), (x, y + art.height // 40), art)
    bg.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(art.height / 30)))
    bg.alpha_composite(art, (x, y))
    return bg


def os_logo():
    """Where the system shows its own logo. The first pictures are in branding/og."""
    wallpaper("DsnakesOS-Logo", "DsnakesOS with logo", logo("logo-os.png", 760))
    logo("logo-os.png", 440).save(ROOT / "dsnakesos/control/logo-os.png", optimize=True)
    logo("logo-os.png", 400).save(LIVE / "logo.png", optimize=True)
    place(backdrop(900, 300), logo("logo-os.png", 250), 450, 148).convert("RGB").save(LIVE / "welcome.png", optimize=True)
    BOOT.mkdir(exist_ok=True)
    # The menu text is drawn on top, starting at the left
    boot = place(backdrop(1920, 1080), logo("logo-os.png", 440), 1920 * 0.74, 1080 * 0.6).convert("RGB")
    boot.save(BOOT / "splash.png", optimize=True)
    boot.save(ROOT / "dsnakesos/boot/start-menu.png", optimize=True)


def more_walls():
    """In the colour of each site. Six more, so the rows in Your look are full."""
    for name, logo_name, ground, ribbons in (
            ("News", "news", (17, 7, 8), ((92, 14, 20), (142, 24, 30), (204, 48, 50), (244, 116, 104), (255, 216, 206))),
            ("Browse", "browse", (5, 12, 17), ((6, 58, 82), (8, 98, 128), (16, 158, 188), (92, 220, 238), (208, 250, 255))),
            ("Search", "search", (11, 8, 22), ((46, 22, 112), (78, 42, 168), (128, 78, 232), (180, 146, 255), (232, 220, 255))),
            ("Tools", "tools", (17, 11, 6), ((98, 44, 8), (150, 72, 14), (226, 118, 30), (255, 178, 92), (255, 232, 200))),
            ("Music", "music", (18, 7, 15), ((98, 16, 66), (148, 28, 98), (216, 56, 146), (250, 130, 194), (255, 220, 240)))):
        wallpaper(f"DsnakesOS-{name}", f"DSnakes {name}", network_logo(logo_name, 760), ground, ribbons)
    scales()


def network_logo(name, height):
    im = Image.open(HERE / f"network-logos/logo-{name}.png").convert("RGBA")
    return im.resize((round(im.width * height / im.height), height), Image.LANCZOS)


def network_icon(name):
    return Image.open(HERE / f"network-logos/icon-{name}.png").convert("RGBA")


def scales():
    """The skin of the snake, close by, with light falling across it."""
    w, h, row, wide = 1920, 1080, 62, 104
    y, x = np.mgrid[0:h, 0:w].astype("float32")
    glow = np.exp(-(((x - w * .3) * .8 + (y - h * .25) * 1.3) / 620) ** 2) + .55 * np.exp(-(((x - w * .85) * .9 + (y - h * .8)) / 380) ** 2)
    out = np.zeros((h, w, 3), "float32")
    for n in range(h // row + 3, -3, -1):  # from below, so every row lies on the one under it
        shift = wide / 2 if n % 2 else 0
        cx = np.round((x - shift) / wide) * wide + shift
        u, v = (x - cx) / (wide / 2), (y - n * row) / (row * 1.55)
        inside = np.clip((1 - np.abs(u) ** 1.9 - np.clip(v, 0, None) ** 2.1) * 26, 0, 1) * (v > -.35)
        light = (.30 + .70 * np.clip(v, 0, 1)) * (1 - .45 * np.abs(u))
        rim = np.exp(-((1 - np.abs(u) ** 1.9 - np.clip(v, 0, None) ** 2.1) / .085) ** 2)
        colour = np.array((8, 40, 22)) + light[..., None] * np.array((14, 92, 44)) * (.35 + glow[..., None]) + (rim * (.10 + .6 * glow))[..., None] * np.array((96, 214, 124))
        out = out * (1 - inside[..., None]) + colour * inside[..., None]
    shade = 1 - .5 * np.hypot((x - w / 2) / w, (y - h / 2) / h)[..., None] * 1.3
    save_wall("DsnakesOS-Scales", "DSnakes Scales", Image.fromarray(np.clip(out * shade, 0, 255).astype("uint8")).resize((3840, 2160), Image.LANCZOS))


def main():
    if "--walls" in sys.argv:
        return more_walls()
    if "--logo" in sys.argv:
        return os_logo()
    snake = tile("mascot.png", (0.24, 0.0, 0.81, 0.565))
    # Social and Games have their own logos; the other apps one clean symbol.
    icons = {"dsnakes": snake,
             "dsnakes-social": network_icon("social"),
             "dsnakes-games": network_icon("games"),
             "dsnakes-news": symbol("news", (240, 74, 72), (196, 38, 42)),
             "dsnakes-search": symbol("search", (156, 98, 250), (112, 56, 214)),
             "dsnakes-tools": symbol("tools", (250, 146, 48), (218, 100, 16)),
             "dsnakes-music": symbol("music", (242, 84, 168), (200, 38, 126)),
             "dsnakes-windows": symbol("window", (45, 191, 214), (20, 140, 186)),
             "dsnakes-settings": symbol("settings", (110, 122, 138), (70, 80, 95)),
             "dsnakes-help": symbol("help", (255, 179, 64), (240, 138, 36)),
             "dsnakes-timer": symbol("timer", (98, 126, 234), (62, 80, 190)),
             "dsnakes-backup": symbol("backup", (38, 178, 150), (16, 126, 112)),
             "dsnakes-phone": symbol("phone", (240, 98, 128), (204, 60, 100)),
             "dsnakes-family": symbol("family", (255, 146, 76), (228, 96, 48)),
             "dsnakes-watch": symbol("watch", (255, 92, 92), (214, 48, 74)),
             "dsnakes-live": symbol("live", (236, 72, 153), (176, 38, 190)),
             "dsnakes-tutorials": symbol("book", (48, 176, 199), (22, 124, 168)),
             "dsnakes-friends": symbol("friends", (72, 190, 92), (34, 140, 62)),
             "dsnakes-mygames": symbol("gamepad", (104, 116, 255), (150, 60, 220)),
             "dsnakes-storage": symbol("storage", (74, 160, 240), (32, 104, 196)),
             "dsnakes-notes": symbol("notes", (250, 196, 60), (232, 150, 24)),
             "dsnakes-fix": symbol("fix", (240, 100, 92), (206, 58, 66)),
             "dsnakes-recorder": symbol("recorder", (126, 104, 240), (84, 62, 200)),
             "dsnakes-tasks": symbol("tasks", (56, 189, 120), (20, 122, 86)),
             "dsnakes-gamemode": symbol("bolt", (150, 110, 255), (108, 70, 226))}
    for name, art in icons.items():
        side = max(art.size)
        square = Image.new("RGBA", (side, side))
        square.alpha_composite(art, ((side - art.width) // 2, (side - art.height) // 2))
        for size in (32, 48, 64, 128, 256):
            d = ROOT / f"icons/hicolor/{size}x{size}/apps"
            d.mkdir(parents=True, exist_ok=True)
            square.resize((size, size), Image.LANCZOS).save(d / f"{name}.png", optimize=True)

    if "--icons" in sys.argv:
        return
    wallpaper("DsnakesOS", "DsnakesOS", None)
    wallpaper("DsnakesOS-Gaming", "DSnakes Gaming", logo("mascot.png", 760))
    wallpaper("DsnakesOS-Network", "DSnakes Network", logo("logo-network.png", 760))
    wallpaper("DsnakesOS-Social", "DSnakes Social", logo("logo-social.png", 760))

    for name, folder, title in (("neon", "DsnakesOS-Neon", "DSnakes Neon"), ("ocean", "DsnakesOS-Ocean", "DSnakes Ocean"),
                                ("ice", "DsnakesOS-Diamond", "DSnakes Diamond"), ("light", "DsnakesOS-Light", "DSnakes Light")):
        wallpaper(folder, title, None, *RIBBONS[name])
    more_walls()

    # Account pictures: the default one, and a few to pick in System Settings
    avatars = ROOT / "plasma/avatars"
    avatars.mkdir(parents=True, exist_ok=True)
    for name, art in {"DSnakes": snake, "DSnakes Social": logo("logo-social.png", 512), "DSnakes Gamer": logo("mascot.png", 900)}.items():
        if art is snake:
            pic = Image.new("RGBA", snake.size, DARK + (255,))
            pic.alpha_composite(snake)
            pic = pic.resize((512, 512), Image.LANCZOS)
        else:
            pic = place(backdrop(512, 512), art.resize((round(art.width * 420 / art.height), 420), Image.LANCZOS), 256, 256)
        pic.convert("RGB").save(avatars / f"{name}.png", optimize=True)

    widget = ROOT / "plasma/plasmoids/com.dsnakes.today/contents/images"
    widget.mkdir(parents=True, exist_ok=True)
    logo("mascot.png", 160).save(widget / "games.png", optimize=True)

    icons["dsnakes"].resize((128, 128), Image.LANCZOS).save(LIVE / "icon.png", optimize=True)
    os_logo()


if __name__ == "__main__":
    main()
