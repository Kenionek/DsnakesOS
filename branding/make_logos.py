#!/usr/bin/env python3
"""The logos of the DSnakes Network, one family: the mascot and the lettering
come straight from the original logo, only the shape behind the snake and the
name plate differ.

    make_logos.py ORIGINAL.png OUT [NAME...]     needs numpy, scipy, Pillow and PySide6
"""
import math
import os
import sys
from pathlib import Path

import numpy as np
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).parent
W, H, K = 2000, 1960, 2  # the drawing is made K times as big
DARK, GREY, EDGE = 34, 179, 27
TILT = "translate(1012 1562) rotate(-5.15) skewX(-10)"


def circle(cx, cy, r):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}"/>'


def gear(cx, cy, r, tooth, n):
    points = []
    for i in range(n):
        for at, far in ((-.29, 0), (-.19, 1), (.19, 1), (.29, 0)):
            a = 2 * math.pi * (i + at) / n
            points.append(f"{cx + (r + far * tooth) * math.sin(a):.1f},{cy - (r + far * tooth) * math.cos(a):.1f}")
    return f'<polygon points="{" ".join(points)}" stroke-width="30"/>'


def bars(sides):
    return "".join(f'<rect x="{x}" y="{top}" width="92" height="{1420 - top}" rx="30"/>' for x, top in sides)


CIRCUIT = ('<path d="M470 1200V930l70-70M530 1200V1010l60-60M1650 1160V930l-60-60M1590 1160v-120l-40-40"/>'
           + circle(556, 844, 16) + circle(606, 934, 16) + circle(1576, 856, 16) + circle(1536, 986, 16))
# What you see first when the logos are small
COLOURS = {"os": (32, 160, 78), "news": (222, 52, 52), "browse": (8, 164, 196), "search": (138, 76, 240), "tools": (240, 124, 22), "account": (226, 172, 20),
           "music": (226, 56, 148), "social": (44, 112, 240), "games": (148, 158, 170)}
ICON_ONLY = ("social", "games")  # these keep the logos they have
# name: plate, shape behind the snake, drawing on that shape
LOGOS = {
    "os": ("OS", '<rect x="372" y="640" width="1376" height="760" rx="60"/>',
           '<path d="M372 760H1748"/><circle cx="440" cy="700" r="17" fill="#fff" stroke="none"/><circle cx="496" cy="700" r="17" fill="#fff" stroke="none"/>'
           '<path d="M1604 700h30" stroke="#fff"/><path d="M1674 684l32 32M1706 684l-32 32" stroke="#fff"/>' + CIRCUIT),
    "news": ("NEWS", '<path d="M400 600H1640V760H1740V1400H400z"/>',
             '<path d="M1640 760V1200"/><path d="M450 672H640M1500 672H1590" stroke-width="30" stroke="#fff"/>'
             '<path d="M450 760h130M450 820h110M450 880h100M450 940h110M450 1000h120M450 1060h130M450 1120h110M1690 850v60M1690 960v60M1690 1070v60M1560 900h40M1570 960h30M1570 1020h30M1560 1080h40M1540 1140h60"/>'),
    "browse": ("BROWSE", circle(1030, 760, 640),
               circle(1030, 760, 575) + '<ellipse cx="1030" cy="760" rx="330" ry="575"/><path d="M455 760H1605M520 500H1540M520 1020H1540M1030 180V1300"/>'),
    "search": ("SEARCH", circle(1010, 740, 590) + '<path d="M1395 385L1640 140" stroke-width="190" stroke-linecap="round" fill="none"/>',
               circle(1010, 740, 525) + '<path d="M1530 250L1640 140" stroke-width="80" stroke="#fff"/><path d="M560 900a480 480 0 0 0 90 160M1400 1010a480 480 0 0 0 60-120"/>'),
    "tools": ("TOOLS", gear(1030, 770, 600, 105, 12), circle(1030, 770, 540) + circle(1030, 770, 470)),
    "account": ("ACCOUNT", '<path d="M1030 120C1240 250 1450 300 1680 300V800C1680 1130 1450 1330 1030 1500C610 1330 400 1130 400 800V300C620 300 820 250 1030 120z" stroke-width="40"/>',
                '<path d="M1030 195C1240 315 1420 360 1615 364V800C1615 1090 1420 1270 1030 1430C640 1270 465 1090 465 800V364C640 360 820 315 1030 195z"/>'),
    "social": ("SOCIAL", '<path d="M420 560H1660a90 90 0 0 1 90 90V1300H330V650a90 90 0 0 1 90-90z"/><path d="M1500 180h230a70 70 0 0 1 70 70v150a70 70 0 0 1-70 70h-60l-60 80v-80h-110a70 70 0 0 1-70-70V250a70 70 0 0 1 70-70z"/>',
               '<g fill="#fff" stroke="none">' + circle(1530, 325, 24) + circle(1615, 325, 24) + circle(1700, 325, 24) + "</g>"),
    "games": ("GAMES", '<path d="M560 520H1500C1700 520 1790 700 1810 960V1300H250V960C270 700 360 520 560 520z"/>',
              '<g stroke-width="34" stroke="#fff"><path d="M380 800v120M320 860h120"/></g><g fill="#fff" stroke="none">' + circle(1710, 800, 26) + circle(1660, 880, 26) + "</g>"),
    "music": ("MUSIC", bars(((240, 1040), (356, 860), (472, 640), (588, 780), (1430, 760), (1546, 600), (1662, 800), (1778, 980))),
              "".join(f'<path d="M{x + 46} {top + 60}V1160" stroke="#fff" stroke-width="22"/>' for x, top in
                      ((240, 1040), (356, 860), (472, 640), (588, 780), (1430, 760), (1546, 600), (1662, 800), (1778, 980)))),
}


def lettering(text, cap, gap):
    font = TTFont(HERE / "source/font/Michroma.ttf")
    glyphs, names = font.getGlyphSet(), font.getBestCmap()
    size = cap / font["OS/2"].sCapHeight if getattr(font["OS/2"], "sCapHeight", 0) else cap / 1400
    x, out = 0, []
    for c in text:
        pen = SVGPathPen(glyphs)
        glyphs[names[ord(c)]].draw(pen)
        out.append(f'<path d="{pen.getCommands()}" transform="translate({x:.1f} 0) scale({size:.5f} {-size:.5f})" stroke-width="{17 / size:.0f}"/>')
        x += glyphs[names[ord(c)]].width * size + gap
    return "".join(out), x - gap


def paint(body, colour="#fff"):
    from PySide6.QtCore import QByteArray, QRectF
    from PySide6.QtGui import QImage, QPainter
    from PySide6.QtSvg import QSvgRenderer
    image = QImage(W * K, H * K, QImage.Format.Format_RGBA8888)
    image.fill(0)
    painter = QPainter(image)
    text = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><g fill="{colour}" stroke="{colour}" stroke-linejoin="round" stroke-linecap="round">{body}</g></svg>'
    QSvgRenderer(QByteArray(text.encode())).render(painter, QRectF(0, 0, W * K, H * K))
    painter.end()
    return np.frombuffer(image.constBits(), np.uint8).reshape(H * K, W * K, 4).astype(np.float32) / 255


def over(below, rgb, alpha):
    """Put a layer on top. Colours are not multiplied by their alpha."""
    colour, old = below
    alpha = alpha.astype(np.float32)
    new = alpha + old * (1 - alpha)
    mixed = (np.asarray(rgb, np.float32) * alpha[..., None] + colour * (old * (1 - alpha))[..., None]) / np.maximum(new, 1e-6)[..., None]
    return mixed, new


def parts(source):
    """The original without its grey edge, and which pixels are letters."""
    picture = Image.open(source).convert("RGBA").resize((W * K, round(1805 * K)), Image.LANCZOS)
    a = np.zeros((H * K, W * K, 4), np.float32)
    a[:1805 * K] = np.asarray(picture, np.float32) / 255
    rgb, alpha = a[..., :3], a[..., 3]
    whole, _ = ndimage.label(alpha > .15)
    alpha = alpha * (whole == np.bincount(whole.ravel())[1:].argmax() + 1)  # not the line under the logo
    low, high = rgb.min(-1), rgb.max(-1)
    light, _ = ndimage.label((alpha > .75) & (low > .43) & (high - low < .1))
    sizes = np.bincount(light.ravel())
    boxes = ndimage.find_objects(light)
    edge = sizes[1:].argmax() + 1
    near = ndimage.binary_dilation(light == edge, iterations=5) & (high - low < .12)
    outside = alpha < .98
    kept = np.where(near | outside, np.clip((GREY / 255 - low) / ((GREY - DARK) / 255), 0, 1) * (alpha > .9), alpha)
    rgb = np.where((near | outside)[..., None], DARK / 255, rgb)
    letters = np.zeros(light.shape, bool)
    for i, box in enumerate(boxes, 1):
        if i != edge and sizes[i] > 30000 * K and (box[0].start + box[0].stop) / 2 > 1300 * K:
            letters |= light == i
    return rgb, kept, letters


def green(rgb, letters):
    """White becomes bright green, grey dark green: like the Network logo."""
    value = rgb.min(-1)
    near = ndimage.binary_dilation(letters, iterations=4) & (rgb.max(-1) - value < .12)
    y, x = np.mgrid[0:H * K, 0:W * K].astype(np.float32) / K
    level = np.clip((y + (x - 50) * .0901 - 1270) / 360, 0, 1)[..., None]  # 0 at the top of the letters, 1 at the bottom
    bright = np.array([98, 230, 88]) / 255 * (1 - level) + np.array([62, 178, 62]) / 255 * level
    deep = np.array([20, 142, 24]) / 255 * (1 - level) + np.array([0, 96, 8]) / 255 * level
    white = np.clip((value - 206 / 255) / (49 / 255), 0, 1)[..., None]
    ink = np.clip((value - DARK / 255) / ((206 - DARK) / 255), 0, 1)[..., None]  # soft edges
    colour = (deep * (1 - white) + bright * white) * ink + DARK / 255 * (1 - ink)
    return np.where(near[..., None], colour, rgb)


def make(name, rgb, alpha):
    word, shape, drawing = LOGOS[name]
    colour = np.array(COLOURS[name], np.float32) / 255
    cap = 168 if len(word) < 3 else 104
    text, wide = lettering(word, cap, cap / 4)
    half = max(wide / 2 + 70, 270)
    plate = f'<g transform="{TILT}"><rect x="{-half}" y="-120" width="{2 * half}" height="{cap + 208}" rx="34"/></g><path d="M700 1560L775 1553L800 1390L735 1395z"/>'
    solid = np.maximum(paint(shape + plate)[..., 3], alpha)
    inside = ndimage.binary_fill_holes(solid > .5)
    solid = np.maximum(solid, ndimage.binary_erosion(inside, iterations=2))
    away = ndimage.distance_transform_edt(~inside)
    layers = (np.zeros((H * K, W * K, 3), np.float32), np.zeros((H * K, W * K), np.float32))
    layers = over(layers, np.full(3, GREY / 255), np.clip(EDGE * K + .5 - away, 0, 1))
    layers = over(layers, np.full(3, DARK / 255), solid)
    behind = paint(shape)[..., 3] > .5  # in colour, with a dark line between it and the edge
    behind = np.clip(ndimage.distance_transform_edt(behind & inside) / K - 13, 0, 1)
    down = np.linspace(1.08, .5, H * K, dtype=np.float32)[:, None, None]
    layers = over(layers, np.clip(colour * down, 0, 1), behind)
    lines = paint(f'<g fill="none" stroke="#fff" stroke-width="12">{drawing}</g>')
    deep = np.clip(ndimage.distance_transform_edt(inside) / K - 8, 0, 1)
    layers = over(layers, lines[..., :3], lines[..., 3] * deep * .62)
    layers = over(layers, rgb, alpha)
    words = paint(f'<g transform="{TILT} translate({-wide / 2:.1f} {cap + 42})">{text}</g>')
    layers = over(layers, np.full(3, 226 / 255), words[..., 3])
    out = np.dstack([layers[0], layers[1]])
    picture = Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8), "RGBA")
    return picture.crop(picture.getbbox()), tile(picture, colour * 255)


def tile(picture, colour):
    """The square app icon: the mascot and the shape, without the lettering."""
    size = 1540 * K
    art = picture.crop((260 * K, 0, 1800 * K, 1130 * K))
    shade = np.linspace(0, 1, size, dtype=np.float32)[:, None, None]
    ground = np.broadcast_to(np.clip(colour * 1.08 + 12, 0, 255) * (1 - shade) + colour * .7 * shade, (size, size, 3))
    square = Image.fromarray(ground.astype(np.uint8), "RGB").convert("RGBA")
    big = art.resize((round(art.width * 1.24), round(art.height * 1.24)), Image.LANCZOS)
    square.alpha_composite(big.crop(((big.width - size) // 2, 0, (big.width + size) // 2, big.height)), (0, size - big.height))
    rounded = np.asarray(square).copy()
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    corner = size * .23
    away = np.hypot(np.maximum(np.abs(x - size / 2) - size / 2 + corner, 0), np.maximum(np.abs(y - size / 2) - size / 2 + corner, 0))
    rounded[..., 3] = (np.clip(corner - away, 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(rounded, "RGBA")


if __name__ == "__main__":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    folder = Path(sys.argv[2])
    folder.mkdir(parents=True, exist_ok=True)
    colours, kept, letters = parts(sys.argv[1])
    colours = green(colours, letters)
    for logo in sys.argv[3:] or LOGOS:
        big, icon = make(logo, colours, kept)
        if logo not in ICON_ONLY:
            big.resize((big.width // K, big.height // K), Image.LANCZOS).save(folder / f"logo-{logo}.png", optimize=True)
        icon.resize((512, 512), Image.LANCZOS).save(folder / f"icon-{logo}.png", optimize=True)
