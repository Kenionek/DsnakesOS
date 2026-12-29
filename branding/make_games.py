#!/usr/bin/env python3
"""One picture for every DSnakes game: a small scene on its own colour, on a
grid of 100. Needs Pillow.   make_games.py"""
import base64
import io
import json
import re
from pathlib import Path

from make_themes import ROOT
from PIL import Image, ImageDraw

INK, SNAKE, LIGHT, GEM, GOLD, RED, WHITE = "#10231a", "#2fb457", "#8be8a0", "#bfeaf6", "#ffc83d", "#ff5a5f", "#f5faf7"


def box(x, y, w, h, fill, r=2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>'


def dot(x, y, r, fill):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'


def path(d, fill="none", stroke="none", width=0):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'


def gem(x, y, r):
    return (path(f"M{x - r} {y - r * .25:g}l{r * .45:g}-{r * .6:g}h{r * 1.1:g}l{r * .45:g} {r * .6:g}L{x} {y + r}z", GEM, INK, 2)
            + path(f"M{x - r} {y - r * .25:g}h{2 * r}M{x - r * .35:g} {y - r * .25:g}L{x} {y + r}l{r * .35:g}-{r * 1.25:g}", "none", "#6fb8cf", 1.5))


def snake(d, head, width=11, colour=SNAKE):
    """A body along a line, and a head that looks to the right (or left)."""
    x, y, side = head
    return (path(d, "none", INK, width + 5) + path(d, "none", colour, width) + path(d, "none", LIGHT, width * .22)
            + path(f"M{x + side * width * .8:g} {y + 1}h{side * 7}m0 0l{side * 3}-2.500m{-side * 3} 2.500l{side * 3} 2.5", "none", RED, 2)
            + dot(x, y, width * .82 + 2.5, INK) + dot(x, y, width * .82, colour) + dot(x + side * 3, y - 2.5, 3, WHITE) + dot(x + side * 4, y - 2.5, 1.5, INK))


def text(x, y, size, words, fill=WHITE):
    """Digits as lines, so no font is needed."""
    shapes = {"2": "M0 2Q0 0 2 0h2q2 0 2 2v1.500Q6 5 4.5 6L0 10h6", "4": "M4.5 10V0L0 7h6", "8": "M3 0Q0 0 0 2.500T3 5t3-2.500T3 0M3 5Q0 5 0 7.500T3 10t3-2.500T3 5", "0": "M3 0Q0 0 0 3v4q0 3 3 3t3-3V3Q6 0 3 0",
              "?": "M0 2.500Q0 0 3 0t3 2.500Q6 4.5 3 5.500V7M3 10h.01", "5": "M6 0H.500L0 4.500Q1.5 3.5 3 3.5 6 3.5 6 6.700T3 10Q1 10 0 8.5", "3": "M0 1Q1 0 3 0t3 2.500T3 4.800Q6 4.8 6 7.400T3 10Q1 10 0 9", "7": "M0 0h6L2 10"}
    s = size / 10
    return "".join(f'<g transform="translate({x + i * size * .85:g} {y}) scale({s:g})">{path(shapes[w], "none", fill, 1.8)}</g>' for i, w in enumerate(words))


def logo(name, x, y, width, pixels):
    """One of our logos as it is, with its middle at x, y."""
    im = Image.open(Path(__file__).parent / "source" / name).convert("RGBA")
    im = im.crop(im.getbbox())
    im = im.resize((pixels, round(im.height * pixels / im.width)), Image.LANCZOS)
    height = width * im.height / im.width
    return embed(im, x - width / 2, y - height / 2, width, height)


def embed(im, x, y, width, height):
    kept = io.BytesIO()
    im.save(kept, "PNG", optimize=True)
    return f'<image x="{x:g}" y="{y:g}" width="{width:g}" height="{height:.2f}" xlink:href="data:image/png;base64,{base64.b64encode(kept.getvalue()).decode()}"/>'


# The game's own 16x16 blocks (js/diamondback/atlas.js), next to each other in this order
BLOCKS = ("turf", "grass", "dirt", "stone", "copper", "iron", "gold", "diamond", "water", "lava", "obsidian", "crystal")


def world():
    """Diamondback: a diamond built from triangular pieces of the game's real blocks, from grass down to lava."""
    rows = [(17, (30, 50, 70)), (37, (10, 30, 50, 70, 90)), (55, (23.6, 41, 59, 76.4)), (73, (37.2, 50, 62.8)), (92, (50,))]
    made = [("turf", "grass", "turf", "turf", "grass", "turf"), ("dirt", "stone", "dirt", "stone", "dirt", "copper", "dirt"),
            ("water", "gold", "iron", "diamond", "water"), ("lava", "obsidian")]
    scale, sheet = 8, Image.open(Path(__file__).parent / "source/diamondback-blocks.png").convert("RGB")
    picture, lines = Image.new("RGBA", (80 * scale, 75 * scale)), ""
    for (y0, up), (y1, down), names in zip(rows, rows[1:], made, strict=False):
        # Each piece is cut out of a row of whole blocks
        high = round((y1 - y0) * scale)
        i = j = n = 0
        while i < len(up) - 1 or j < len(down) - 1:
            # The next piece hangs from above or stands below, whichever keeps the row even
            stands = i == len(up) - 1 or (j < len(down) - 1 and down[j + 1] + down[j] <= up[i + 1] + up[i])
            corners = [(up[i], y0), (down[j], y1), (down[j + 1], y1) if stands else (up[i + 1], y0)]
            at = BLOCKS.index(names[n]) * 16
            block = sheet.crop((at, 0, at + 16, 16)).resize((20 * scale, high), Image.NEAREST)
            row = Image.new("RGBA", picture.size)
            middle = round((sum(x for x, _ in corners) / 3 - 10) * scale)  # the middle of the block in the middle of the piece
            for x in (-30, -10, 10):
                row.paste(block, (middle + x * scale, round((y0 - 17) * scale)))
            shape = Image.new("L", picture.size)
            ImageDraw.Draw(shape).polygon([((x - 10) * scale, (y - 17) * scale) for x, y in corners], fill=255)
            picture.paste(row, (0, 0), shape)
            lines += path("M" + "L".join(f"{x} {y}" for x, y in corners) + "z", "none", INK, 1.1)
            i, j, n = i + (not stands), j + stands, n + 1
    return path("M30 17h40l20 20L50 92 10 37z", INK, INK, 9) + embed(picture.quantize(128), 10, 17, 80, 75) + lines


def pipe(x, y, h):
    return box(x, y, 16, h, INK, 2) + box(x + 2, y + 2, 12, h - 4, "#38c172", 1)


def invader(x, y, colour):
    rows = ("0100010", "0011100", "0110110", "1111111", "1011101", "0100010")
    return "".join(box(x + c * 2.8, y + r * 2.8, 2.9, 2.9, colour, 0) for r, row in enumerate(rows) for c, on in enumerate(row) if on == "1")


def card(x, y, turn, fill, inside=""):
    return f'<g transform="rotate({turn} {x + 14} {y + 19})">{box(x - 2, y - 2, 32, 42, INK, 6)}{box(x, y, 28, 38, fill, 4)}{inside}</g>'


def block(x, y, colour, size=13):
    return box(x, y, size, size, INK, 2) + box(x + 1, y + 1, size - 2, size - 2, colour, 2) + box(x + 3, y + 3, size - 6, 2.5, "#ffffff66", 1)


def ship(x, y, turn, colour):
    return f'<g transform="translate({x} {y}) rotate({turn})">{path("M0-15L11 12 0 6-11 12z", colour, INK, 3)}{gem(0, 1, 4)}</g>'


WAITING = ("diamondback",)  # not open to everyone yet: only a picture
GAMES = {  # two colours of the tile, and the scene
    "snake": (("#1f8a4c", "#0d4a2a"), snake("M20 72h34V48H28V28h38", (72, 28, 1)) + dot(76, 66, 8.5, INK) + dot(76, 66, 6.5, RED) + path("M76 59q1-5 5-6", "none", LIGHT, 3)),
    "tetris": (("#5b3fd6", "#2f1f86"), "".join(block(x, y, c) for x, y, c in ((37, 16, "#c77dff"), (50, 16, "#c77dff"), (63, 16, "#c77dff"), (50, 29, "#c77dff"), (18, 56, GOLD), (31, 56, GOLD), (18, 69, GOLD), (31, 69, GOLD),
               (44, 69, "#3ddc84"), (57, 69, "#3ddc84"), (70, 69, "#3ddc84"), (70, 56, "#3ddc84"), (57, 56, RED)))),
    "2048": (("#e08a2e", "#a24d12"), "".join(box(x, y, 30, 30, INK, 7) + box(x + 2, y + 2, 26, 26, c, 5) for x, y, c in ((18, 18, "#f7e3bd"), (52, 18, "#f4b860"), (18, 52, "#ef8354"), (52, 52, SNAKE)))
             + text(28.5, 26, 14, "2", INK) + text(62, 26, 14, "0", INK) + text(28, 60, 14, "4") + text(62.5, 60, 14, "8")),
    "pong": (("#2456b8", "#122b66"), path("M50 14v72", "none", "#ffffff55", 3).replace("/>", ' stroke-dasharray="5 8"/>') + box(15, 24, 11, 34, INK, 5) + box(17, 26, 7, 30, SNAKE, 3) + box(74, 44, 11, 34, INK, 5) + box(76, 46, 7, 30, RED, 3) + path("M34 70l14-13", "none", "#ffffff77", 3) + gem(58, 46, 10)),
    "breakout": (("#c23b7e", "#6d1a49"), "".join(box(x + 14, y, 22, 10, INK, 3) + box(x + 15.5, y + 1.5, 19, 7, c, 2) for y, c in ((16, GOLD), (28, "#ff9f45"), (40, "#7fe3ff")) for x in (0, 25, 50) if (x, y) != (25, 40)) + dot(52, 57, 6, INK) + dot(52, 57, 4, WHITE) + snake("M30 80h34", (68, 80, 1), 9)),
    "flappy": (("#37a8d8", "#1b6a97"), pipe(73, 4, 27) + pipe(73, 66, 30) + dot(22, 22, 6, "#ffffff55") + dot(30, 20, 8, "#ffffff55") + dot(39, 23, 6, "#ffffff55") + path("M5 44h7M3 53h8", "none", "#ffffffaa", 3) + logo("kenionek.png", 39, 50, 62, 380)),
    "invaders": (("#26265c", "#0f0f2e"), "".join(dot(x, y, 1.2, "#ffffffaa") for x, y in ((14, 50), (86, 20), (80, 60), (30, 62), (60, 12), (12, 14))) + invader(16, 20, "#8be8a0") + invader(40, 20, "#ff7bd5") + invader(64, 20, GOLD) + path("M50 66v-9M50 50v-3", "none", RED, 3.5) + path("M34 84v-7h10l6-7 6 7h10v7z", SNAKE, INK, 3)),
    "whack": (("#8a5a2b", "#4c2e12"), path("M20 78a30 10 0 0 0 60 0 30 10 0 0 0-60 0z", INK) + snake("M50 80V50", (50, 46, 1), 15) + path("M21 80q29 13 58 0-5 13-29 13t-29-13z", "#6b431d") + f'<g transform="rotate(-32 66 26)">{path("M66 26v30", "none", INK, 9)}{path("M66 26v30", "none", "#e6b877", 5)}{box(50, 12, 32, 18, INK, 5)}{box(52, 14, 28, 14, "#b9c4cc", 3)}</g>'),
    "memory": (("#1d9c93", "#0b524e"), card(18, 22, -9, "#3b5bdb", path("M26 41l6-8 6 8-6 8z", "#ffffff88")) + card(52, 34, 8, WHITE, gem(66, 53, 9))),
    "runner": (("#ef6a4c", "#97301a"), path("M8 80h84", "none", INK, 5) + path("M70 78V60M62 68q0 5 8 5M78 62q0 6-8 6", "none", INK, 9) + path("M70 78V60M62 68q0 5 8 5M78 62q0 6-8 6", "none", "#2fa84f", 5) + snake("M16 62q8-12 16-2t14-16", (50, 38, 1), 9) + path("M12 40h10M8 50h8", "none", "#ffffff88", 3)),
    "reaction": (("#e0b01c", "#8f6a06"), dot(50, 54, 30, INK) + dot(50, 54, 27, WHITE) + box(45, 13, 10, 10, INK, 3) + path("M74 26l5-5", "none", INK, 6) + path("M54 34L40 57h9l-3 18 16-25h-9z", RED, INK, 2.5)),
    "numberdrop": (("#3f7de0", "#1a3f86"), "".join(dot(x, y, 14, INK) + dot(x, y, 12, c) for x, y, c in ((30, 72, "#ff9f45"), (58, 72, SNAKE), (50, 30, RED))) + text(27, 66, 12, "7") + text(55, 66, 12, "3") + text(47, 24, 12, "5") + path("M50 48v8M45 52l5 5 5-5", "none", "#ffffffaa", 3)),
    "eggburst": (("#7ac043", "#3c7416"), path("M50 18c15 0 25 20 25 36a25 25 0 0 1-50 0c0-16 10-36 25-36z", "#fff4d6", INK, 4) + path("M27 50l8 7 7-8 8 9 8-9 7 8 8-7", "none", INK, 4) + dot(40, 34, 4, SNAKE) + dot(57, 30, 3, SNAKE) + dot(60, 42, 3.5, SNAKE) + path("M14 26l7 5M86 26l-7 5M12 78l8-4M88 78l-8-4", "none", GOLD, 4)),
    "crossing": (("#5a6b78", "#2b363e"), box(0, 28, 100, 44, "#39434b", 0) + path("M6 50h12M30 50h12M56 50h12M80 50h12", "none", "#ffffffaa", 4) + box(56, 31, 30, 15, INK, 5) + box(58, 33, 26, 11, RED, 3) + box(63, 34.5, 9, 8, GEM, 2) + snake("M34 90V74q0-8 6-10t6-10V40", (46, 32, -1), 10)),
    "newsquiz": (("#d8434a", "#7c1a20"), box(16, 20, 50, 62, INK, 5) + box(18.5, 22.5, 45, 57, WHITE, 3) + box(24, 29, 34, 7, INK, 1) + path("M25 45h15M25 53h15M25 61h32M25 69h24", "none", "#8b98a0", 3.5) + dot(68, 48, 19, INK) + dot(68, 48, 16.5, GOLD) + text(62.5, 38, 19, "?", INK)),
    "polypong": (("#7a3fd0", "#3c1a78"), path("M50 14l31 23-12 37H31L19 37z", "#ffffff18", "#ffffff66", 3) + path("M38 23L50 14l12 9", "none", INK, 9) + path("M38 23L50 14l12 9", "none", SNAKE, 5) + path("M77 49l-6 18", "none", INK, 9) + path("M77 49l-6 18", "none", RED, 5) + path("M23 49l6 18", "none", INK, 9) + path("M23 49l6 18", "none", GOLD, 5) + gem(50, 46, 10)),
    "swarm": (("#146c74", "#07343a"), snake("M14 26q12 12 24 2", (42, 25, 1), 7, "#ff8fab") + snake("M88 80q-12-12-24-2", (60, 81, -1), 7, GOLD) + snake("M20 74q6-26 26-20t26-18", (76, 32, 1), 12) + "".join(dot(x, y, 2.8, c) for x, y, c in ((60, 18, RED), (86, 52, GEM), (16, 48, GOLD), (40, 84, GEM)))),
    "turf": (("#2d8f86", "#124b46"), "".join(box(14 + c * 18, 14 + r * 18, 17, 17, k, 3) for r, row in enumerate(("ggrr", "gggr", "ygbb", "yybb")) for c, i in enumerate(row) for k in ({"g": SNAKE, "r": RED, "y": GOLD, "b": "#5aa9ff"}[i],)) + snake("M22 40h26V58", (48, 62, 1), 8)),
    "diamondback": (("#3a4a9f", "#141b45"), "".join(dot(x, y, 1.3, "#ffffffaa") for x, y in ((14, 16), (86, 18), (16, 70), (84, 66), (74, 84), (28, 86))) + world() + logo("mascot.png", 50, 45, 30, 260)),
    "arcade": (("#b8358f", "#5c1247"), ship(30, 34, 130, SNAKE) + ship(70, 66, -50, RED) + path("M43 45l5 4M52 53l5 4", "none", GOLD, 4) + dot(74, 24, 4, "#ffffff88") + dot(24, 76, 5, "#ffffff66")),
}


def soft(svg):
    """Qt doesn't know colours with their own transparency: write that apart."""
    return re.sub(r'(fill|stroke)="(#[0-9a-f]{6})([0-9a-f]{2})"', lambda m: f'{m[1]}="{m[2]}" {m[1]}-opacity="{int(m[3], 16) / 255:.2f}"', svg)


def main():
    known = json.loads((ROOT / "dsnakesos/control/games.json").read_text())
    if set(known) != set(GAMES) - set(WAITING):
        raise SystemExit(f"these differ from games.json: {set(known) ^ (set(GAMES) - set(WAITING))}")
    out = ROOT / "icons/hicolor/scalable/apps"
    out.mkdir(parents=True, exist_ok=True)
    for name, ((top, bottom), scene) in GAMES.items():
        (out / f"dsnakes-game-{name}.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="100" height="100" viewBox="0 0 100 100"><defs>'
            f'<linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>'
            f'</defs><rect width="100" height="100" rx="22" fill="url(#a)"/>{soft(scene)}</svg>\n')


if __name__ == "__main__":
    main()
