#!/usr/bin/env python3
"""The panel with notifications you missed, with a stand-in for KDE's list. Needs PySide6.
   test-missed.py [SCREENSHOT_DIR]"""
import os
import re
import sys
from pathlib import Path

os.environ.update(QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software")
SHARE = Path(__file__).resolve().parent.parent / "settings/rootfs/usr/share"
UI = SHARE / "plasma/plasmoids/com.dsnakes.missed/contents/ui"
ICONS = SHARE / "icons/hicolor/scalable/actions"

from PySide6.QtCore import QDateTime, QEventLoop, QPointF, QTimer, QUrl  # noqa: E402
from PySide6.QtGui import QGuiApplication  # noqa: E402
from PySide6.QtQml import QQmlComponent  # noqa: E402
from PySide6.QtQuick import QQuickItem, QQuickView  # noqa: E402, F401

app = QGuiApplication([])
view = QQuickView()
errors, used, removed, cleared = [], [], [], []
view.engine().warnings.connect(lambda w: errors.extend(x.toString() for x in w))
icon = QQmlComponent(view.engine())
icon.setData(f'import QtQuick\nImage {{ property var name: ""; source: name ? "{ICONS.as_uri()}/" + (String(name).startsWith("dsnakes-sym-") ? name : "dsnakes-sym-globe") + ".svg" : ""; sourceSize: Qt.size(44, 44) }}'.encode(), QUrl())
make = QQmlComponent(view.engine())
make.setData(b'''import QtQuick
ListModel {
    dynamicRoles: true
    Component.onCompleted: {
        const now = Date.now()
        const add = more => append(Object.assign({ isGroup: false, isInGroup: false, isGroupExpanded: false, groupChildrenCount: 0, expandedGroupChildrenCount: 0, read: false, expired: true, hasDefaultAction: false, applicationName: "", applicationIconName: "", iconName: "", desktopEntry: "", summary: "", body: "", created: new Date(now - 60000), updated: new Date(NaN) }, more))
        add({ applicationName: "DSnakes Network", applicationIconName: "dsnakes", desktopEntry: "dsnakesos-friends", isGroup: true, groupChildrenCount: 5, expandedGroupChildrenCount: 3 })
        add({ applicationName: "DSnakes Network", isInGroup: true, summary: "Ola sent you a message", body: "<?xml version=\\"1.0\\"?><html>Are you <b>coming</b> tonight? 2 &lt; 3 &amp;lt; <img src=\\"http://127.0.0.1:9/x.png\\"/></html>\n", hasDefaultAction: true, expired: false })
        add({ applicationName: "DSnakes Network", isInGroup: true, summary: "Jan likes your post" })
        add({ applicationName: "DSnakes Network", isInGroup: true, read: true, summary: "Your Daily streak is 12 days", created: new Date(now - 3 * 86400000) })
        add({ applicationName: "Phone", applicationIconName: "phone", desktopEntry: "dsnakesos-phone", summary: "Missed call", body: "Mum<br/>two times", created: new Date(now - 7200000) })
        add({ applicationName: "Odd", desktopEntry: "a; reboot", summary: "Backup is done", read: true, created: new Date(now - 9000000) })
    }
}''', QUrl())
model = make.create()
assert model, make.errors()
view.setColor("#1a211d")
view.setInitialProperties({"model": model, "icon": icon, "language": "en", "since": QDateTime.currentDateTime().addSecs(-3600), "quiet": True})
view.setSource(QUrl.fromLocalFile(str(UI / "MissedView.qml")))
assert view.status() == QQuickView.Status.Ready, view.errors()
root = view.rootObject()
root.use.connect(lambda row, alive, name: used.append((row, alive, name)))
root.remove.connect(removed.append)
root.clear.connect(lambda: cleared.append(1))


def wait(ms=200):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def find(name):
    todo = [root]
    while todo:
        found = todo.pop()
        if found.objectName() == name:
            return found
        todo += found.childItems()
    return None


def texts():
    todo, found = [root], []
    while todo:
        i = todo.pop()
        if i.isVisible() and i.property("text"):
            found.append(i.property("text"))
        todo += i.childItems()
    return found


view.show()
wait()
view.resize(400, round(root.property("implicitHeight")))
wait()
seen = texts()
assert "Are you coming tonight? 2 < 3 &lt;" in seen and "Mum\ntwo times" in seen, seen
assert seen.count("DSnakes Network") == 0 and "DSnakes Network  5" in seen, "the name once, with how many"
assert any(re.fullmatch(r"\d\d:\d\d", t) for t in seen) and any(re.fullmatch(r"\d\d/\d\d \d\d:\d\d", t) for t in seen), seen
if len(sys.argv) > 1:
    view.grabWindow().save(f"{sys.argv[1]}/missed.png")
assert [find(f"row-{i}").property("fresh") for i in (1, 2, 3, 4)] == [True, True, False, False]
find("row-1").clicked.emit()
find("row-4").clicked.emit()
find("remove-2").clicked.emit()
find("clear").clicked.emit()
assert used == [(1, True, ""), (4, False, "dsnakesos-phone")] and removed == [2] and cleared == [1], (used, removed, cleared)
find("more-0").clicked.emit()
wait()
assert "Show less" in texts()
# Only the name of a program can be started
rule = re.search(r"/(\^.*?\$)/\.test\(app\)", (UI / "main.qml").read_text())[1]
assert re.fullmatch(rule, "org.kde.dolphin") and not any(re.fullmatch(rule, x) for x in ("a; reboot", "-x", "", "a b", "$(x)", "../x"))
for language in ("nl", "de", "fr", "es", "pl"):
    root.setProperty("language", language)
    wait(30)
model.metaObject().invokeMethod(model, "clear")
wait()
root.setProperty("language", "en")
wait()
assert find("none").isVisible() and not find("clear").isVisible()
# The calendar: Monday first, your alarms and reminders under their day
calendar = find("calendar")
looked, opened = [], []
root.look.connect(lambda y, m: looked.append((y, m)))
root.openEntry.connect(opened.append)
calendar.setProperty("today", QDateTime(2026, 12, 30, 12, 0, 0))
calendar.setProperty("year", 2026)
calendar.setProperty("month", 11)
calendar.setProperty("chosen", "2026-12-30")
root.setProperty("entries", [{"day": "2026-12-30", "at": "18:00", "title": "Shopping", "id": "6162"}, {"day": "2026-12-31", "at": "07:30", "title": "Work", "id": "alarms"}])
wait()
first, second = find("day-2026-11-30"), find("day-2027-01-10")
assert first and second and not find("day-2026-11-29") and not find("day-2027-01-11"), "six weeks from Monday"
assert first.mapToScene(QPointF(0, 0)).x() < 40 and find("day-2026-12-30").property("busy") and not find("day-2026-12-29").property("busy")
assert "December 2026" in texts() and "Wednesday 30 December" in texts() and "Shopping" in texts() and "Mon" in texts(), texts()
view.resize(400, round(root.property("implicitHeight")))
wait()
assert root.property("implicitHeight") <= 640, "has to fit a small screen"
if len(sys.argv) > 1:
    view.grabWindow().save(f"{sys.argv[1]}/calendar.png")
find("day-2026-12-31").clicked.emit()
wait()
find("entry-0").clicked.emit()
assert opened == ["alarms"], opened
find("day-2026-12-29").clicked.emit()
wait()
assert find("free").isVisible()
find("after").clicked.emit()
find("before").clicked.emit()
find("before").clicked.emit()
assert looked == [(2027, 0), (2026, 11), (2026, 10)], looked
root.setProperty("language", "pl")
wait()
assert any(t.startswith("Listopad") for t in texts()), texts()
root.metaObject().invokeMethod(root, "today")
now = QDateTime.currentDateTime().date()
assert looked[-1] == (now.year(), now.month() - 1)
rule = re.search(r"/(\^\(alarms.*?\$)/\.test\(id\)", (UI / "main.qml").read_text())[1]
assert re.fullmatch(rule, "alarms") and re.fullmatch(rule, "0aff") and not any(re.fullmatch(rule, x) for x in ("a; reboot", "", "$(x)", "-x"))
assert not errors, errors
print("missed OK")
