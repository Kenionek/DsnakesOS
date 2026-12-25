"""Making a video ready for DSnakes Social: a part of it, upright for Shorts,
and small enough to send. Uses ffmpeg."""
import json
import os
import subprocess

import dsnakes_account as account

KINDS = (".mp4", ".mkv", ".webm", ".mov", ".m4v", ".avi")
MOST = 90_000_000   # what passes on the way to the server in one piece
LEAST = 900         # kbit/s: below this it isn't nice to look at
SHAPES = ("wide", "middle", "whole")


def about(path):
    """Length, size of the picture and whether it can go as it is."""
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,codec_name,width,height,pix_fmt:stream_side_data=rotation", "-of", "json", path], capture_output=True, text=True, check=False)
    try:
        data = json.loads(out.stdout)
        picture = next(s for s in data["streams"] if s["codec_type"] == "video")
        sound = next((s for s in data["streams"] if s["codec_type"] == "audio"), None)
        seconds, w, h = float(data["format"]["duration"]), int(picture["width"]), int(picture["height"])
    except (ValueError, KeyError, StopIteration, TypeError):
        raise account.ApiError("This video can't be read.") from None
    if any(abs(int(d.get("rotation", 0))) in (90, 270) for d in picture.get("side_data_list", [])):
        w, h = h, w
    plain = path.lower().endswith((".mp4", ".m4v")) and picture["codec_name"] == "h264" and picture.get("pix_fmt") == "yuv420p" and (not sound or sound["codec_name"] == "aac")
    return {"seconds": seconds, "width": w, "height": h, "plain": plain}


def longest():
    """Seconds that still look good in one piece."""
    return int(MOST * 8 / 1000 / (LEAST + 128))


def orders(info, begin, end, shape):
    """What ffmpeg has to do."""
    seconds = end - begin
    most = int(MOST * 0.93 * 8 / 1000 / seconds) - 128
    if shape == "middle":
        picture = ["-vf", "crop='min(iw,ih*9/16)':'min(ih,iw*16/9)',scale=1080:1920:flags=lanczos,setsar=1"]
    elif shape == "whole":
        picture = ["-filter_complex", "split[a][b];[a]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,gblur=sigma=12,scale=1080:1920,eq=brightness=-0.12[back];"
                   "[b]scale=1080:1920:force_original_aspect_ratio=decrease[front];[back][front]overlay=(W-w)/2:(H-h)/2,setsar=1"]
    else:
        side = 1280 if most < 2500 else 1920
        picture = ["-vf", f"scale='min({side},iw)':'min({side},ih)':force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1"]
    return ["-ss", f"{begin:.2f}", "-t", f"{seconds:.2f}"], [*picture, "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-maxrate", f"{min(8000, most)}k", "-bufsize", f"{min(8000, most)}k",
                                                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-ac", "2", "-map_metadata", "-1", "-movflags", "+faststart"]


def prepare(path, begin, end, shape, folder, told=lambda share: None, running=None):
    """The file to send: the same one when nothing has to change."""
    info = about(path)
    begin, end = max(0.0, begin), min(end or info["seconds"], info["seconds"])
    if end - begin < 0.5:
        raise account.ApiError("Choose a longer part.")
    whole = begin < 0.1 and end > info["seconds"] - 0.1
    if whole and shape == "wide" and info["plain"] and os.path.getsize(path) <= MOST:
        # Only the notes inside go, such as where it was made
        to = os.path.join(folder, "same.mp4")
        if subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", path, "-map", "0:v:0", "-map", "0:a:0?", "-c", "copy", "-map_metadata", "-1", "-movflags", "+faststart", to], check=False).returncode == 0 and os.path.getsize(to) <= MOST:
            return to, end - begin
    if end - begin > longest():
        raise account.ApiError(f"Choose a part of {longest() // 60} minutes or less.")
    before, after = orders(info, begin, end, shape)
    to = os.path.join(folder, "ready.mp4")
    work = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-y", "-progress", "pipe:1", *before, "-i", path, *after, to], stdout=subprocess.PIPE, text=True)
    if running is not None:
        running.append(work)
    for line in work.stdout:
        key, _, value = line.strip().partition("=")
        if key == "out_time_us" and value.isdigit():
            told(min(1.0, int(value) / 1e6 / (end - begin)))
    if work.wait() or not os.path.exists(to):
        raise account.ApiError("This video could not be made ready.")
    if os.path.getsize(to) > MOST * 1.05:
        raise account.ApiError("This video is too big. Choose a shorter part.")
    return to, end - begin


def still(path, at, to):
    """One picture out of it, for the overview on Social."""
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", f"{at:.2f}", "-i", path, "-frames:v", "1", "-vf", "scale='min(1280,iw)':-2", "-q:v", "3", to], check=False)
    return to if os.path.exists(to) else ""
