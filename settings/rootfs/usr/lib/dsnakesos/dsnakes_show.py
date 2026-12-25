"""What helps a streamer besides the picture: marked moments, votes, a draw,
answers and blocked words, and the summary afterwards. No window, no network."""
import glob
import os
import random
import re
import shutil
import subprocess
import time

SOUNDS = os.path.join(os.environ.get("DSNAKESOS_CONTROL", "/usr/share/dsnakesos/control"), "..", "live-sounds")
OURS = (("applause", "Applause"), ("tada", "Tada"), ("drumroll", "Drum roll"), ("horn", "Horn"), ("fail", "Oh no"), ("ding", "Ding"))
EVERY = (10, 15, 30, 60)
MANY = 12       # answers, and sounds of your own
QUIET = 15      # seconds before the same answer comes again
BEFORE, AFTER = 25, 5   # a clip of a marked moment


def clean(old):
    """Only what we know, whatever is in the file."""
    old = old if isinstance(old, dict) else {}
    rows = [r for r in old.get("replies") or [] if isinstance(r, dict)]
    return {"replies": [{"word": str(r.get("word") or "").strip()[:30], "text": str(r.get("text") or "").strip()[:300]} for r in rows if str(r.get("word") or "").strip() and str(r.get("text") or "").strip()][:MANY],
            "say": str(old.get("say") or "")[:300], "every": old.get("every") if old.get("every") in EVERY else 15, "blocked": str(old.get("blocked") or "")[:1000],
            "sounds": [str(p) for p in old.get("sounds") or [] if isinstance(p, str) and os.path.isabs(p)][:MANY]}


def says(text, words):
    """These words, as words of their own: "ass" is not in "class"."""
    return re.search(r"(?<!\w)" + re.escape(words.strip().casefold()) + r"(?!\w)", text.casefold()) is not None


def blocked(tools, text):
    return any(says(text, w) for w in re.split(r"[,\n]", tools["blocked"]) if w.strip())


def vote(text, options):
    """The number somebody votes for, or nothing."""
    found = re.fullmatch(r"!?\s*([1-9])\s*[.!)]*", text.strip())
    return int(found[1]) if found and int(found[1]) <= options else 0


def clock(seconds):
    s = int(seconds)
    return f"{s // 3600}:{s // 60 % 60:02}:{s % 60:02}" if s >= 3600 else f"{s // 60}:{s % 60:02}"


def chapters(marks):
    """Lines YouTube understands: from 0:00, and 10 seconds or more apart."""
    out = []
    for at, name in sorted(marks, key=lambda m: m[0]):
        if out and at - out[-1][0] < 10:
            out[-1] = (out[-1][0], name)
        elif not out or name != out[-1][1]:
            out.append((at if out else 0, name))
    return "".join(f"{clock(at)} {name}\n" for at, name in out)


def cut(film, at, to):
    """A piece around a moment, without making the picture again."""
    begin = max(0, at - BEFORE)
    done = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", f"{begin:.2f}", "-i", film, "-t", f"{at - begin + AFTER:.2f}", "-c", "copy", "-movflags", "+faststart", to], check=False)
    if done.returncode == 0 and os.path.exists(to) and os.path.getsize(to) > 2000:
        return to
    if os.path.exists(to):
        os.unlink(to)
    return ""


def room(folder, kbits):
    """Minutes of video that still fit on the disk."""
    while not os.path.isdir(folder):
        folder = os.path.dirname(folder)
    return max(0, shutil.disk_usage(folder).free - 1_000_000_000) * 8 / 1000 / kbits / 60


def on_battery():
    def read(path):
        try:
            with open(path, encoding="utf-8") as f:
                return f.read().strip()
        except OSError:
            return ""
    lines = [read(p) for p in glob.glob("/sys/class/power_supply/*/online")]
    return bool(lines) and "1" not in lines and any(read(p) == "Battery" for p in glob.glob("/sys/class/power_supply/*/type"))


class Show:
    """One stream, from Go live to the end."""
    def __init__(self):
        self.begun, self.peak, self.messages, self.clips = time.monotonic(), 0, 0, 0
        self.people, self.answered, self.said, self.since = {}, {}, time.monotonic(), 0

    def heard(self, who, name, mine):
        """Counts a message. True when this person writes for the first time."""
        if mine:
            return False
        self.messages += 1
        self.since += 1
        first = who not in self.people
        self.people[who] = name
        return first

    def answer(self, tools, text):
        now = time.monotonic()
        for r in tools["replies"]:
            if says(text, r["word"]) and now - self.answered.get(r["word"], -QUIET) >= QUIET:
                self.answered[r["word"]] = now
                return r["text"]
        return ""

    def due(self, tools):
        """The line that comes back every so often; not when nobody wrote since."""
        if tools["say"].strip() and self.since and time.monotonic() - self.said >= tools["every"] * 60:
            self.said, self.since = time.monotonic(), 0
            return tools["say"].strip()
        return ""

    def draw(self, but=""):
        names = {w: n for w, n in self.people.items() if w != but} or self.people
        return random.SystemRandom().choice(list(names.items())) if names else ("", "")

    def report(self):
        return {"seconds": int(time.monotonic() - self.begun), "peak": self.peak, "messages": self.messages, "people": len(self.people), "clips": self.clips, "film": ""}
