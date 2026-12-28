#!/usr/bin/env python3
"""Convert and Copy text, on real files. Needs PySide6, ffmpeg and tesseract."""
import importlib.machinery
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOTFS = Path(__file__).resolve().parent.parent / "settings/rootfs"
sys.dont_write_bytecode = True
os.environ.update(QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software", DSNAKESOS_CONTROL=str(ROOTFS / "usr/share/dsnakesos/control"), LC_ALL="C.UTF-8")
sys.path.insert(0, str(ROOTFS / "usr/lib/dsnakesos"))
tmp = Path(tempfile.mkdtemp())
(tmp / "bin").mkdir()
for name in ("notify-send", "busctl", "spectacle"):
    (tmp / "bin" / name).write_text(f'#!/bin/sh\nfor a in "$@"; do printf "%s\\n" "$a" >> {tmp}/{name}; done\n')
    (tmp / "bin" / name).chmod(0o755)
os.environ["PATH"] = f"{tmp}/bin:{os.environ['PATH']}"

import dsnakes_convert as convert  # noqa: E402
from PySide6.QtCore import QEventLoop, QTimer, QUrl  # noqa: E402
from PySide6.QtGui import QColor, QFont, QGuiApplication, QImage, QPainter  # noqa: E402
from PySide6.QtQml import QQmlApplicationEngine  # noqa: E402

app = QGuiApplication([])


def program(name):
    loader = importlib.machinery.SourceFileLoader(name.replace("-", "_"), str(ROOTFS / "usr/bin" / name))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(module)
    return module


def make(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def probe(path):
    return json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)], capture_output=True, text=True, check=True).stdout)


# --- pictures
photo = QImage(3000, 2000, QImage.Format.Format_ARGB32)
photo.fill(QColor(0, 0, 0, 0))
photo.setText("GPSPosition", "secret place")
photo.save(str(tmp / "a photo.png"))
before = (tmp / "a photo.png").read_bytes()
made = convert.convert([str(tmp / "a photo.png")], "jpg", "small")
assert made == [str(tmp / "a photo.jpg")]
small = QImage(made[0])
assert (small.width(), small.height()) == (1280, 853) and small.pixelColor(5, 5).lightness() > 250, "see-through becomes white, not black"
assert b"secret place" not in Path(made[0]).read_bytes()
assert convert.convert([str(tmp / "a photo.png")], "jpg", "same") == [str(tmp / "a photo (2).jpg")]
assert convert.convert([str(tmp / "a photo.png")], "png", "same") == [str(tmp / "a photo (2).png")] and (tmp / "a photo.png").read_bytes() == before, "never overwrites"
pdf = convert.convert([str(tmp / "a photo.png"), str(tmp / "a photo.jpg")], "pdf", "large")
assert len(pdf) == 1 and Path(pdf[0]).read_bytes().startswith(b"%PDF") and Path(pdf[0]).read_bytes().count(b"/Type /Page\n") == 2, "each picture has its page"
(tmp / "broken.png").write_text("hello")
have = sorted(os.listdir(tmp))
for target in ("jpg", "pdf"):
    try:
        convert.convert([str(tmp / "broken.png")], target, "same")
        raise AssertionError("a broken picture went through")
    except convert.Problem as e:
        assert "broken.png" in str(e)
assert convert.convert([str(tmp / "a photo.png")], "jpg", "same", stopped=lambda: True) == []
assert sorted(os.listdir(tmp)) == have, "a half file stayed behind"

# --- videos and sound
make("-f", "lavfi", "-i", "testsrc2=s=1921x1081:d=2", "-f", "lavfi", "-i", "sine=d=2", "-metadata", "location=secret", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv444p", str(tmp / "film.mkv"))
make("-f", "lavfi", "-i", "testsrc2=s=320x180:d=1", "-pix_fmt", "yuv420p", str(tmp / "silent.mp4"))
far = []
made = convert.convert([str(tmp / "film.mkv"), str(tmp / "silent.mp4")], "mp4", "small", far.append)
assert [Path(m).name for m in made] == ["film.mp4", "silent (2).mp4"] and far[-1] == 1 and far == sorted(far), far
info = probe(made[0])
assert (info["streams"][0]["width"], info["streams"][0]["codec_name"], info["streams"][0]["pix_fmt"], info["streams"][1]["codec_name"]) == (1280, "h264", "yuv420p", "aac") and "secret" not in json.dumps(info["format"])
assert probe(convert.convert([str(tmp / "film.mkv")], "mp4", "same")[0])["streams"][0]["width"] == 1920
assert probe(convert.convert([str(tmp / "silent.mp4")], "gif", "same")[0])["streams"][0]["codec_name"] == "gif"
sound = convert.convert([str(tmp / "film.mkv")], "mp3", "same")
for target, codec in (("wav", "pcm_s16le"), ("flac", "flac"), ("m4a", "aac"), ("mp3", "mp3")):
    assert probe(convert.convert(sound, target, "same")[0])["streams"][0]["codec_name"] == codec
try:
    convert.convert([str(tmp / "silent.mp4")], "mp3", "same")
    raise AssertionError("sound out of nothing")
except convert.Problem as e:
    assert "no sound" in str(e), e
assert not (tmp / "silent.mp3").exists()

# --- the window
errors = []


def wait(ms):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def find(item, name):
    return next((x for x in ([item] if item.objectName() == name else []) + [y for c in item.childItems() for y in [find(c, name)] if y]), None)


import dsnakes_ui as ui  # noqa: E402

window = program("dsnakesos-convert")
backend = window.Convert([str(tmp / "film.mkv"), str(tmp / "a photo.png")])
assert backend.property("names") == ["film.mkv"] and "left out" in backend.property("state")
backend = window.Convert([str(tmp / "a photo.png"), str(tmp / "a photo.jpg")])
engine = QQmlApplicationEngine()
engine.warnings.connect(lambda w: errors.extend(x.toString() for x in w))
if hasattr(ui, "speak"):
    ui.speak(engine, "en")
engine.setInitialProperties({"backend": backend})
engine.load(QUrl.fromLocalFile(os.environ["DSNAKESOS_CONTROL"] + "/Convert.qml"))
win = engine.rootObjects()[0]
wait(300)
if len(sys.argv) > 1:
    win.grabWindow().save(sys.argv[1] + "/convert.png")
find(win.contentItem(), "way-pdf").clicked.emit()
find(win.contentItem(), "small").clicked.emit()
find(win.contentItem(), "start").clicked.emit()
for _ in range(100):
    if not backend.property("busy"):
        break
    wait(50)
assert backend.property("done") and "Done." in backend.property("state") and (tmp / "a photo (2).pdf").exists(), backend.property("state")
wait(100)
if len(sys.argv) > 1:
    win.grabWindow().save(sys.argv[1] + "/convert-done.png")
errors = [e for e in errors if "image://" not in e]
assert not errors, errors
win.close()

# stopping a long one leaves nothing behind
make("-f", "lavfi", "-i", "testsrc2=s=1920x1080:d=40", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(tmp / "long.mkv"))
backend = window.Convert([str(tmp / "long.mkv")])
backend.start("mp4", "same")
for _ in range(100):
    if backend._work:
        break
    wait(20)
wait(200)
backend.stop()
start = time.time()
while backend.property("busy") and time.time() - start < 10:
    wait(50)
assert not backend.property("busy") and backend.property("state") == "Stopped." and not (tmp / "long.mp4").exists(), backend.property("state")

# --- words out of a picture
page = QImage(420, 90, QImage.Format.Format_RGB32)
page.fill(QColor("#141a18"))
painter = QPainter(page)
painter.setPen(QColor("#e8f0ea"))
painter.setFont(QFont("DejaVu Sans", 11))
painter.drawText(16, 34, "Meet me at 18:30 <b>")
painter.drawText(16, 64, "near the old bridge")
painter.end()
page.save(str(tmp / "words.png"))
text = ROOTFS / "usr/bin/dsnakesos-text"
around = {**os.environ, "PYTHONPATH": str(ROOTFS / "usr/lib/dsnakesos"), "PYTHONDONTWRITEBYTECODE": "1"}
done = subprocess.run([sys.executable, str(text), str(tmp / "words.png")], env=around, check=False)
copied = (tmp / "busctl").read_text()
assert done.returncode == 0 and "Meet me at 18:30" in copied and "near the old bridge" in copied and "setClipboardContents\ns\n" in copied, copied
assert "<b>" not in (tmp / "notify-send").read_text(), "words from a picture aren't mark-up"
(tmp / "busctl").unlink()
blank = QImage(200, 100, QImage.Format.Format_RGB32)
blank.fill(QColor("white"))
blank.save(str(tmp / "blank.png"))
assert subprocess.run([sys.executable, str(text), str(tmp / "blank.png")], env=around, check=False).returncode == 1 and not (tmp / "busctl").exists()
assert "No text found" in (tmp / "notify-send").read_text()
assert subprocess.run([sys.executable, str(text)], env=around, check=False).returncode == 0 and "--region" in (tmp / "spectacle").read_text(), "changing your mind is fine"
print("convert and copy text OK")
