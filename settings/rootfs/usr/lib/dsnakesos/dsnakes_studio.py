"""The studio of DSnakes Live: scenes, the things in them, and how our own cards
(text, backgrounds, countdown, clock, chat) are drawn. No window in here."""
import copy
import json
import os
import shutil
import struct
import subprocess
import uuid

import dsnakes_account as account
from dsnakes_words import tr
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QIcon, QImage, QLinearGradient, QPainter, QPainterPath, QPen, QRadialGradient

FILE = os.path.join(account.CONFIG, "studio.json")  # never holds the key of your stream
PICTURES = os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share"), "dsnakesos", "live")
WIDE = 16 / 9
LIVE = ("screen", "camera")
CARDS = ("picture", "text", "backdrop", "countdown", "clock", "chat", "poll", "goal")
SHAPES = ("", "round", "square", "circle")
COUNTS = ("viewers", "messages", "hand")
STYLES = ("plate", "plain", "neon", "banner")
# glow, night, light
THEMES = {"green": ("#1d7a45", "#060d0a", "#5fe08a"), "blue": ("#1a5fa8", "#060a14", "#62c4ff"), "pink": ("#a8286e", "#12060e", "#ff7ac0"), "dark": ("#30363a", "#08090a", "#e8eeea")}
RATIO = {"screen": WIDE, "camera": WIDE, "backdrop": WIDE, "countdown": 3.0, "clock": 3.0, "chat": 0.75, "poll": 1.45, "goal": 4.3}
SHAPED = {"square": 1.0, "circle": 1.0}
SCENES, ITEMS = 12, 20


def new(kind):
    return f"{kind}-{uuid.uuid4().hex[:8]}"


def put(source, x=0, y=0, w=1, see=1.0):
    return {"source": source, "x": x, "y": y, "w": w, "see": see}


def number(value, low, high, other):
    try:
        return max(low, min(high, float(value)))
    except (TypeError, ValueError):
        return other


def template(kind):
    """Scenes to start with; everything in them can be changed."""
    screen, camera, soon, brb, talk, timer, chat, name = (new(k) for k in ("screen", "camera", "backdrop", "backdrop", "backdrop", "countdown", "chat", "text"))
    circle = kind == "gaming"
    sources = {
        screen: {"kind": "screen", "off": True}, camera: {"kind": "camera", "device": "", "off": True, "shape": "circle" if circle else "round", "mirror": True},
        soon: {"kind": "backdrop", "title": tr("Starting soon"), "logo": True}, brb: {"kind": "backdrop", "title": tr("Back in a moment"), "logo": True},
        talk: {"kind": "backdrop", "title": "", "logo": False}, timer: {"kind": "countdown", "minutes": 5, "next": False}, chat: {"kind": "chat"},
        name: {"kind": "text", "text": tr("Your name"), "style": "banner"}}
    begin = {"name": tr("Starting soon"), "items": [put(soon), put(timer, 0.36, 0.74, 0.28)]}
    pause = {"name": tr("Break"), "role": "break", "hush": True, "items": [put(brb)]}
    corner = put(camera, 0.82, 0.68, 0.16) if circle else put(camera, 0.74, 0.7, 0.24)
    middle = {
        "gaming": [{"name": tr("Game"), "items": [put(screen), corner]}, {"name": tr("Chatting"), "items": [put(talk), put(camera, 0.06, 0.1, 0.45), put(chat, 0.66, 0.08, 0.3)]}],
        "talk": [{"name": tr("Chatting"), "items": [put(talk), put(camera, 0.05, 0.12, 0.58), put(name, 0.07, 0.8, 0.26), put(chat, 0.67, 0.08, 0.29)]},
                 {"name": tr("Look at this"), "items": [put(talk), put(screen, 0.03, 0.05, 0.7), put(camera, 0.75, 0.05, 0.22), put(chat, 0.75, 0.32, 0.22)]}],
        "learn": [{"name": tr("Explaining"), "items": [put(talk), put(camera, 0.12, 0.1, 0.76), put(name, 0.14, 0.78, 0.28)]}, {"name": tr("My screen"), "items": [put(screen), corner]}],
        "music": [{"name": tr("Music"), "items": [put(talk), put(camera, 0.12, 0.06, 0.76), put(name, 0.14, 0.76, 0.3)]}, {"name": tr("My screen"), "items": [put(screen), corner]}],
        "empty": [{"name": tr("Scene") + " 1", "items": []}]}
    middle = middle.get(kind, middle["empty"])
    scenes = middle if kind == "empty" else [begin, *middle, pause]
    for one in scenes:
        one["id"] = new("scene")
    used = {i["source"] for one in scenes for i in one["items"]}
    return clean({"theme": "green", "scenes": scenes, "current": middle[0]["id"], "sources": {k: v for k, v in sources.items() if k in used}})


def clean(data):
    """Only what we know, whatever is in the file."""
    out = {"theme": data.get("theme") if data.get("theme") in THEMES else "green", "scenes": [], "sources": {}, "current": ""}
    for name, s in (data.get("sources") or {}).items():
        kind = s.get("kind")
        if kind not in LIVE + CARDS or not name.startswith(kind + "-") or not name.replace("-", "").isalnum():
            continue
        one = {"kind": kind, "off": bool(s.get("off")), "ratio": number(s.get("ratio"), 0.05, 20, RATIO.get(kind, WIDE))}
        if kind in LIVE:
            one["cut"] = {k: number((s.get("cut") or {}).get(k), 0, 0.45, 0) for k in ("left", "right", "top", "bottom")}
        if kind == "screen":
            one["token"] = str(s.get("token") or "")[:200]
        elif kind == "camera":
            one.update(device=str(s.get("device") or "")[:60], label=str(s.get("label") or "")[:80], shape=s.get("shape") if s.get("shape") in SHAPES else "", mirror=bool(s.get("mirror")),
                       bright=number(s.get("bright"), -0.5, 0.5, 0), contrast=number(s.get("contrast"), 0.5, 1.6, 1), colour=number(s.get("colour"), 0, 2, 1))
        elif kind == "picture":
            one.update(file=os.path.basename(str(s.get("file") or "")), label=str(s.get("label") or "")[:80])
        elif kind == "text":
            one.update(text=str(s.get("text") or "")[:200], style=s.get("style") if s.get("style") in STYLES else "plate")
        elif kind == "backdrop":
            one.update(title=str(s.get("title") or "")[:80], logo=bool(s.get("logo")))
        elif kind == "countdown":
            one.update(minutes=round(number(s.get("minutes"), 1, 60, 5)), next=bool(s.get("next")))
        elif kind == "poll":
            one.update(text=str(s.get("text") or "")[:80], **{f"option{n}": str(s.get(f"option{n}") or "")[:40] for n in (1, 2, 3, 4)})
        elif kind == "goal":
            one.update(text=str(s.get("text") or "")[:60], count=s.get("count") if s.get("count") in COUNTS else "viewers", target=round(number(s.get("target"), 1, 1000000, 10)), have=round(number(s.get("have"), 0, 1000000, 0)))
        out["sources"][name] = one
    for scene in (data.get("scenes") or [])[:SCENES]:
        items, seen = [], set()
        for i in scene.get("items") or []:
            if i.get("source") in out["sources"] and i["source"] not in seen:
                seen.add(i["source"])
                items.append(put(i["source"], number(i.get("x"), 0, 1, 0), number(i.get("y"), 0, 1, 0), number(i.get("w"), 0.03, 1, 0.5), number(i.get("see"), 0.1, 1, 1)))
        out["scenes"].append({"id": str(scene.get("id") or new("scene")), "name": str(scene.get("name") or tr("Scene"))[:40], "hush": bool(scene.get("hush")),
                              "role": "break" if scene.get("role") == "break" else "", "items": items[:ITEMS]})
    if not out["scenes"]:
        out["scenes"].append({"id": new("scene"), "name": tr("Scene") + " 1", "hush": False, "role": "", "items": []})
    ids = [s["id"] for s in out["scenes"]]
    out["current"] = data.get("current") if data.get("current") in ids else ids[0]
    used = {i["source"] for s in out["scenes"] for i in s["items"]}
    out["sources"] = {k: v for k, v in out["sources"].items() if k in used}
    return out


def load():
    """Your studio of last time, or nothing."""
    try:
        with open(FILE, encoding="utf-8") as f:
            studio = clean(json.load(f))
    except (OSError, ValueError, AttributeError, TypeError):
        return None
    for source in studio["sources"].values():
        if source["kind"] == "screen" and not source["token"]:
            source["off"] = True  # KDE would ask right away; first you press the button
    kept = {s.get("file") for s in studio["sources"].values()}
    for name in os.listdir(PICTURES) if os.path.isdir(PICTURES) else []:
        if name not in kept and name.startswith("picture-"):  # our own copies that nothing uses any more
            os.unlink(os.path.join(PICTURES, name))
    return studio


def save(studio):
    account._write_private(FILE, json.dumps(studio))


def keep_picture(path, name):
    """Our own copy: moving or deleting the file later is no problem."""
    image = QImage(path)
    if image.isNull():
        return None
    if max(image.width(), image.height()) > 1920:
        image = image.scaled(1920, 1920, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
    os.makedirs(PICTURES, exist_ok=True)
    file = name + ".png"
    return (file, image.width() / image.height()) if image.save(os.path.join(PICTURES, file)) else None


# --- one click puts things in their place ---------------------------------------

LAYOUTS = ("full", "top-left", "top-right", "bottom-left", "bottom-right", "side", "big-camera")


def arrange(scene, sources, how):
    """The screen and the camera of this scene; the rest stays where it is."""
    def first(*kinds):
        return next((i for i in scene["items"] if sources[i["source"]]["kind"] in kinds), None)

    def high(item, w):
        return w * WIDE / sources[item["source"]]["ratio"]
    main, camera = first("screen") or first("picture"), first("camera")
    if how == "big-camera" and camera:
        camera.update(x=0, y=0, w=1)
        if main:
            main.update(w=0.3, x=0.68, y=1 - high(main, 0.3) - 0.035)
    elif how == "side" and main and camera:
        main.update(w=0.66, x=0.02, y=max(0, (1 - high(main, 0.66)) / 2))
        w = min(0.28, 0.8 / high(camera, 1))
        camera.update(w=w, x=0.7 + (0.28 - w) / 2, y=(1 - high(camera, w)) / 2)
    elif how in LAYOUTS:
        if main:
            main.update(x=0, y=0, w=1)
        if camera and how != "full":
            w = min(0.24, 0.3 / high(camera, 1))
            camera.update(w=w, x=0.02 if "left" in how else 0.98 - w, y=0.035 if "top" in how else 0.965 - high(camera, w))
        elif camera and main:
            scene["items"].remove(camera)
    if main and camera and camera in scene["items"]:  # the small one on top
        front, back = (main, camera) if how == "big-camera" else (camera, main)
        items = scene["items"]
        if items.index(front) < items.index(back):
            items.remove(front)
            items.insert(items.index(back) + 1, front)


class History:
    """Undo. Changes of one drag or slider count as one."""
    def __init__(self):
        self.past, self.last = [], None

    def before(self, studio, what, now):
        if self.last and self.last[0] == what and now - self.last[1] < 1.5:
            self.last = (what, now)
            return
        self.last = (what, now)
        self.past = [*self.past[-39:], copy.deepcopy(studio)]

    def back(self):
        self.last = None
        return self.past.pop() if self.past else None


# --- drawing --------------------------------------------------------------------

def font(size, weight=QFont.Weight.DemiBold):
    f = QFont("Inter")
    f.setPixelSize(size)
    f.setWeight(weight)
    f.setFeature(QFont.Tag("tnum"), 1)  # numbers that don't dance
    return f


def blank(w, h):
    image = QImage(w, h, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(Qt.GlobalColor.transparent)
    return image


def painter(image):
    p = QPainter(image)
    p.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform | QPainter.RenderHint.TextAntialiasing)
    return p


def plate(p, rect, round_=30, dark=205):
    path = QPainterPath()
    path.addRoundedRect(rect, round_, round_)
    p.fillPath(path, QColor(8, 14, 12, dark))


def draw_text(text, style, theme):
    _glow, _night, light = map(QColor, THEMES[theme])
    f, wrap = font(76), Qt.TextFlag.TextWordWrap
    size = QFontMetricsF(f).boundingRect(QRectF(0, 0, 1600, 1000), wrap, text).size()
    image = blank(int(size.width()) + 130, int(size.height()) + 60)
    where = QRectF(65, 30, size.width() + 2, size.height() + 2)
    with painter(image) as p:
        p.setFont(f)
        if style in ("plate", "banner"):
            plate(p, QRectF(image.rect()), 14 if style == "banner" else 34)
        if style == "banner":
            line = QPainterPath()
            line.addRoundedRect(QRectF(0, 0, 18, image.height()), 6, 6)
            p.fillPath(line, light)
        if style == "neon":
            for wide, seen in ((26, 30), (16, 55), (8, 110)):
                outline(p, f, where, text, QPen(QColor(light.red(), light.green(), light.blue(), seen), wide, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        elif style == "plain":
            outline(p, f, where, text, QPen(QColor(0, 0, 0, 210), 11, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        p.setPen(QColor("white"))
        p.drawText(where, wrap, text)
    return image


def outline(p, f, where, text, pen):
    """The same words as thick lines, for an edge or a glow."""
    from PySide6.QtGui import QTextLayout, QTextOption
    option = QTextOption()
    option.setWrapMode(QTextOption.WrapMode.WordWrap)
    y = where.top()
    for part in text.split("\n"):
        layout = QTextLayout(part, f)
        layout.setTextOption(option)
        layout.beginLayout()
        while (line := layout.createLine()).isValid():
            line.setLineWidth(where.width())
            path = QPainterPath()
            path.addText(QPointF(where.left(), y + line.ascent()), f, part[line.textStart():line.textStart() + line.textLength()].rstrip())
            p.strokePath(path, pen)
            y += line.height()
        layout.endLayout()


def draw_backdrop(title, logo, theme):
    glow, night, light = map(QColor, THEMES[theme])
    image = QImage(1280, 720, QImage.Format.Format_RGBA8888)
    with painter(image) as p:
        p.fillRect(image.rect(), night)
        spot = QRadialGradient(QPointF(640, 260), 820)
        spot.setColorAt(0, QColor(glow.red(), glow.green(), glow.blue(), 190))
        spot.setColorAt(1, QColor(glow.red(), glow.green(), glow.blue(), 0))
        p.fillRect(image.rect(), spot)
        for n, (y, bend, seen) in enumerate(((560, 90, 60), (600, -70, 75), (650, 60, 95))):  # our ribbons
            wave = QPainterPath(QPointF(0, y))
            wave.cubicTo(QPointF(320, y - bend), QPointF(640, y + bend), QPointF(1280, y - 70 + n * 20))
            wave.lineTo(1280, 720)
            wave.lineTo(0, 720)
            shine = QLinearGradient(0, y - 80, 0, 720)
            shine.setColorAt(0, QColor(light.red(), light.green(), light.blue(), seen))
            shine.setColorAt(1, QColor(night.red(), night.green(), night.blue(), 200))
            p.fillPath(wave, shine)
        if logo:
            p.drawPixmap(530, 96, 220, 220, QIcon.fromTheme("dsnakes").pixmap(256, 256))
        if title:
            f = font(72)
            while QFontMetricsF(f).horizontalAdvance(title) > 1160 and f.pixelSize() > 26:
                f.setPixelSize(f.pixelSize() - 4)
            p.setFont(f)
            p.setPen(QColor("white"))
            p.drawText(QRectF(40, 340 if logo else 260, 1200, 130), Qt.AlignmentFlag.AlignCenter, title)
    return image


def draw_numbers(text, theme):
    image = blank(600, 200)
    with painter(image) as p:
        plate(p, QRectF(image.rect()), 44, 170)
        p.setFont(font(132))
        p.setPen(QColor("white") if theme == "dark" else QColor(THEMES[theme][2]))
        p.drawText(QRectF(image.rect()), Qt.AlignmentFlag.AlignCenter, text)
    return image


def options(source):
    return [source[f"option{n}"] for n in (1, 2, 3, 4) if source[f"option{n}"].strip()]


def fitting(text, size, width):
    f = font(size)
    while QFontMetricsF(f).horizontalAdvance(text) > width and f.pixelSize() > size * 0.6:
        f.setPixelSize(f.pixelSize() - 2)
    return f, QFontMetricsF(f).elidedText(text, Qt.TextElideMode.ElideRight, width)


def draw_poll(question, answers, votes, theme):
    """How many voted for what; viewers write the number in the chat."""
    image = blank(760, 178 + 88 * len(answers))
    light, every, left = QColor(THEMES[theme][2]), sum(votes), Qt.AlignmentFlag.AlignVCenter
    with painter(image) as p:
        plate(p, QRectF(image.rect()), 34)
        f, words = fitting(question, 42, 690)
        p.setFont(f)
        p.setPen(QColor("white"))
        p.drawText(QRectF(35, 24, 690, 60), left, words)
        for n, answer in enumerate(answers):
            y, share = 98 + 88 * n, votes[n] / every if every else 0
            for wide, seen in ((690, 34), (690 * share, 120)):
                if wide > 1:
                    bar = QPainterPath()
                    bar.addRoundedRect(QRectF(35, y, max(wide, 28), 74), 14, 14)
                    p.fillPath(bar, QColor(light.red(), light.green(), light.blue(), seen))
            p.setFont(font(38))
            p.setPen(light)
            p.drawText(QRectF(55, y, 40, 74), left, str(n + 1))
            p.setPen(QColor("white"))
            p.drawText(QRectF(580, y, 125, 74), left | Qt.AlignmentFlag.AlignRight, f"{round(share * 100)}%")
            f, words = fitting(answer, 34, 460)
            p.setFont(f)
            p.drawText(QRectF(105, y, 465, 74), left, words)
        p.setFont(font(26, QFont.Weight.Medium))
        p.setPen(QColor(255, 255, 255, 190))
        p.drawText(QRectF(35, 98 + 88 * len(answers), 690, 60), left, tr("Write the number in the chat") + f"  ·  {tr('Votes')}: {every}")
    return image


def draw_goal(text, have, target, theme):
    image = blank(860, 200)
    light = QColor(THEMES[theme][2])
    with painter(image) as p:
        plate(p, QRectF(image.rect()), 34)
        p.setPen(QColor("white"))
        p.setFont(font(42))
        count = f"{have} / {target}"
        wide = QFontMetricsF(p.font()).horizontalAdvance(count) + 10
        p.drawText(QRectF(820 - wide, 28, wide, 56), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, count)
        f, words = fitting(text, 42, 760 - wide)
        p.setFont(f)
        p.drawText(QRectF(40, 28, 780 - wide, 56), Qt.AlignmentFlag.AlignVCenter, words)
        for w, seen in ((780, 50), (780 * min(1, have / target), 255)):
            if w > 1:
                bar = QPainterPath()
                bar.addRoundedRect(QRectF(40, 110, max(w, 44), 44), 22, 22)
                p.fillPath(bar, QColor(light.red(), light.green(), light.blue(), seen))
    return image


def draw_chat(messages, theme):
    """The newest at the bottom; what doesn't fit falls off at the top."""
    image = blank(540, 720)
    light = QColor(THEMES[theme][2])
    wrap = Qt.TextFlag.TextWordWrap | Qt.TextFlag.TextWrapAnywhere
    who, words = font(25), font(27, QFont.Weight.Medium)
    y = 716.0
    with painter(image) as p:
        for m in reversed(messages[-12:]):
            high = QFontMetricsF(words).boundingRect(QRectF(0, 0, 492, 400), wrap, m["text"]).height()
            y -= high + 62
            if y < 0:
                break
            plate(p, QRectF(2, y, 536, high + 54), 20, 190)
            p.setFont(who)
            p.setPen(light)
            p.drawText(QRectF(24, y + 10, 492, 32), Qt.AlignmentFlag.AlignVCenter, QFontMetricsF(who).elidedText(m["name"], Qt.TextElideMode.ElideRight, 492))
            p.setFont(words)
            p.setPen(QColor("white"))
            p.drawText(QRectF(24, y + 42, 492, high + 2), wrap, m["text"])
    return image


def write_card(image, path):
    """For the engine: width, height and the plain pixels."""
    image = image.convertToFormat(QImage.Format.Format_RGBA8888)
    width, height = image.width(), image.height()
    with open(path + ".new", "wb") as f:
        f.write(struct.pack(">II", width, height))
        f.write(bytes(image.constBits())[:width * height * 4])
    os.replace(path + ".new", path)
    return width / height


# --- what is in this PC -----------------------------------------------------------

def cameras():
    out, folder = [], "/sys/class/video4linux"
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        def read(what, name=name):
            try:
                with open(f"{folder}/{name}/{what}", encoding="utf-8") as f:
                    return f.read().strip()
            except OSError:
                return ""
        if read("index") == "0":  # the others are not pictures
            out.append({"device": "/dev/" + name, "name": read("name") or "Camera"})
    return out


def microphones():
    if not shutil.which("pactl"):
        return []
    out = subprocess.run(["pactl", "--format=json", "list", "sources"], capture_output=True, text=True, check=False, timeout=5)
    try:
        return [{"device": str(s["name"]), "name": str(s.get("description") or s["name"])} for s in json.loads(out.stdout) if not s.get("monitor_source") and not str(s["name"]).endswith(".monitor")]
    except (ValueError, KeyError, TypeError):
        return []
