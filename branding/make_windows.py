#!/usr/bin/env python3
"""Draws what is around and above every window: the frames with their buttons
(one per theme, for KWin's Aurorae) and the mouse pointers. Needs PySide6 for
the pointers.   make_windows.py [PREVIEW.png]"""
import os
import struct
import sys

from make_themes import ROOT, THEMES

FRAMES = ROOT / "aurorae/themes"
GREEN = (76, 175, 80)
# name: accent, title bar. Named after the colour scheme they belong to.
LOOKS = {"DsnakesOSDark": (GREEN, None)} | {t[0]: (t[4], t[5][0]) for t in THEMES.values()}
PAD, ROUND, EDGE = 26, 12, 4  # shadow, corner, frame. A corner of 12 leaves the window's own square corner inside
BUTTONS = {  # drawn on 40 x 28, as strokes
    "minimize": "M15.5 14.5h9", "maximize": "M17.7 9.5h4.6a2.2 2.2 0 0 1 2.2 2.2v4.6a2.2 2.2 0 0 1-2.2 2.2h-4.6a2.2 2.2 0 0 1-2.2-2.2v-4.6a2.2 2.2 0 0 1 2.2-2.2z",
    "restore": "M17.3 11.5h3.4a1.8 1.8 0 0 1 1.8 1.8v3.4a1.8 1.8 0 0 1-1.8 1.8h-3.4a1.8 1.8 0 0 1-1.8-1.8v-3.4a1.8 1.8 0 0 1 1.8-1.8zM18.2 9h4.6a2.2 2.2 0 0 1 2.2 2.2v4.6",
    "close": "M15.8 9.8l8.4 8.4M24.2 9.8l-8.4 8.4", "alldesktops": "M20 11.5a2.5 2.5 0 1 1 0 5a2.5 2.5 0 1 1 0-5z",
    "keepabove": "M15.8 16l4.2-4.2l4.2 4.2", "keepbelow": "M15.8 12l4.2 4.2l4.2-4.2", "shade": "M15.5 10h9M16.5 17l3.5-3.5l3.5 3.5",
    "help": "M17.6 11.6a2.5 2.5 0 1 1 3.6 2.3c-.8.4-1.2.8-1.2 1.6M20 18.4v.1"}


def colour(c, a=1.0):
    return "rgb(%d,%d,%d)" % tuple(round(v) for v in c) + (f'" fill-opacity="{a:g}' if a < 1 else "")


def mix(a, b, n):
    return tuple(x + (y - x) * n for x, y in zip(a, b))


def window_colour(name):
    section = (ROOT / f"color-schemes/{name}.colors").read_text().split("[Colors:Window]")[1]
    return tuple(int(v) for v in section.split("BackgroundNormal=")[1].split("\n")[0].split(","))


def frame(prefix, ground, line, strength, at):
    """Nine pieces. The middle ones stretch, so shadow and edge are made of gradients."""
    c = PAD + ROUND
    stops = [(i / 8, strength * (1 - i / 8) ** 2.4) for i in range(9)]
    out, shift = [], at * 240
    fades = "".join(f'<stop offset="{o:.3f}" stop-color="#000" stop-opacity="{a:.4f}"/>' for o, a in stops)
    round_fades = "".join(f'<stop offset="{(ROUND + o * PAD) / c:.3f}" stop-color="#000" stop-opacity="{a:.4f}"/>' for o, a in stops)
    long, far = 40, c + 40
    corner = {"topleft": (c, c, 0, 0), "topright": (far, c, 1, 0), "bottomleft": (c, far, 0, 1), "bottomright": (far, far, 1, 1)}
    for name, (x, y, right, low) in corner.items():
        left, top = x if right else 0, y if low else 0
        r, sx, sy = ROUND, 1 if right else -1, 1 if low else -1
        sweep = int(right == low)
        gid = f"{prefix}{name}g"
        out.append(f'<radialGradient id="{gid}" gradientUnits="userSpaceOnUse" cx="{x}" cy="{y}" r="{c}">{round_fades}</radialGradient>'
                   f'<g id="{prefix}-{name}"><rect x="{left}" y="{top}" width="{c}" height="{c}" fill="url(#{gid})"/>'
                   # Two quarter circles instead of a line: a line's width would make the piece half a pixel too big
                   + "".join(f'<path d="M{x} {y}V{y + sy * q}A{q} {q} 0 0 {1 - sweep} {x + sx * q} {y}Z" fill="{colour(ink)}"/>' for q, ink in ((r, line), (r - 1, ground)))
                   + "</g>")
    for name, (x1, y1, x2, y2, box, body, edge) in {
            "top": (0, PAD, 0, 0, (c, 0, long, c), (c, PAD, long, ROUND), (c, PAD, long, 1)),
            "bottom": (0, far + ROUND, 0, far + c, (c, far, long, c), (c, far, long, ROUND), (c, far + ROUND - 1, long, 1)),
            "left": (PAD, 0, 0, 0, (0, c, c, long), (PAD, c, ROUND, long), (PAD, c, 1, long)),
            "right": (far + ROUND, 0, far + c, 0, (far, c, c, long), (far, c, ROUND, long), (far + ROUND - 1, c, 1, long))}.items():
        gid = f"{prefix}{name}g"

        def rect(b, fill):
            return f'<rect x="{b[0]}" y="{b[1]}" width="{b[2]}" height="{b[3]}" fill="{fill}"/>'
        out.append(f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{fades}</linearGradient>'
                   f'<g id="{prefix}-{name}">{rect(box, f"url(#{gid})")}{rect(body, colour(ground))}{rect(edge, colour(line))}</g>')
    out.append(f'<rect id="{prefix}-center" x="{c}" y="{c}" width="{long}" height="{long}" fill="{colour(ground)}"/>')
    return f'<g transform="translate({shift} 0)">' + "".join(out) + "</g>"


def button(name, text, dim, accent, light):
    red = (232, 72, 72)
    states = {"active": (None, text), "hover": ((red, 1) if name == "close" else (accent, .24), (255, 255, 255) if name == "close" else text),
              "pressed": ((mix(red, (0, 0, 0), .2), 1) if name == "close" else (accent, .42), (255, 255, 255) if name == "close" else text),
              "inactive": (None, dim), "deactivated": (None, mix(dim, (255, 255, 255) if light else (0, 0, 0), .45))}
    states["hover-inactive"], states["pressed-inactive"], states["deactivated-inactive"] = states["hover"], states["pressed"], states["deactivated"]
    out = ""
    for i, (state, (back, ink)) in enumerate(states.items()):
        chip = f'<rect x="2" y="1" width="36" height="26" rx="8" fill="{colour(*back)}"/>' if back else ""
        out += (f'<g id="{state}-center" transform="translate({i * 50} 0)"><rect width="40" height="28" fill="#000" fill-opacity="0"/>{chip}'
                f'<path d="{BUTTONS[name]}" fill="none" stroke="{colour(ink)}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></g>')
    return svg(400, 28, out)


def svg(width, height, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">{body}</svg>\n'


def frames():
    for name, (accent, ground) in LOOKS.items():
        ground = ground or window_colour(name)
        light = sum(ground) > 380
        text, dim = ((18, 22, 15), (110, 120, 110)) if light else ((238, 239, 243), (140, 145, 156))
        quiet = mix(ground, (0, 0, 0), .14) if light else mix(ground, (255, 255, 255), .10)
        out = FRAMES / name
        out.mkdir(parents=True, exist_ok=True)
        (out / "decoration.svg").write_text(svg(480, 120, frame("decoration", ground, mix(ground, accent, .55), .34 if light else .55, 0)
                                                + frame("decoration-inactive", ground, quiet, .18 if light else .32, 1)))
        for b in BUTTONS:
            (out / f"{b}.svg").write_text(button(b, text, dim, accent, light))
        (out / f"{name}rc").write_text(
            f"[General]\nActiveTextColor={','.join(map(str, text))},255\nInactiveTextColor={','.join(map(str, dim))},255\n"
            "TitleAlignment=Left\nTitleVerticalAlignment=Center\nAnimation=120\n\n"
            f"[Layout]\nBorderLeft={EDGE}\nBorderRight={EDGE}\nBorderBottom={EDGE}\nTitleEdgeTop=4\nTitleEdgeBottom=2\nTitleEdgeLeft=12\nTitleEdgeRight=6\n"
            "TitleEdgeTopMaximized=2\nTitleEdgeBottomMaximized=2\nTitleEdgeLeftMaximized=12\nTitleEdgeRightMaximized=2\nTitleBorderLeft=4\nTitleBorderRight=8\n"
            "TitleHeight=28\nButtonWidth=40\nButtonHeight=28\nButtonSpacing=0\nExplicitButtonSpacer=8\n"
            f"PaddingLeft={PAD}\nPaddingRight={PAD}\nPaddingTop={PAD}\nPaddingBottom={PAD}\n")
        (out / "metadata.desktop").write_text(f"[Desktop Entry]\nName=DSnakes {name.removeprefix('DsnakesOS')}\nComment=The window frame of DsnakesOS\n"
                                              f"X-KDE-PluginInfo-Author=DSnakes Network\nX-KDE-PluginInfo-Name={name}\nX-KDE-PluginInfo-License=GPL-3.0-or-later\n")


# Pointers, on 32 x 32: what to draw, and the spot that points
ARROW = "M6 4.2L6 24.4a1.1 1.1 0 0 0 1.9.8l4.7-4.9 6.9-.4a1.1 1.1 0 0 0 .7-1.9L7.8 3.4A1.1 1.1 0 0 0 6 4.2z"
HAND = ("M13 5.2a1.9 1.9 0 0 1 3.8 0v8l5.9 1.3c2 .5 3.3 2.3 3.1 4.3l-.6 5.2a5 5 0 0 1-5 4.4h-3.4a5 5 0 0 1-3.8-1.7l-6-7"
        "a1.9 1.9 0 0 1 2.7-2.7l3.3 2.6z")
TWO = "M16 3.5l5 5.6h-3.4v13.8H21l-5 5.6-5-5.6h3.4V9.1H11z"
FOUR = ("M16 2.6l4 4.4h-2.5v7.5H25V12l4.4 4-4.4 4v-2.5h-7.5V25H20l-4 4.4-4-4.4h2.5v-7.5H7V20l-4.4-4L7 12v2.5h7.5V7H12z")
BEAM = "M11.5 4.5h3l1.5 1 1.5-1h3v2.4h-2.6l-.7.6v17l.7.6h2.6v2.4h-3l-1.5-1-1.5 1h-3v-2.4h2.6l.7-.6v-17l-.7-.6h-2.6z"
CROSS = "M14.8 4h2.4v10.8H28v2.4H17.2V28h-2.4V17.2H4v-2.4h10.8z"


def shape(path, turn=0):
    t = f' transform="rotate({turn} 16 16)"' if turn else ""
    return f'<path{t} d="{path}" fill="#101412" stroke="#fff" stroke-width="1.7" stroke-linejoin="round"/>'


def tip(path):  # our green along the edge that points
    return shape(path) + '<path d="M7.6 6v12.4" stroke="#66cc70" stroke-width="1.5" stroke-linecap="round" opacity=".95"/>'


def ring(x, y, r, turn):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#101412" fill-opacity=".8" stroke="#fff" stroke-width="1"/>'
            f'<g transform="rotate({turn} {x} {y})"><path d="M{x} {y - r * .62}a{r * .62} {r * .62} 0 1 1 -{r * .62} {r * .62}" fill="none" stroke="#66cc70" '
            f'stroke-width="{r * .26}" stroke-linecap="round"/><circle cx="{x}" cy="{y - r * .62}" r="{r * .2}" fill="#b2f6be"/></g>')


def pointers():
    stop = '<circle cx="16" cy="16" r="10" fill="#101412" fill-opacity=".8" stroke="#fff" stroke-width="1"/><path d="M16 8.6a7.4 7.4 0 1 0 .01 0zM10.8 10.8l10.4 10.4" fill="none" stroke="#ef6c64" stroke-width="2.6"/>'
    plus = '<circle cx="24" cy="24" r="6" fill="#4caf50" stroke="#fff"/><path d="{}" stroke="#fff" stroke-width="1.8" stroke-linecap="round" fill="none"/>'
    return {  # name: ([pictures], (x, y), other names)
        "default": ([tip(ARROW)], (6, 4), "left_ptr arrow top_left_arrow"),
        "pointer": ([shape(HAND)], (15, 4), "hand1 hand2 pointing_hand"),
        "text": ([shape(BEAM)], (16, 16), "xterm ibeam"), "crosshair": ([shape(CROSS)], (16, 16), "cross tcross"),
        "wait": ([ring(16, 16, 11, a) for a in range(0, 360, 30)], (16, 16), "watch"),
        "progress": ([tip(ARROW) + ring(24, 9, 6, a) for a in range(0, 360, 30)], (6, 4), "left_ptr_watch half-busy"),
        "not-allowed": ([stop], (16, 16), "forbidden circle crossed_circle no-drop dnd-no-drop"),
        "help": ([tip(ARROW) + plus.format("M22.3 22.6a1.8 1.8 0 1 1 2.6 1.6c-.6.3-.9.6-.9 1.2M24 27.2v.1")], (6, 4), "question_arrow whats_this left_ptr_help"),
        "copy": ([tip(ARROW) + plus.format("M24 21.2v5.6M21.2 24h5.6")], (6, 4), "dnd-copy"),
        "move": ([shape(FOUR)], (16, 16), "fleur size_all all-scroll dnd-move"),
        "ns-resize": ([shape(TWO)], (16, 16), "n-resize s-resize size_ver sb_v_double_arrow v_double_arrow top_side bottom_side row-resize split_v"),
        "ew-resize": ([shape(TWO, 90)], (16, 16), "e-resize w-resize size_hor sb_h_double_arrow h_double_arrow left_side right_side col-resize split_h"),
        "nwse-resize": ([shape(TWO, -45)], (16, 16), "nw-resize se-resize size_fdiag top_left_corner bottom_right_corner"),
        "nesw-resize": ([shape(TWO, 45)], (16, 16), "ne-resize sw-resize size_bdiag top_right_corner bottom_left_corner")}


def cursors(preview=None):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtCore import QByteArray, QRectF
    from PySide6.QtGui import QGuiApplication, QImage, QPainter
    from PySide6.QtSvg import QSvgRenderer
    app = QGuiApplication([])

    def draw(body, size):
        image = QImage(size, size, QImage.Format.Format_ARGB32_Premultiplied)
        image.fill(0)
        painter = QPainter(image)
        QSvgRenderer(QByteArray(svg(32, 32, body).encode())).render(painter, QRectF(0, 0, size, size))
        painter.end()
        return image
    theme = ROOT.parent / "share/icons/dsnakes-cursors"
    (theme / "cursors").mkdir(parents=True, exist_ok=True)
    (theme / "index.theme").write_text("[Icon Theme]\nName=DSnakes\nComment=The mouse pointers of DsnakesOS\nInherits=breeze_cursors\n")
    for name, (pictures, (x, y), others) in pointers().items():
        images = []
        for size in (24, 32, 48, 64):
            # The arrow fills 3/4 of its square, as other pointer themes do
            for body in pictures:
                pixels = draw(body, round(size * 4 / 3))
                side = pixels.width()
                head = struct.pack("<9I", 36, 0xfffd0002, size, 1, side, side, round(x * side / 32), round(y * side / 32), 75 if len(pictures) > 1 else 0)
                images.append((size, head + bytes(pixels.constBits())[:side * side * 4]))
        at, table = 16 + 12 * len(images), b""
        for size, data in images:
            table += struct.pack("<3I", 0xfffd0002, size, at)
            at += len(data)
        (theme / "cursors" / name).write_bytes(b"Xcur" + struct.pack("<3I", 16, 0x10000, len(images)) + table + b"".join(d for _, d in images))
        for other in others.split():
            link = theme / "cursors" / other
            link.unlink(missing_ok=True)
            link.symlink_to(name)
    if preview:
        sheet = QImage(1500, 1010, QImage.Format.Format_RGB32)
        sheet.fill(0x2a6f5a)
        p = QPainter(sheet)
        for i, (name, (accent, _)) in enumerate(LOOKS.items()):
            frame_, w, h = QSvgRenderer(str(FRAMES / name / "decoration.svg")), 660, 250
            ox, oy = 20 + (i % 2) * 740, 10 + (i // 2) * 280
            for part, kind in enumerate(("decoration", )):
                c = PAD + ROUND
                xs, ys = [(0, c), (c, w - 2 * c), (w - c, c)], [(0, c), (c, h - 2 * c), (h - c, c)]
                for row, a in enumerate(("top", "", "bottom")):
                    for col, b in enumerate(("left", "", "right")):
                        frame_.render(p, f"{kind}-{(a + b) or 'center'}", QRectF(ox + xs[col][0], oy + ys[row][0], xs[col][1], ys[row][1]))
                p.fillRect(ox + PAD + EDGE, oy + PAD + 34, w - 2 * PAD - 2 * EDGE, h - 2 * PAD - 34 - EDGE, 0xffffff if "Light" in name else 0x101010)
                p.setPen(0xff000000 if "Light" in name else 0xffffffff)
                p.drawText(ox + PAD + 16, oy + PAD + 23, "Documents")
                for n, (b, state) in enumerate((("minimize", "active"), ("maximize", "hover"), ("restore", "active"), ("close", "hover"))):
                    QSvgRenderer(str(FRAMES / name / f"{b}.svg")).render(p, f"{state}-center", QRectF(ox + w - PAD - 6 - 40 * (4 - n), oy + PAD + 4, 40, 28))
        for i, (pictures, _, _) in enumerate(pointers().values()):
            p.drawImage(780 + (i % 7) * 95, 600 + (i // 7) * 110, draw(pictures[min(3, len(pictures) - 1)], 80))
        p.end()
        sheet.save(preview)
    del app


if __name__ == "__main__":
    frames()
    cursors(sys.argv[1] if len(sys.argv) > 1 else None)
