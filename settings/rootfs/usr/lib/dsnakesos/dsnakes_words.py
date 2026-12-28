"""Our texts in your language, from i18n/LANGUAGE.json: English text to
translated text, with # for a number. What isn't there stays English.
Without Qt, so a pop-up message doesn't have to load all of it.
From a shell script: python3 /usr/lib/dsnakesos/dsnakes_words.py "Text" """
import json
import os
import re
import sys

FOLDER = os.path.join(os.path.dirname(os.environ.get("DSNAKESOS_CONTROL") or "/usr/share/dsnakesos/control"), "i18n")
NUMBER = r"\d+(?:[.,]\d+)?"


def languages():
    """What this PC is set to, best first."""
    main = os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES") or os.environ.get("LANG") or "C"
    if main.split(".")[0] in ("C", "POSIX"):
        return ["en"]
    return [*filter(None, os.environ.get("LANGUAGE", "").split(":")), main]


class Dictionary:
    def __init__(self, wanted=None):
        self.words = {}
        for name in wanted or languages():
            code = re.split(r"[-_.@]", name)[0]
            if code == "en":
                break
            path = os.path.join(FOLDER, code + ".json")
            if os.path.exists(path):
                with open(path, encoding="utf-8") as f:
                    self.words = json.load(f)
                break

    def find(self, text):
        if not self.words:
            return text
        word = text.strip()
        found = self.words.get(word)
        if found is None and word:
            numbers = re.findall(NUMBER, word)
            found = self.words.get(re.sub(NUMBER, "#", word)) if numbers else None
            for n in numbers if found else ():
                found = found.replace("#", n, 1)
        if found:
            return text.replace(word, found, 1)
        # Put together from lines or sentences: each on its own
        for cut in (r"(\n)", r"(?<=[.!?…])( )"):
            parts = re.split(cut, text)
            if len(parts) > 1:
                return "".join(self.find(p) if p.strip() else p for p in parts)
        return text


def tr(text):
    if not hasattr(tr, "words"):
        tr.words = Dictionary()
    return tr.words.find(text)


if __name__ == "__main__":
    print("\n".join(map(tr, sys.argv[1:])))
