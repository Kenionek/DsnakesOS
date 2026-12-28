"""Makes copies of pictures, videos and sound in another kind or size. The
file you had always stays, and nothing that exists is overwritten."""
import os
import subprocess

from dsnakes_words import tr

KINDS = {
    "picture": (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif", ".heic", ".heif", ".avif", ".tif", ".tiff", ".svg"),
    "video": (".mp4", ".mkv", ".webm", ".mov", ".m4v", ".avi", ".wmv", ".mpg", ".mpeg", ".ts"),
    "sound": (".mp3", ".wav", ".flac", ".ogg", ".opus", ".m4a", ".aac", ".wma"),
}
TARGETS = {"picture": ("jpg", "png", "pdf"), "video": ("mp4", "mp3", "gif"), "sound": ("mp3", "wav", "flac", "m4a")}
SIZES = {"picture": {"same": 0, "large": 1920, "small": 1280}, "video": {"same": 0, "large": 1920, "small": 1280}, "sound": {"same": 0}}
GIF_SECONDS = 15


class Problem(Exception):
    pass


def kind_of(path):
    end = os.path.splitext(path)[1].lower()
    return next((kind for kind, ends in KINDS.items() if end in ends), None)


def reserve(folder, name, end):
    """A name nobody has yet, made at once so that nobody else takes it."""
    for n in range(1, 1000):
        path = os.path.join(folder, f"{name}{f' ({n})' if n > 1 else ''}.{end}")
        try:
            os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644))
            return path
        except FileExistsError:
            continue
        except OSError:
            raise Problem(tr("Files can't be saved in this folder. Copy them to your own folder first.")) from None
    raise Problem(tr("There are too many files with this name."))


def picture(path):
    from PySide6.QtCore import QSize, Qt
    from PySide6.QtGui import QImageReader
    reader = QImageReader(path)
    reader.setAutoTransform(True)
    if path.lower().endswith(".svg") and reader.size().isValid():
        reader.setScaledSize(reader.size().scaled(QSize(2048, 2048), Qt.AspectRatioMode.KeepAspectRatio))
    image = reader.read()
    if image.isNull():
        raise Problem(tr("This file can't be read:") + " " + os.path.basename(path))
    for key in image.textKeys():
        image.setText(key, "")
    return image


def smaller(image, side):
    from PySide6.QtCore import Qt
    if side and max(image.width(), image.height()) > side:
        return image.scaled(side, side, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
    return image


def on_white(image):
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QImage, QPainter
    if not image.hasAlphaChannel():
        return image
    white = QImage(image.size(), QImage.Format.Format_RGB32)
    white.fill(Qt.GlobalColor.white)
    painter = QPainter(white)
    painter.drawImage(0, 0, image)
    painter.end()
    return white


def save_picture(path, to, target, side):
    image = smaller(picture(path), side)
    if not (on_white(image).save(to, "JPG", 90) if target == "jpg" else image.save(to, "PNG")):
        raise Problem(tr("The new file couldn't be saved. Is the disk full?"))


def save_pdf(paths, to, side, told, stopped):
    """All pictures in one document, each on its own page."""
    from PySide6.QtCore import QMarginsF, QRect, QSize, Qt
    from PySide6.QtGui import QPageLayout, QPageSize, QPainter, QPdfWriter
    writer = QPdfWriter(to)
    writer.setCreator("")
    writer.setResolution(200)
    painter = QPainter()
    for n, path in enumerate(paths):
        if stopped():
            break
        image = on_white(smaller(picture(path), side))
        lying = QPageLayout.Orientation.Landscape if image.width() > image.height() else QPageLayout.Orientation.Portrait
        writer.setPageLayout(QPageLayout(QPageSize(QPageSize.PageSizeId.A4), lying, QMarginsF(8, 8, 8, 8), QPageLayout.Unit.Millimeter))
        if n == 0:
            if not painter.begin(writer):
                raise Problem(tr("The new file couldn't be saved. Is the disk full?"))
        else:
            writer.newPage()
        page = painter.viewport()
        size = QSize(image.size()).scaled(page.size(), Qt.AspectRatioMode.KeepAspectRatio)
        painter.drawImage(QRect((page.width() - size.width()) // 2, (page.height() - size.height()) // 2, size.width(), size.height()), image)
        told((n + 1) / len(paths))
    if painter.isActive():
        painter.end()


def orders(target, side, smaller_file):
    """What ffmpeg has to do."""
    if target == "mp4":
        fit = f"scale='min({side},iw)':'min({side},ih)':force_original_aspect_ratio=decrease:force_divisible_by=2" if side else "scale=trunc(iw/2)*2:trunc(ih/2)*2"
        return ["-map", "0:v:0", "-map", "0:a:0?", "-vf", fit, "-c:v", "libx264", "-preset", "veryfast", "-crf", "27" if smaller_file else "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k" if smaller_file else "192k",
                "-map_metadata", "-1", "-movflags", "+faststart"]
    if target == "gif":
        return ["-map", "0:v:0", "-t", str(GIF_SECONDS), "-vf", "fps=12,scale='min(480,iw)':-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse", "-map_metadata", "-1"]
    codec = {"mp3": ["-c:a", "libmp3lame", "-q:a", "2"], "wav": ["-c:a", "pcm_s16le"], "flac": ["-c:a", "flac"], "m4a": ["-c:a", "aac", "-b:a", "192k"]}[target]
    return ["-map", "0:a:0", "-vn", *codec]


def seconds_of(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True, check=False).stdout
    try:
        return max(0.1, float(out))
    except ValueError:
        return 0.0


def run(path, to, target, side, smaller_file, told, running):
    seconds = seconds_of(path)
    if target == "gif":
        seconds = min(seconds, GIF_SECONDS)
    work = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-y", "-progress", "pipe:1", "-i", path, *orders(target, side, smaller_file), to], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    running.append(work)
    for line in work.stdout:
        key, _, value = line.strip().partition("=")
        if key == "out_time_us" and value.isdigit() and seconds:
            told(min(1.0, int(value) / 1e6 / seconds))
    why = work.stderr.read()
    running.remove(work)
    if work.wait():
        if "matches no streams" in why:
            raise Problem(tr("There is no sound in this video:") + " " + os.path.basename(path))
        raise Problem(tr("The new file couldn't be saved. Is the disk full?") if "No space left" in why else tr("This file can't be read:") + " " + os.path.basename(path))


def convert(paths, target, size, told=lambda share: None, stopped=lambda: False, running=None):
    """The new files. When it stops or fails, no half file stays behind."""
    kind = kind_of(paths[0])
    if target not in TARGETS[kind] or size not in SIZES[kind]:
        raise ValueError((target, size))
    side, running, made = SIZES[kind][size], [] if running is None else running, []
    jobs = [paths] if target == "pdf" else [[p] for p in paths]
    for n, job in enumerate(jobs):
        if stopped():
            break
        folder, name = os.path.split(os.path.splitext(job[0])[0])
        to = reserve(folder, name, target)
        fine = False

        def far(share, n=n):
            told((n + share) / len(jobs))
        try:
            if target == "pdf":
                save_pdf(job, to, side, far, stopped)
            elif kind == "picture":
                save_picture(job[0], to, target, side)
            else:
                run(job[0], to, target, side, size == "small", far, running)
            fine = not stopped()
        except Problem:
            if not stopped():
                raise
        finally:
            if not fine:
                os.unlink(to)
        if fine:
            made.append(to)
            far(1)
    return made
