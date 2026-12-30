#!/usr/bin/env python3
"""Shows the DSnakes Today widget against a mock server. Needs PySide6.
   test-widget.py [SCREENSHOT.png]"""
import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")
from PySide6.QtCore import QEventLoop, QTimer, QUrl  # noqa: E402
from PySide6.QtGui import QGuiApplication  # noqa: E402
from PySide6.QtQuick import QQuickView  # noqa: E402

QML = Path(__file__).parent.parent / "settings/rootfs/usr/share/plasma/plasmoids/com.dsnakes.today/contents/ui/Today.qml"
views, requests, up, game, silent, empty, night = [], [], True, "snake", False, False, False
enough = threading.Event()
TITLES = ["<b>Not bold</b> Ministers agree on a new climate deal after a long night of talks in Geneva, with details to follow later this week",
          "Rover finds signs of ancient river", "Champions League: late winner in Eindhoven", "Prices fall for the third month", "New high-speed line opens"]


agents = set()


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        requests.append(self.path)
        agents.add(self.headers.get("User-Agent"))
        if silent and "stories" in self.path:
            enough.wait(30)
            return
        if "latitude" in self.path:
            body = {"current": {"temperature_2m": 6.6, "weather_code": 61}, "daily": {"temperature_2m_max": [8.2], "temperature_2m_min": [-0.4], "precipitation_probability_max": [70]}}
        elif "name=" in self.path:
            body = {"results": [{"name": "Utrecht", "latitude": 52.09083, "longitude": 5.12222, "country": "Nederland", "admin1": "Provincie Utrecht"},
                                {"name": "Utrecht", "latitude": -27.6, "longitude": 30.3, "country": "South Africa"}]} if "Utrecht" in self.path else {}
        else:
            body = {"challenge": {"game_id": game}} if "daily" in self.path else \
            {"stories": [{"id": i + 1, "title": t, "outlets": [1, 2]} for i, t in enumerate([] if empty or (night and "sort=latest" not in self.path) else TITLES)]}
        data = json.dumps(body).encode()
        self.send_response(200 if up else 503)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
app = QGuiApplication([])
base = f"http://127.0.0.1:{server.server_port}"


def show(language, wait=1200, **more):
    view = QQuickView()
    views.append(view)  # Qt deletes it otherwise
    view.setResizeMode(QQuickView.ResizeMode.SizeRootObjectToView)
    view.setColor("#0c1a12")
    view.setInitialProperties({"gamesApi": base, "newsApi": base, "weatherApi": base + "/forecast", "language": language, **more})
    view.setSource(QUrl.fromLocalFile(str(QML)))
    assert view.status() == QQuickView.Status.Ready, view.errors()
    view.resize(380, 460)
    view.show()
    loop = QEventLoop()
    QTimer.singleShot(wait, loop.quit)
    loop.exec()
    return view


view = show("nl")
root = view.rootObject()
assert root.property("loading") == 0 and not root.property("failed")
assert len(root.property("stories").toVariant()) == 5
assert root.property("game").toVariant() == {"id": "snake", "name": "DSnake Classic"}
assert "/stories?pageSize=5&lang=nl" in requests, requests
if len(sys.argv) > 1:
    view.grabWindow().save(sys.argv[1])
assert show("ja").rootObject().property("siteLanguage") == "en"
game = "../evil"
assert show("en").rootObject().property("game") is None, "odd ids must not end up in a link"
assert not any("latitude" in r for r in requests), "no town, no weather request"
sunny = show("nl", town="Utrecht", place="52.09,5.12")
assert sunny.rootObject().property("weather").toVariant() == {"now": 7, "high": 8, "low": 0, "rain": 70, "kind": 4}
if len(sys.argv) > 1:
    sunny.grabWindow().save(sys.argv[1].replace(".png", "-weather.png"))
noted = show("nl", town="Utrecht", place="52.09,5.12", note="Shopping\n- [x] Milk\n- [ ] Eggs <b>", noteColour="yellow")
clicked = []
noted.rootObject().noteOpened.connect(lambda: clicked.append(1))
assert not next(i for i in root.childItems()[-2].childItems() if i.objectName() == "note").isVisible(), "no note, no card"
if len(sys.argv) > 1:
    noted.grabWindow().save(sys.argv[1].replace(".png", "-note.png"))
sent = len(requests)
assert show("nl", town="x", place="52.09,5.12&evil=1").rootObject().property("weather") is None
assert not any("evil" in r for r in requests[sent:])

# News that never answers, or has nothing, must not say "Loading" forever
silent = True
quiet = show("nl", wait=5000, patience=1000).rootObject()
assert quiet.property("failed") and quiet.property("loading") == 0, "it keeps waiting for the news"
silent = False
enough.set()
empty = True
assert show("nl").rootObject().property("failed"), "no news at all must not look like loading"
empty = False

night = True
root = show("nl").rootObject()
assert len(root.property("stories").toVariant()) == 5 and not root.property("failed"), "nothing today yet: show the latest"
night = False

# The program that asks for the town
tmp = Path(tempfile.mkdtemp())
for name, text in {"kdialog": 'echo "$*" >> LOG; case "$*" in *inputbox*) echo "$TOWN";; *menu*) echo 0;; esac', "busctl": 'echo "$*" >> LOG'}.items():
    (tmp / name).write_text("#!/bin/sh\n" + text.replace("LOG", f"{tmp}/log"))
    (tmp / name).chmod(0o755)
weather = QML.parents[6] / "bin/dsnakesos-weather"
env = {**os.environ, "PATH": f"{tmp}:{os.environ['PATH']}", "XDG_CONFIG_HOME": str(tmp), "DSNAKESOS_TOWNS": base + "/search",
       "PYTHONPATH": str(QML.parents[6] / "lib/dsnakesos"), "PYTHONDONTWRITEBYTECODE": "1", "LC_ALL": "C.UTF-8", "no_proxy": "127.0.0.1"}


def town(*args, **more):
    (tmp / "log").write_text("")
    done = subprocess.run([sys.executable, weather, *args], env={**env, **more}, check=False, timeout=30).returncode
    return done, (tmp / "log").read_text(), json.loads((tmp / "dsnakesos/weather.json").read_text())


code, log, saved = town(TOWN="Utrecht")
assert code == 0 and saved == {"town": "Utrecht", "place": "52.09,5.12"} and "South Africa" in log and '52.09,5.12' in log, log
assert town(TOWN="Nowhere")[0] == 1 and "No town found" in town(TOWN="Nowhere")[1]
assert town("off")[2] == {}
assert town("Utrecht")[2]["place"] == "52.09,5.12"
up = False
assert "Can't reach" in town(TOWN="Utrecht")[1]
off = show("en")
assert off.rootObject().property("failed")
if len(sys.argv) > 1:
    off.grabWindow().save(sys.argv[1].replace(".png", "-off.png"))
assert agents == {"DsnakesOS/0.2"}, agents
print("widget OK")
