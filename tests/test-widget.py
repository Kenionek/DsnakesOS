#!/usr/bin/env python3
"""Shows the DSnakes Today widget against a mock server. Needs PySide6.
   test-widget.py [SCREENSHOT.png]"""
import http.server
import json
import os
import sys
import threading
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")
from PySide6.QtCore import QEventLoop, QTimer, QUrl  # noqa: E402
from PySide6.QtGui import QGuiApplication  # noqa: E402
from PySide6.QtQuick import QQuickView  # noqa: E402

QML = Path(__file__).parent.parent / "settings/rootfs/usr/share/plasma/plasmoids/com.dsnakes.today/contents/ui/Today.qml"
views, requests, up, game = [], [], True, "snake"
TITLES = ["<b>Not bold</b> Ministers agree on a new climate deal after a long night of talks in Geneva, with details to follow later this week",
          "Rover finds signs of ancient river", "Champions League: late winner in Eindhoven", "Prices fall for the third month", "New high-speed line opens"]


agents = set()


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        requests.append(self.path)
        agents.add(self.headers.get("User-Agent"))
        body = {"challenge": {"game_id": game}} if "daily" in self.path else \
            {"stories": [{"id": i + 1, "title": t, "outlets": [1, 2]} for i, t in enumerate(TITLES)]}
        data = json.dumps(body).encode()
        self.send_response(200 if up else 503)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
app = QGuiApplication([])
base = f"http://127.0.0.1:{server.server_port}"


def show(language):
    view = QQuickView()
    views.append(view)  # Qt deletes it otherwise
    view.setResizeMode(QQuickView.ResizeMode.SizeRootObjectToView)
    view.setColor("#0c1a12")
    view.setInitialProperties({"gamesApi": base, "newsApi": base, "language": language})
    view.setSource(QUrl.fromLocalFile(str(QML)))
    assert view.status() == QQuickView.Status.Ready, view.errors()
    view.resize(380, 460)
    view.show()
    loop = QEventLoop()
    QTimer.singleShot(1200, loop.quit)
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
up = False
off = show("en")
assert off.rootObject().property("failed")
if len(sys.argv) > 1:
    off.grabWindow().save(sys.argv[1].replace(".png", "-off.png"))
assert agents == {"DsnakesOS/0.2"}, agents
print("widget OK")
