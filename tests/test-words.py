#!/usr/bin/env python3
"""The translations of our windows: every English text in them still exists,
numbers stay in place, and a window really shows them. Needs PySide6."""
import json
import os
import re
import sys
from pathlib import Path

ROOTFS = Path(__file__).resolve().parent.parent / "settings/rootfs"
sys.dont_write_bytecode = True
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["DSNAKESOS_CONTROL"] = str(ROOTFS / "usr/share/dsnakesos/control")
sys.path.insert(0, str(ROOTFS / "usr/lib/dsnakesos"))
import dsnakes_ui as ui  # noqa: E402

source = ""
for f in [*(ROOTFS / "usr/share/dsnakesos/control").glob("*.[jq]*"), *(p for p in (ROOTFS / "usr/bin").glob("dsnakesos-*")), *(ROOTFS / "usr/lib/dsnakesos").glob("dsnakes_*.py"),
          *(ROOTFS.parent / "live-rootfs/usr/share/dsnakesos/control").glob("*.qml"), ROOTFS.parent / "live-rootfs/usr/bin/dsnakesos-install"]:
    source += f.read_text().replace('\\"', '"').replace("\\n", "\n") + "\n"
flat = re.sub(r"\{[^{}\"]*\}", "#", source)  # a number that is filled in
languages = {p.stem: json.loads(p.read_text()) for p in (ROOTFS / "usr/share/dsnakesos/i18n").glob("*.json")}
assert set(languages) == {"nl", "pl"}
for name, words in languages.items():
    assert set(words) == set(languages["nl"]), set(words) ^ set(languages["nl"])
    for english, theirs in words.items():
        assert theirs.strip() == theirs and theirs, (name, english)
        assert english.count("#") == theirs.count("#"), (name, english)
        assert english.endswith("…") == theirs.endswith("…"), (name, english)
        # Texts with numbers and joined ones are written in pieces
        parts = [english] if "#" not in english else [w for w in re.split(r"\s*#\s*", english) if len(w) > 3]
        for part in parts:
            assert part in flat or part in source or re.sub(r"[.,]? .*", "", part) in source, f"no longer used: {english}"

Words = ui.dsnakes_words.Dictionary
dutch, polish = Words(["nl_NL"]), Words(["pl"])
assert dutch.find("Settings") == "Instellingen" and polish.find("Settings") == "Ustawienia"
os.environ.update(LC_ALL="", LC_MESSAGES="", LANG="pl_PL.UTF-8", LANGUAGE="")
assert ui.dsnakes_words.Dictionary().find("25 minutes without pop-ups. Good luck!") == "25 minut bez powiadomień. Powodzenia!"
os.environ["LANGUAGE"] = "en_GB:pl"
assert not ui.dsnakes_words.Dictionary().words
os.environ.update(LANG="C.UTF-8", LANGUAGE="nl")
assert not ui.dsnakes_words.Dictionary().words, "C means English, whatever else is set"
assert dutch.find("Settings ") == "Instellingen " and dutch.find("Not in there") == "Not in there"
assert dutch.find("12 GB of 500 GB is free") == "12 GB van 500 GB is vrij"
assert dutch.find("Downloading 3 of 41\nYou can keep working and close this window. Don't turn off the PC.") == \
    "Downloaden: 3 van 41\nJe kunt doorwerken en dit venster sluiten. Zet de pc niet uit."
assert not Words(["en_GB"]).words and not Words(["fr"]).words and Words(["fr"]).find("Settings") == "Settings"
assert "qsTr" not in source, "Qt's own translator runs on other threads: use Look.tr"

# The windows have their own copy of those rules: it must say the same
SAMPLES = [*languages["nl"], "Settings ", " Today: ", "Not in there", "12 GB of 500 GB is free", "25 minutes without pop-ups. Good luck!", "", "a.b c! d", "$& Settings", "3 of 7 files couldn't be sent.",
           "Downloading 3 of 41\nYou can keep working and close this window. Don't turn off the PC."]


def same():
    from PySide6.QtCore import QUrl
    from PySide6.QtQml import QQmlComponent, QQmlEngine
    for language, words in (("nl", dutch), ("pl", polish), ("en", Words(["en"]))):
        engine = QQmlEngine()
        ui.speak(engine, language)
        test = QQmlComponent(engine)
        test.setData(("import QtQuick\nQtObject { property var said: " + json.dumps(SAMPLES) + ".map(t => Look.tr(t)) }").encode(),
                     QUrl.fromLocalFile(os.environ["DSNAKESOS_CONTROL"] + "/Test.qml"))
        made = test.create()
        assert made, test.errorString()
        for text, said in zip(SAMPLES, made.property("said").toVariant(), strict=True):
            assert said == words.find(text), (language, text, said, words.find(text))


# The real Settings window, with the translator that ui.show() installs
found = []
expected = ["Systeem", "Beeldscherm", "Nachtlicht"] if "SHOW" not in os.environ else []


class Engine(ui.QQmlApplicationEngine):
    def __init__(self):
        super().__init__()
        self.tries = 0
        ui.QTimer.singleShot(500, self.read)

    def read(self):
        def texts(item):
            if item.property("text"):
                found.append(str(item.property("text")))
            for child in item.childItems():
                texts(child)
        try:
            same()
            found.append("same")
            self.window = self.rootObjects()[0]
            self.top = self.window.contentItem()
            texts(self.top)
            self.tries += 1
            if "SHOW" not in os.environ and set(expected) - set(found) and self.tries < 20:  # a busy computer needs longer
                found.clear()
                ui.QTimer.singleShot(400, self.read)
                return
            if len(sys.argv) > 1:
                self.window.grabWindow().save(sys.argv[1])
        except BaseException:
            ui.QGuiApplication.instance().quit()
            raise
        ui.QGuiApplication.instance().quit()


os.environ["LANGUAGE"] = os.environ["LC_ALL"] = os.environ["LANG"] = os.environ.get("SHOW", "nl_NL.UTF-8")
from PySide6.QtCore import QTimer  # noqa: E402
ui.QTimer, ui.QQmlApplicationEngine = QTimer, Engine
ui.show("test", "Control.qml", "dsnakes", lambda: ui.Backend(ui.load("pages.json")), page="system", find="")
assert "same" in found, "the windows and Python translate differently"
assert not set(expected) - set(found), found[:40]
print("translations OK:", ", ".join(f"{n} {len(w)}" for n, w in languages.items()))
