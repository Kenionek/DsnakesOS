#!/usr/bin/env python3
"""Uses the Start menu with made-up apps: search, all apps, pinning, power.
Needs PySide6.   test-start.py [SCREENSHOT_DIR]"""
import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")
from PySide6.QtCore import QAbstractListModel, QEventLoop, QObject, QPoint, Qt, QTimer, QUrl, Property, Signal, Slot  # noqa: E402
from PySide6.QtGui import QGuiApplication  # noqa: E402
from PySide6.QtQml import QQmlComponent  # noqa: E402
from PySide6.QtQuick import QQuickItem, QQuickView  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

SHARE = Path(__file__).parent.parent / "settings/rootfs/usr/share"
ROLES = ["display", "decoration", "description", "favoriteId", "group", "disabled", "hasActionList", "actionList"]
log = []


class Model(QAbstractListModel):
    def __init__(self, rows):
        super().__init__()
        self.rows = rows

    def rowCount(self, _parent=None):
        return len(self.rows)

    def roleNames(self):
        return {Qt.ItemDataRole.UserRole + i: n.encode() for i, n in enumerate(ROLES)}

    def data(self, index, role):
        return self.rows[index.row()].get(ROLES[role - Qt.ItemDataRole.UserRole], None)

    @Slot(int, str, "QVariant", result=bool)
    def trigger(self, row, action, _argument):
        log.append((self.rows[row]["display"], action))
        return True

    @Slot(str, result=bool)
    def isFavorite(self, fav):
        return any(r["favoriteId"] == fav for r in self.rows)

    @Slot(str)
    def removeFavorite(self, fav):
        log.append(("unpin", fav))

    @Slot(str)
    def addFavorite(self, fav):
        log.append(("pin", fav))


class Today(QObject):
    changed = Signal()
    game = Property("QVariant", lambda s: {"id": "snake", "name": "DSnake Classic"}, notify=changed)
    stories = Property("QVariant", lambda s: [{"id": 1, "title": "Rover finds signs of an ancient river, and a very long headline to go with it"}, {"id": 2, "title": "Late winner in Eindhoven"}, {"id": 3, "title": "x"}], notify=changed)
    siteLanguage = Property(str, lambda s: "en", notify=changed)


def app(name, icon, desc="", group="Applications", actions=None):
    return {"display": name, "decoration": icon, "description": desc, "favoriteId": f"applications:{name}.desktop", "group": group,
            "disabled": False, "hasActionList": bool(actions), "actionList": actions or []}


PINNED = [app("Firefox", "firefox"), app("Files", "system-file-manager"), app("DSnakes Social", "dsnakes-social"), app("DSnakes Games", "dsnakes-games"),
          app("DSnakes News", "dsnakes-news"), app("DSnakes Search", "dsnakes-search"), app("Settings", "configure"), app("App Store", "plasmadiscover"), app("Windows apps", "wine")]
ALL = sorted(PINNED + [app(n, "application-x-executable") for n in ("Calculator", "Camera", "Kate", "Konsole", "Text Editor", "Video Player")], key=lambda a: a["display"])
RESULTS = [app("Calculator", "accessories-calculator", "Do sums"), app("Calendar", "office-calendar", "Your appointments"), app("Search DSnakes for “cal”", "dsnakes-search", "", "DSnakes Search")]
POWER = [{"display": d, "decoration": i, "favoriteId": f, "disabled": False} for d, i, f in
         [("Lock", "system-lock-screen", "lock-screen"), ("Log Out", "system-log-out", "logout"), ("Save Session", "x", "save-session"), ("Sleep", "system-suspend", "suspend"), ("Restart", "system-reboot", "reboot"), ("Shut Down", "system-shutdown", "shutdown")]]

qt = QGuiApplication([])
view = QQuickView()
errors = []
view.engine().warnings.connect(lambda w: errors.extend(x.toString() for x in w if 'Unknown File' not in x.toString()))
icon = QQmlComponent(view.engine())
icon.setData(f'''import QtQuick
Item {{ property var name: ""; property string own: "file://{SHARE}/icons/hicolor/256x256/apps/" + String(name) + ".png"
Image {{ id: i; anchors.fill: parent; mipmap: true; source: String(name).indexOf("dsnakes") === 0 ? parent.own : "" }}
Rectangle {{ visible: i.status !== Image.Ready; anchors.fill: parent; radius: width * .26; color: Qt.hsla((String(name).length * 47 % 360) / 360, .45, .5, 1) }} }}'''.encode(), QUrl())
models = {k: Model(v) for k, v in dict(pinned=PINNED, allApps=ALL, results=RESULTS, power=POWER).items()}
today = Today()
view.setColor("#1a211d")
view.setInitialProperties({**models, "today": today, "icon": icon, "userName": "ken", "language": "en", "profile": {"name": "Kenionek", "level": 9, "xp": 12840, "picture": ""}})
view.setSource(QUrl.fromLocalFile(str(SHARE / "plasma/plasmoids/com.dsnakes.start/contents/ui/StartView.qml")))
assert view.status() == QQuickView.Status.Ready, view.errors()
view.resize(660, 740)
view.show()
root = view.rootObject()
done, launched = [], []
root.done.connect(lambda: done.append(1))
root.launch.connect(launched.append)


def wait(ms=250):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def shot(name):
    wait()
    if len(sys.argv) > 1:
        view.grabWindow().save(f"{sys.argv[1]}/{name}.png")


def click(x, y, button=Qt.MouseButton.LeftButton):
    QTest.mouseMove(view, QPoint(x, y))
    QTest.mouseClick(view, button, Qt.KeyboardModifier.NoModifier, QPoint(x, y))
    wait(80)


def text(s):
    for c in s:
        QTest.keyClick(view, c)
    wait(80)


view.requestActivate()
root.forceActiveFocus()
shot("start-home")
click(70, 150)
assert log.pop() == ("Firefox", ""), log
click(70, 150, Qt.MouseButton.RightButton)
assert root.findChild(QQuickItem, "itemMenu").isVisible()
shot("start-menu")
click(120, 175)
assert log.pop() == ("unpin", "applications:Firefox.desktop"), log

text("cal")  # just start typing, like on Windows
assert root.property("shown") == "search" and root.property("query") == "cal"
shot("start-search")
QTest.keyClick(view, Qt.Key.Key_Return)
assert log.pop() == ("Calculator", "")
QTest.keyClick(view, Qt.Key.Key_Down)
QTest.keyClick(view, Qt.Key.Key_Return)
assert log.pop() == ("Calendar", "")
QTest.keyClick(view, Qt.Key.Key_Escape)
assert root.property("shown") == "home"

click(590, 97)
assert root.property("shown") == "apps"
shot("start-apps")
QTest.keyClick(view, Qt.Key.Key_Escape)

click(620, 708)
assert root.findChild(QQuickItem, "powerMenu").isVisible()
shot("start-power")
click(540, 650)
assert log.pop() == ("Shut Down", ""), log
click(576, 708)
assert launched.pop() == "dsnakesos-control.desktop"
n = len(done)
QTest.keyClick(view, Qt.Key.Key_Escape)
assert len(done) == n + 1
assert not log and not errors, (log, errors)
print("Start menu OK")
os._exit(0)
