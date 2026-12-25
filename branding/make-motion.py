#!/usr/bin/env python3
"""Draws what moves and makes the sounds: the start-up animation (Plymouth and
the sign-in splash), the ribbons of the live wallpaper and the sound theme.
   make-motion.py [snake|ribbons|sounds]...     needs numpy, pillow, ffmpeg"""
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent.parent / "settings/rootfs/usr/share"
FRAMES, SIZE, K = 90, 300, 3  # three seconds at 30 a second; drawn three times larger


def diamond(d, cx, cy, s, glint):
    """Cut stone seen from the side; `glint` 0..1 moves a light over it."""
    top, mid, low = cy - 0.62 * s, cy - 0.22 * s, cy + 0.78 * s
    up = [(-0.52, top), (-0.18, top), (0.18, top), (0.52, top)]
    belt = [(-0.86, mid), (-0.34, mid), (0.34, mid), (0.86, mid)]
    p = lambda q: (cx + q[0] * s, q[1])  # noqa: E731
    tip = (cx, low)
    faces = [(up[0], belt[0], belt[1]), (up[0], belt[1], up[1]), (up[1], belt[1], belt[2], up[2]),
             (up[2], belt[2], up[3]), (up[3], belt[2], belt[3])]
    shades = [0.55, 0.85, 1.0, 0.75, 0.5, 0.45, 0.8, 0.35]
    faces += [(belt[0], belt[1]), (belt[1], belt[2]), (belt[2], belt[3])]
    for n, face in enumerate(faces):
        pts = [p(q) for q in face] + ([tip] if len(face) == 2 else [])
        middle = sum(q[0] for q in pts) / len(pts)
        light = shades[n] + 0.55 * math.exp(-((middle - cx) / s - (glint * 4 - 2)) ** 2 / 0.08)
        d.polygon(pts, fill=tuple(int(min(255, a + (b - a) * light)) for a, b in zip((38, 104, 128), (196, 244, 255))) + (255,))
    outline = [p(up[0]), p(up[3]), p(belt[3]), tip, p(belt[0]), p(up[0])]
    d.line(outline, fill=(230, 252, 255, 255), width=round(s * 0.035), joint="curve")


def snake_frame(n):
    w = SIZE * K
    turn = 2 * math.pi * n / FRAMES
    back, front = (Image.new("RGBA", (w, w)) for _ in range(2))
    body = []
    count, length = 260, 1.62 * math.pi
    for i in range(count):
        u = i / (count - 1)  # 0 tail .. 1 head
        a = turn - length * (1 - u)
        x, z = math.cos(a), math.sin(a)  # z > 0: in front of the stone
        wave = 0.035 * math.sin(9 * a - 2 * turn)
        thick = 0.012 + 0.058 * min(1, u * 2.2) ** 0.8
        px = w * (0.5 + 0.385 * x)
        py = w * (0.53 + 0.125 * z + 0.10 * x + wave * 0.5)
        r = w * thick * (0.86 + 0.16 * z)
        body.append((px, py, r, z, u))
    for px, py, r, z, u in body:
        d = ImageDraw.Draw(front if z > 0 else back)
        shade = 0.62 + 0.38 * (z + 1) / 2
        d.ellipse((px - r, py - r, px + r, py + r), fill=tuple(int(c * shade) for c in (34, 132, 62)) + (255,))
    for px, py, r, z, u in body:  # lit upper side
        d = ImageDraw.Draw(front if z > 0 else back)
        shade = 0.62 + 0.38 * (z + 1) / 2
        q, dy = r * 0.62, r * 0.26
        d.ellipse((px - q, py - dy - q, px + q, py - dy + q), fill=tuple(int(c * shade) for c in (92, 206, 104)) + (255,))
    for i in range(10, count - 24, 13):  # scales
        px, py, r, z, u = body[i]
        d, q = ImageDraw.Draw(front if z > 0 else back), r * 0.26
        d.polygon([(px, py - r * .75), (px + q, py - r * .32), (px, py + r * .1), (px - q, py - r * .32)], fill=tuple(int(c * (0.62 + 0.19 * (z + 1))) for c in (158, 236, 156)) + (255,))
    # Head: a bit wider than the body, looking where it goes
    (hx, hy, hr, hz, _), (bx, by, *_) = body[-1], body[-9]
    ang = math.atan2(hy - by, hx - bx)
    layer = front if hz > 0 else back
    d = ImageDraw.Draw(layer)

    def at(f, side):
        return hx + hr * (f * math.cos(ang) - side * math.sin(ang)), hy + hr * (f * math.sin(ang) + side * math.cos(ang))
    if n % 30 < 9:  # tongue
        d.line([at(1.9, 0), at(3.0, 0)], fill=(239, 83, 80, 255), width=round(hr * .22))
        d.line([at(3.5, -.4), at(3.0, 0), at(3.5, .4)], fill=(239, 83, 80, 255), width=round(hr * .18))
    shade = 0.62 + 0.38 * (hz + 1) / 2
    head = [at(-1.0, -.95), at(.2, -1.4), at(1.4, -.95), at(2.05, -.35), at(2.05, .35), at(1.4, .95), at(.2, 1.4), at(-1.0, .95)]
    d.polygon(head, fill=tuple(int(c * shade) for c in (70, 180, 88)) + (255,))
    d.line([*head, head[0]], fill=tuple(int(c * shade) for c in (34, 132, 62)) + (255,), width=round(hr * .2), joint="curve")
    for side in (-.72, .72):
        ex, ey = at(.75, side)
        q = hr * .34
        d.ellipse((ex - q, ey - q, ex + q, ey + q), fill=(255, 236, 130, 255))
        q *= .5
        d.ellipse((ex - q, ey - q, ex + q, ey + q), fill=(10, 20, 12, 255))
    stone = Image.new("RGBA", (w, w))
    diamond(ImageDraw.Draw(stone), w * .5, w * .5, w * .245, n / FRAMES * 1.6)
    out = Image.new("RGBA", (w, w))
    for part in (back, stone, front):
        out.alpha_composite(part)
    return out.resize((SIZE, SIZE), Image.LANCZOS)


def snake():
    out = ROOT / "plymouth/themes/dsnakesos"
    out.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGBA", (SIZE * 10, SIZE * 9))
    for n in range(FRAMES):
        frame = snake_frame(n)
        # 128 colours with their own transparency: a quarter of the size, looks the same
        small = frame.quantize(128, method=Image.Quantize.FASTOCTREE)
        small.save(out / f"throbber-{n + 1:04d}.png", optimize=True)
        sheet.alpha_composite(frame, (n % 10 * SIZE, n // 10 * SIZE))
    # What the password question of an encrypted disk is drawn with
    def part(name, size, draw):
        im = Image.new("RGBA", (size[0] * 4, size[1] * 4))
        draw(ImageDraw.Draw(im))
        im.resize(size, Image.LANCZOS).save(out / name, optimize=True)
    ink = (236, 239, 237, 255)
    part("entry.png", (305, 40), lambda d: d.rounded_rectangle((2, 2, 1217, 157), 78, fill=(28, 36, 31, 255), outline=(76, 175, 80, 255), width=6))
    part("bullet.png", (10, 10), lambda d: d.ellipse((2, 2, 37, 37), fill=ink))
    part("lock.png", (35, 40), lambda d: (d.arc((30, 6, 110, 110), 180, 360, fill=ink, width=16), d.rectangle((30, 56, 45, 80), fill=ink),
                                          d.rectangle((95, 56, 110, 80), fill=ink), d.rounded_rectangle((12, 72, 128, 154), 16, fill=ink)))
    part("capslock.png", (24, 28), lambda d: (d.polygon([(48, 8), (88, 56), (8, 56)], fill=ink), d.rectangle((30, 54, 66, 78), fill=ink), d.rectangle((30, 90, 66, 102), fill=ink)))
    part("keyboard.png", (36, 36), lambda d: (d.rounded_rectangle((6, 34, 138, 110), 12, outline=ink, width=8), d.line((40, 90, 104, 90), fill=ink, width=9),
                                              [d.ellipse((x, 54, x + 10, 64), fill=ink) for x in range(24, 120, 21)]))
    font = ImageFont.truetype("Inter-SemiBold.otf", 104)
    part("watermark.png", (180, 40), lambda d: d.text((360, 80), "DsnakesOS", font=font, fill=(190, 200, 194, 255), anchor="mm"))
    colours = "BackgroundStartColor=0x070c0a\nBackgroundEndColor=0x070c0a\nProgressBarBackgroundColor=0x26312b\nProgressBarForegroundColor=0x4caf50\n"
    modes = "".join(f"\n[{m}]\nUseEndAnimation=false\nUseFirmwareBackground=false\n" for m in ("boot-up", "shutdown", "reboot"))
    modes += "".join(f"\n[{m}]\nSuppressMessages=true\nProgressBarShowPercentComplete=true\nUseProgressBar=true\nTitle={t}...\nSubTitle=Do not turn off your computer\n"
                     for m, t in (("updates", "Installing updates"), ("system-upgrade", "Upgrading DsnakesOS"), ("firmware-upgrade", "Upgrading firmware"), ("system-reset", "Resetting DsnakesOS")))
    (out / "dsnakesos.plymouth").write_text(
        "[Plymouth Theme]\nName=DsnakesOS\nDescription=The snake around the diamond\nModuleName=two-step\n\n[two-step]\nFont=Inter 12\nTitleFont=Inter 26\n"
        "ImageDir=/usr/share/plymouth/themes/dsnakesos\nDialogHorizontalAlignment=.5\nDialogVerticalAlignment=.72\nTitleHorizontalAlignment=.5\nTitleVerticalAlignment=.2\n"
        "HorizontalAlignment=.5\nVerticalAlignment=.46\nWatermarkHorizontalAlignment=.5\nWatermarkVerticalAlignment=.94\nTransition=none\nTransitionDuration=0.0\n"
        + colours + "MessageBelowAnimation=true\n" + modes)
    splash = ROOT / "plasma/look-and-feel/org.dsnakes.windowsmode/contents/splash/images"
    splash.mkdir(parents=True, exist_ok=True)
    sheet.quantize(256, method=Image.Quantize.FASTOCTREE).save(splash / "snake.png", optimize=True)


def ribbons():
    """The wallpaper's ribbons one by one. Left and right edge meet, so each
    can slide on for ever."""
    from make_themes import RIBBONS
    for name, (_, colours) in RIBBONS.items():
        ribbon_set(name, colours)


def ribbon_set(name, colours):
    out = ROOT / "plasma/wallpapers/com.dsnakes.live/contents/images" / name
    out.mkdir(parents=True, exist_ok=True)
    w, h = 1920, 540  # shown over two screens' width
    yy, xx = np.mgrid[0:h, 0:w].astype("float32")
    x, y = xx / w * 2 * np.pi, yy / h
    for n, (base, swing, phase, width, power) in enumerate((
            (0.90, 0.20, 0.2, 0.34, 0.90), (0.78, 0.22, 1.1, 0.22, 0.80), (0.68, 0.20, 1.9, 0.15, 0.75),
            (0.58, 0.17, 2.6, 0.10, 0.62), (0.52, 0.15, 3.2, 0.06, 0.42))):
        mid = base + swing * np.sin(x * 1 + phase) * .7 + swing * .35 * np.sin(2 * x + 2.3 * phase)
        body = width * (0.65 + 0.35 * np.sin(x + phase + 1))
        d = (y - mid) / body
        light = np.where(d < 0, np.exp(-(d / 0.06) ** 2), np.exp(-np.abs(d) * 1.9)) * power
        noise = np.random.default_rng(n).random((h, w)) - .5  # hides the steps in long soft fades
        rgba = np.empty((h, w, 4), "uint8")
        rgba[..., :3] = colours[n]
        rgba[..., 3] = np.clip(light * 255 + noise, 0, 255)
        Image.fromarray(rgba).save(out / f"ribbon{n}.png", optimize=True)


# --- sounds -----------------------------------------------------------------
RATE = 48000


def tone(freq, length, start=0.0, level=1.0, soft=0.006, kind="glass"):
    """One struck note: a few partials that die away, the high ones first."""
    t = np.arange(int(RATE * length)) / RATE
    parts = {"glass": ((1, 1, 1), (2.0, .35, 1.8), (3.01, .16, 3), (5.4, .06, 5)),
             "wood": ((1, 1, 1), (2.8, .3, 4), (5.1, .1, 8)),
             "low": ((1, 1, 1), (2, .5, 1.4), (3, .2, 2.2))}[kind]
    wave = sum(a * np.sin(2 * np.pi * freq * m * t) * np.exp(-t * q * 4.6 / length) for m, a, q in parts)
    return start, wave * np.minimum(1, t / soft) * np.minimum(1, (length - t) / .02) * level


def hiss(length, start=0.0, level=.2, up=True):
    """The snake: filtered noise that swells."""
    n = int(RATE * length)
    spec = np.fft.rfft(np.random.default_rng(7).standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / RATE)
    noise = np.fft.irfft(spec * np.exp(-((f - 6200) / 1900) ** 2), n)
    shape = np.linspace(0, 1, n) ** (1.4 if up else .5)
    return start, noise / np.abs(noise).max() * np.sin(np.pi * shape) ** 2 * level


def mix(notes, name, loud=.5, folder="sounds/dsnakes/stereo"):
    end = max(int(s * RATE) + len(w) for s, w in notes) + int(.35 * RATE)
    out = np.zeros((end, 2))
    for n, (s, w) in enumerate(notes):
        pan, i = .5 + .16 * (-1) ** n, int(s * RATE)
        out[i:i + len(w), 0] += w * (1 - pan) * 2
        out[i:i + len(w), 1] += w * pan * 2
    for delay, gain in ((.061, .20), (.113, .13), (.181, .08), (.263, .05)):  # a small room
        k = int(delay * RATE)
        out[k:] += out[:-k, ::-1] * gain
    out *= loud / np.abs(out).max()
    folder = ROOT / folder
    folder.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", "2", "-i", "-", "-map_metadata", "-1",
                    "-fflags", "+bitexact", "-flags:a", "+bitexact", "-c:a", "libvorbis", "-q:a", "5", str(folder / f"{name}.oga")],
                   input=out.astype("<f4").tobytes(), check=True)


def sounds():
    D4, E4, A4, B4, D5, E5, Fs5, A5, B5, D6, Fs6 = 293.7, 329.6, 440, 493.9, 587.3, 659.3, 740, 880, 987.8, 1174.7, 1480
    mix([hiss(.7, 0, .14), tone(D4, 1.9, .30, .7, kind="low"), tone(A4, 1.7, .42, .6), tone(D5, 1.6, .56, .6), tone(Fs5, 1.6, .70, .55), tone(A5, 1.9, .86, .5)], "desktop-login", .55)
    mix([tone(A5, 1.0, 0, .5), tone(Fs5, 1.0, .13, .5), tone(D5, 1.1, .26, .55), tone(D4, 1.5, .40, .6, kind="low"), hiss(.6, .35, .08, False)], "desktop-logout", .45)
    mix([tone(D5, .5, 0, .6), tone(A5, .8, .09, .6)], "message-new-instant", .42)
    mix([tone(D5, .5, 0, .6), tone(Fs5, .5, .08, .5), tone(A5, .8, .16, .5)], "message-new-email", .42)
    mix([tone(A5, .28, 0, .5), tone(D6, .4, .05, .4)], "message-sent-instant", .3)
    mix([tone(n, .9, start + k * .16, .55) for start in (0, .8) for k, n in enumerate((D5, Fs5, A5, D6))] + [tone(D4, 1.4, start, .35, kind="low") for start in (0, .8)], "phone-incoming-call", .5)
    mix([tone(A4, .5, 0, .6), tone(D5, .8, .10, .6)], "message-attention", .45)
    mix([tone(D5, .4, 0, .5, kind="wood"), tone(A5, .7, .07, .5)], "message-contact-in", .35)
    mix([tone(A5, .4, 0, .5, kind="wood"), tone(D5, .7, .07, .5)], "message-contact-out", .35)
    mix([tone(E5, .5, 0, .6), tone(B5, .6, .06, .35)], "dialog-information", .38)
    mix([tone(D5, .4, 0, .6), tone(E5, .7, .10, .6)], "dialog-question", .38)
    mix([tone(E5, .4, 0, .6), tone(B4, .8, .11, .7)], "dialog-warning", .45)
    mix([tone(D4, .35, 0, .8, kind="low"), tone(D4 * .944, .8, .13, .9, kind="low")], "dialog-error", .5)
    mix([tone(D4, .3, 0, .8, kind="low"), tone(D4, .3, .13, .8, kind="low"), tone(D4 * .84, .9, .26, .9, kind="low")], "dialog-error-serious", .5)
    mix([tone(D5, .5, 0, .5), tone(A5, .5, .09, .5), tone(D6, 1.0, .18, .5)], "completion-success", .42)
    mix([tone(E5, .4, 0, .5), tone(A4, .9, .12, .7)], "completion-fail", .42)
    mix([tone(D5, .25, 0, .6, kind="wood"), tone(A5, .4, .08, .5, kind="wood")], "device-added", .38)
    mix([tone(A5, .25, 0, .6, kind="wood"), tone(D5, .4, .08, .5, kind="wood")], "device-removed", .38)
    mix([tone(D5, .3, 0, .6), tone(D6, .7, .07, .4)], "power-plug", .36)
    mix([tone(D6, .3, 0, .4), tone(D5, .7, .07, .6)], "power-unplug", .36)
    mix([tone(A4, .4, 0, .7), tone(E4, .4, .16, .7), tone(A4, .4, .5, .7), tone(E4, .7, .66, .7)], "battery-low", .45)
    mix([tone(B4, .16, 0, .7, kind="wood")], "bell", .3)
    mix([tone(A5, .13, 0, .7, kind="wood")], "audio-volume-change", .28)
    mix([hiss(.42, 0, .5, False), tone(D4, .3, .20, .3, kind="low")], "trash-empty", .3)
    mix([tone(D5, .3, 0, .6), tone(Fs5, .3, .1, .6), tone(A5, .3, .2, .6), tone(D6, .4, .3, .6), tone(Fs6, 1.1, .4, .5)], "game-over-winner", .45)
    mix([tone(D5, .35, 0, .6), tone(A4, .35, .14, .6), tone(D4, 1.0, .28, .8, kind="low")], "game-over-loser", .45)
    folder = ROOT / "sounds/dsnakes"
    alias = {"bell-window-system": "bell", "dialog-error-critical": "dialog-error-serious", "dialog-warning-auth": "dialog-warning",
             "battery-caution": "battery-low", "message-highlight": "message-attention", "outcome-success": "completion-success",
             "outcome-failure": "completion-fail", "service-login": "message-contact-in", "service-logout": "message-contact-out",
             "theme-demo": "desktop-login", "completion-partial": "dialog-warning"}
    for name, real in alias.items():
        link = folder / f"stereo/{name}.oga"
        link.unlink(missing_ok=True)
        link.symlink_to(f"{real}.oga")
    (folder / "index.theme").write_text("[Sound Theme]\nName=DSnakes\nComment=Short glass notes and a snake\nInherits=ocean,freedesktop\nDirectories=stereo\n\n[stereo]\nOutputProfile=stereo\n")


def hit(at, level, low, high, length=.03, seed=0):
    """A short burst of noise: a clap or a stick on a drum."""
    n = int(RATE * length)
    f = np.fft.rfftfreq(n, 1 / RATE)
    noise = np.fft.irfft(np.fft.rfft(np.random.default_rng(seed).standard_normal(n)) * ((f > low) & (f < high)), n)
    return at, noise / np.abs(noise).max() * np.exp(-np.arange(n) / n * 5) * level


def brass(freq, length, start=0.0, level=1.0, fall=0.0):
    t = np.arange(int(RATE * length)) / RATE
    pitch = freq * (1 - fall * (t / length) ** 2) * (1 + .006 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t * 3))
    turn = 2 * np.pi * np.cumsum(pitch) / RATE
    wave = sum(np.sin(turn * m) / m ** 1.15 for m in range(1, 13))
    return start, wave * np.minimum(1, t / .025) * np.minimum(1, (length - t) / .07) * level * .5


def live():
    """The buttons of DSnakes Live."""
    where, dice = "dsnakesos/live-sounds", np.random.default_rng(3)
    C4, C5, E5, G5, C6 = 261.6, 523.3, 659.3, 784, 1046.5
    claps = np.sort(dice.beta(1.6, 2.4, 420) * 2.9)
    mix([hit(t, dice.uniform(.25, 1), dice.uniform(500, 900), dice.uniform(2400, 5200), dice.uniform(.02, .045), n) for n, t in enumerate(claps)], "applause", .5, where)
    mix([brass(f, .16, 0, .8) for f in (C5, E5, G5)] + [brass(f, 1.0, .2, .8) for f in (C5, E5, G5, C6)], "tada", .5, where)
    beats = np.arange(0, 1.7, .036)
    mix([hit(t, .25 + .75 * t / 1.7, 120, 3800, .06, n) for n, t in enumerate(beats)] + [hit(1.76, 1.6, 60, 9000, .7, 99), tone(110, .5, 1.76, 1.2, kind="low")], "drumroll", .55, where)
    mix([brass(f, length, start, 1) for start, length in ((0, .13), (.17, .13), (.34, .75)) for f in (440, 466.2, 587.3)], "horn", .42, where)
    mix([brass(C4 * r, .32, n * .36, .9) for n, r in enumerate((1.189, 1.122, 1.059))] + [brass(C4, 1.0, 1.08, 1, .08)], "fail", .5, where)
    mix([tone(1318.5, 1.3, 0, 1), tone(1760, 1.5, .09, .7)], "ding", .5, where)


if __name__ == "__main__":
    for part in sys.argv[1:] or ("snake", "ribbons", "sounds", "live"):
        {"snake": snake, "ribbons": ribbons, "sounds": sounds, "live": live}[part]()
