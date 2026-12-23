#!/usr/bin/env python3
"""Generates the "DSnakes Glass" Plasma style: flat, translucent panels with
large corners and a hairline edge. KWin blurs what is behind them. Anything not drawn here
falls back to Plasma's own Breeze."""
import json
from pathlib import Path

OUT = Path(__file__).parent.parent / "settings/rootfs/usr/share/plasma/desktoptheme/dsnakes-glass"
GLASS, RIM = "#141a17", ("#fff", 0.1)
W = 200  # drawing size; Plasma cuts it in nine and stretches the middle


def frame(radius, alpha, margin, prefix="", mask=False, shadow=0):
    r, w = radius, W
    names = {"topleft": (0, 0, r, r), "top": (r, 0, w - 2 * r, r), "topright": (w - r, 0, r, r),
             "left": (0, r, r, w - 2 * r), "center": (r, r, w - 2 * r, w - 2 * r), "right": (w - r, r, r, w - 2 * r),
             "bottomleft": (0, w - r, r, r), "bottom": (r, w - r, w - 2 * r, r), "bottomright": (w - r, w - r, r, r)}
    corner = {"topleft": (r, r), "topright": (w - r, r), "bottomleft": (r, w - r), "bottomright": (w - r, w - r)}
    out = []
    for name, (x, y, a, b) in names.items():
        top, bottom, left, right = "top" in name, "bottom" in name, "left" in name, "right" in name
        parts = [f'<rect x="{x}" y="{y}" width="{a}" height="{b}" fill="#000" fill-opacity="0"/>']  # fixes the slice size
        if name in corner:
            cx, cy = corner[name]
            ex, ey = (0 if left else w), (0 if top else w)
            sweep = 1 if (left == top) else 0
            shape = f"M{ex},{cy} A{r},{r} 0 0 {sweep} {cx},{ey} L{cx},{cy} Z"
            # The rim is a filled ring, not a stroke: strokes stick out of the
            # slice and leave visible seams.
            i = r - 1
            ix, iy = (1 if left else w - 1), (1 if top else w - 1)
            line = f"M{ex},{cy} A{r},{r} 0 0 {sweep} {cx},{ey} L{cx},{iy} A{i},{i} 0 0 {1 - sweep} {ix},{cy} Z"
        else:
            shape, line = f"M{x},{y} h{a} v{b} h-{a} Z", None
            if top:
                line = f"M{x},0 h{a} v1 h-{a} Z"
            elif bottom:
                line = f"M{x},{w - 1} h{a} v1 h-{a} Z"
            elif left:
                line = f"M0,{y} h1 v{b} h-1 Z"
            elif right:
                line = f"M{w - 1},{y} h1 v{b} h-1 Z"
        if mask:
            parts.append(f'<path d="{shape}" fill="#000"/>')
        else:
            fill = GLASS
            parts.append(f'<path d="{shape}" fill="{fill}" fill-opacity="{alpha}"/>')
            if line:
                                parts.append(f'<path d="{line}" fill="{RIM[0]}" fill-opacity="{RIM[1]}"/>')
        out.append(f'<g id="{prefix}{name}">{"".join(parts)}</g>')
    if not mask:
        for side, box in {"top": (90, 0, 20, margin), "bottom": (90, 0, 20, margin), "left": (0, 90, margin, 20), "right": (0, 90, margin, 20)}.items():
            out.append(f'<rect id="{prefix}hint-{side}-margin" x="{box[0]}" y="{box[1] + 260}" width="{box[2]}" height="{box[3]}" fill="#f0f"/>')
        out.append(f'<rect id="{prefix}hint-stretch-borders" x="230" y="260" width="4" height="4" fill="#0ff"/>')
    return "\n".join(out)


def shadow(size=30):
    """Soft shadow around the shape, as its own frame."""
    s, m, out = size, 40, []
    stops = '<stop offset="0" stop-color="#000" stop-opacity=".22"/><stop offset=".4" stop-color="#000" stop-opacity=".09"/><stop offset="1" stop-color="#000" stop-opacity="0"/>'
    defs = "".join(f'<linearGradient id="s{n}" x1="{a}" y1="{b}" x2="{c}" y2="{d}">{stops}</linearGradient>'
                   for n, a, b, c, d in (("t", 0, 1, 0, 0), ("b", 0, 0, 0, 1), ("l", 1, 0, 0, 0), ("r", 0, 0, 1, 0)))
    defs += "".join(f'<radialGradient id="s{n}" cx="{x}" cy="{y}" r="1">{stops}</radialGradient>'
                    for n, x, y in (("tl", 1, 1), ("tr", 0, 1), ("bl", 1, 0), ("br", 0, 0)))
    ox, oy = 300, 0
    for name, g, x, y, a, b in (("topleft", "tl", 0, 0, s, s), ("top", "t", s, 0, m, s), ("topright", "tr", s + m, 0, s, s),
                                ("left", "l", 0, s, s, m), ("right", "r", s + m, s, s, m),
                                ("bottomleft", "bl", 0, s + m, s, s), ("bottom", "b", s, s + m, m, s), ("bottomright", "br", s + m, s + m, s, s)):
        out.append(f'<rect id="shadow-{name}" x="{ox + x}" y="{oy + y}" width="{a}" height="{b}" fill="url(#s{g})"/>')
    out.append(f'<rect id="shadow-center" x="{ox + s}" y="{oy + s}" width="{m}" height="{m}" fill="#000" fill-opacity="0"/>')
    for side, a, b in (("top", 10, s), ("bottom", 10, s), ("left", s, 10), ("right", s, 10)):
        out.append(f'<rect id="shadow-hint-{side}-margin" x="{ox}" y="260" width="{a}" height="{b}" fill="#f0f"/>')
    return defs, "\n".join(out)


def svg(body, alpha, extra=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="320" viewBox="0 0 420 320">
<defs>
{extra}</defs>
{body}
</svg>
'''


def write(path, radius, alpha, margin, thick=False):
    defs, sh = shadow()
    body = frame(radius, alpha, margin) + "\n" + sh + '\n<g transform="translate(0 0)" opacity="0.01">' + frame(radius, 1, margin, "mask-", mask=True) + "</g>"
    if thick:
        for side, a, b in (("top", 10, 6), ("bottom", 10, 6), ("left", 10, 10), ("right", 10, 10)):
            body += f'\n<rect id="thick-hint-{side}-margin" x="360" y="280" width="{a}" height="{b}" fill="#f0f"/>'
        body += '\n<rect id="thick-center" x="380" y="280" width="4" height="4" fill="#000" fill-opacity="0"/>'
    path = OUT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg(body, alpha, defs))


def style(name, title, glass, rim="#fff", rim_alpha=0.1):
    global OUT, GLASS, RIM
    OUT, GLASS, RIM = OUT.parent / name, glass, (rim, rim_alpha)
    # Plasma picks the folder: translucent with blur, solid behind a maximised
    # window, opaque without any effects.
    for folder, menu, panel in (("", .93, .9), ("translucent/", .68, .58), ("solid/", .93, .88), ("opaque/", 1, 1)):
        write(f"{folder}dialogs/background.svg", 20, menu, 8)
        write(f"{folder}widgets/panel-background.svg", 18, panel, 4, thick=True)
        write(f"{folder}widgets/tooltip.svg", 12, menu, 6)
    write("widgets/background.svg", 20, .72, 12)
    (OUT / "metadata.json").write_text(json.dumps({
        "KPlugin": {"Authors": [{"Name": "DSnakes Network"}], "Description": "Frosted glass",
                    "Id": name, "License": "GPL-3.0-or-later", "Name": title, "Version": "1.0"},
        "X-Plasma-API": "5.0"}, indent=4) + "\n")
    (OUT / "plasmarc").write_text("[AdaptiveTransparency]\nenabled=true\n\n[BlurBehindEffect]\nenabled=true\n\n"
                                  "[ContrastEffect]\nenabled=true\ncontrast=0.9\nintensity=1.05\nsaturation=1.5\n")


if __name__ == "__main__":
    style("dsnakes-glass", "DSnakes Glass", "#141a17")
    style("dsnakes-glass-neon", "DSnakes Glass Neon", "#130d20", "#c77dff", 0.22)
    style("dsnakes-glass-ocean", "DSnakes Glass Ocean", "#0f1b1d")
    style("dsnakes-glass-diamond", "DSnakes Glass Diamond", "#0f161f", "#bfeaff", 0.14)
    style("dsnakes-glass-light", "DSnakes Glass Light", "#f4f8f5", "#000", 0.08)
