import QtQuick
import QtQuick.Controls.Basic

ApplicationWindow {
    id: win
    required property var backend
    property string page: "timers"
    property double now: Date.now()
    property var ends: backend.ends
    property var watch: backend.watch
    property int due: 0
    width: 500; height: 680; minimumWidth: 460; minimumHeight: 600
    visible: true
    title: Look.tr("DSnakes Timer")
    color: Look.window
    readonly property var days: ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]
    readonly property var longDays: ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    Shortcut { sequence: "Esc"; onActivated: win.close() }
    Shortcut { sequence: "Space"; enabled: win.page === "stopwatch"; onActivated: win.backend.press(win.watch.since ? "pause" : "start") }
    Timer { interval: 500; repeat: true; running: win.visible && win.visibility !== Window.Minimized; onTriggered: { win.now = Date.now(); if (win.page === "alarms" && ++win.due % 20 === 0) win.backend.look() } }
    Connections { target: win.backend; function onMessage(text) { ask.show(Look.tr("DSnakes Timer"), Look.tr(text), null) } }
    function two(n) { return String(n).padStart(2, "0") }
    function left(kind) { return Math.max(0, Math.ceil(((ends[kind] || 0) - now) / 1000)) }
    function clock(s) { return (s >= 3600 ? Math.floor(s / 3600) + ":" : "") + two(Math.floor(s / 60) % 60) + ":" + two(s % 60) }
    function fine(s) { return clock(Math.floor(s)) + "." + two(Math.floor(s * 100) % 100) }
    function repeats(d) {
        if (!d.length) return Look.tr("Once")
        if (d.length === 7) return Look.tr("Every day")
        if (d.join() === "0,1,2,3,4") return Look.tr("Weekdays")
        if (d.join() === "5,6") return Look.tr("Weekend")
        return d.map(i => Look.tr(days[i])).join(", ")
    }
    function until(next) {
        const m = Math.max(1, Math.ceil((next - now) / 60000)), h = Math.floor(m / 60)
        return h >= 48 ? Look.tr("in " + Math.floor(h / 24) + " days") : h ? Look.tr("in " + h + " h " + m % 60 + " min") : Look.tr("in " + m + " min")
    }

    component Field: Rectangle {
        property alias text: input.text
        property alias most: input.maximumLength
        property alias hint: help.text
        property alias input: input
        signal accepted
        height: 42; radius: 14; color: Look.card
        border { width: input.activeFocus ? 2 : 0; color: Look.accent }
        TextInput { id: input; anchors { fill: parent; leftMargin: 14; rightMargin: 14 } verticalAlignment: TextInput.AlignVCenter; color: Look.text; font.pixelSize: 16; clip: true; selectByMouse: true; selectionColor: Look.accent; onAccepted: parent.accepted() }
        Txt { id: help; anchors { left: parent.left; leftMargin: 14; verticalCenter: parent.verticalCenter } color: Look.dim; visible: !input.text }
    }

    Row {
        id: tabs
        anchors { top: parent.top; horizontalCenter: parent.horizontalCenter; topMargin: 18 } spacing: 8
        Repeater {
            model: [["timers", "Timer"], ["alarms", "Alarms"], ["stopwatch", "Stopwatch"]]
            Choice { required property var modelData; objectName: "tab-" + modelData[0]; text: Look.tr(modelData[1]); chosen: win.page === modelData[0]; onClicked: win.page = modelData[0] }
        }
    }

    // --- Timers
    Column {
        visible: win.page === "timers"
        anchors { left: parent.left; right: parent.right; top: tabs.bottom; margins: 20 }
        spacing: 14
        Repeater {
            model: [
                { id: "focus", title: Look.tr("Focus"), text: Look.tr("No pop-ups until it's over"), times: [15, 25, 50, 90] },
                { id: "alarm", title: Look.tr("Timer"), text: Look.tr("Tells you when the time is up"), times: [5, 10, 30, 60] },
                { id: "off", title: Look.tr("Turn off this PC"), text: Look.tr("Warns you a minute before, and you can still say no"), times: [15, 30, 60, 120] }
            ]
            Rectangle {
                id: card
                required property var modelData
                readonly property int seconds: win.left(modelData.id)
                width: parent.width; height: 160; radius: 22; color: seconds ? Look.accentSoft : Look.card
                Column {
                    anchors { fill: parent; margins: 20 }
                    spacing: 6
                    Txt { text: card.modelData.title; font { pixelSize: 18; weight: Font.DemiBold } }
                    Txt { width: parent.width; elide: Text.ElideRight; text: card.modelData.text; color: Look.dim; font.pixelSize: 13 }
                    Item { width: 1; height: 8 }
                    Row {
                        visible: !card.seconds; spacing: 6
                        Repeater {
                            model: card.modelData.times
                            Choice { required property int modelData; objectName: card.modelData.id + modelData; width: 76; text: modelData < 60 ? modelData + Look.tr(" min") : modelData / 60 + " h"; onClicked: win.backend.begin(card.modelData.id, modelData) }
                        }
                        Field {
                            objectName: "own-" + card.modelData.id
                            width: 82; height: 38; radius: 19; most: 4; hint: Look.tr("Other")
                            input.validator: IntValidator { bottom: 1; top: 1440 }
                            Accessible.name: Look.tr("Minutes")
                            onAccepted: { win.backend.begin(card.modelData.id, parseInt(text)); text = "" }
                        }
                    }
                    Row {
                        visible: card.seconds > 0; spacing: 20
                        Txt { width: 200; text: win.clock(card.seconds); font { pixelSize: 40; weight: Font.Bold; features: { "tnum": 1 } } }
                        Choice { objectName: "stop-" + card.modelData.id; anchors.verticalCenter: parent.verticalCenter; text: Look.tr("Stop"); onClicked: win.backend.stop(card.modelData.id) }
                    }
                }
            }
        }
        Txt { width: parent.width; wrapMode: Text.WordWrap; color: Look.dim; font.pixelSize: 13; text: Look.tr("Other: type the minutes and press Enter.") }
    }

    // --- Alarms
    ListView {
        id: list
        objectName: "alarms"
        visible: win.page === "alarms"
        anchors { left: parent.left; right: parent.right; top: tabs.bottom; bottom: foot.top; margins: 20 }
        clip: true; spacing: 10; boundsBehavior: Flickable.StopAtBounds
        model: win.backend.alarms
        ScrollBar.vertical: ScrollBar { }
        delegate: Rectangle {
            id: alarm
            required property var modelData
            width: list.width; height: 88; radius: 20; color: area.containsMouse ? Look.hover : Look.card
            border { width: activeFocus ? 2 : 0; color: Look.accent }
            objectName: "alarm-" + modelData.id
            activeFocusOnTab: true
            signal clicked
            onClicked: edit.change(modelData)
            Keys.onReturnPressed: clicked()
            Accessible.role: Accessible.Button; Accessible.name: modelData.at + " " + modelData.name
            MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: alarm.clicked() }
            Txt { id: at; x: 20; anchors.verticalCenter: parent.verticalCenter; text: alarm.modelData.at; opacity: alarm.modelData.on ? 1 : 0.5; font { pixelSize: 34; weight: Font.Bold; features: { "tnum": 1 } } }
            Column {
                anchors { left: at.right; leftMargin: 18; right: turn.left; rightMargin: 12; verticalCenter: parent.verticalCenter } spacing: 3
                Txt { width: parent.width; elide: Text.ElideRight; font.weight: Font.Medium; text: alarm.modelData.name || Look.tr("Alarm") }
                Txt { width: parent.width; elide: Text.ElideRight; color: Look.dim; font.pixelSize: 13; text: win.repeats(alarm.modelData.days) + (alarm.modelData.on ? "  ·  " + win.until(alarm.modelData.next) : "") }
            }
            Toggle { id: turn; objectName: "switch-" + alarm.modelData.id; anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter } checked: alarm.modelData.on; Accessible.name: alarm.modelData.at; onToggled: win.backend.switch(alarm.modelData.id, checked) }
        }
        Txt { anchors.centerIn: parent; width: parent.width - 60; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; visible: list.count === 0; color: Look.dim; text: Look.tr("No alarms yet.") }
    }
    Item {
        id: foot
        visible: win.page === "alarms"
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 20 } height: 42
        Choice { id: more; objectName: "new"; strong: true; text: Look.tr("New alarm"); anchors.verticalCenter: parent.verticalCenter; onClicked: edit.change(null) }
        Txt { anchors { left: more.right; leftMargin: 16; right: parent.right; verticalCenter: parent.verticalCenter } wrapMode: Text.WordWrap; color: Look.dim; font.pixelSize: 13; text: Look.tr("The PC has to be on and awake to ring.") }
    }
    Popup {
        id: edit
        objectName: "edit"
        property int number: 0
        property var days: []
        property bool wrong: false
        function change(alarm) {
            const d = new Date(Date.now() + 3600000)
            wrong = false; number = alarm ? alarm.id : 0; days = alarm ? alarm.days : []
            at.text = alarm ? alarm.at : win.two(d.getHours()) + ":00"
            name.text = alarm ? alarm.name : ""
            open(); at.input.forceActiveFocus(); at.input.selectAll()
        }
        function keep() { if (win.backend.keep(number, at.text, days, name.text)) close(); else wrong = true }
        anchors.centerIn: Overlay.overlay; width: 420; padding: 24; modal: true; focus: true
        background: Rectangle { radius: 22; color: Look.popup; border { color: Look.hover; width: 1 } }
        Overlay.modal: Rectangle { color: "#99000000" }
        contentItem: Column {
            spacing: 16
            Txt { text: Look.tr(edit.number ? "Change alarm" : "New alarm"); font { pixelSize: 19; weight: Font.DemiBold } }
            Row {
                spacing: 14
                Field { id: at; objectName: "at"; width: 130; height: 58; radius: 18; most: 5; input.font { pixelSize: 30; weight: Font.Bold; features: { "tnum": 1 } } input.horizontalAlignment: TextInput.AlignHCenter; Accessible.name: Look.tr("Time"); onAccepted: edit.keep() }
                Txt { anchors.verticalCenter: parent.verticalCenter; width: 220; wrapMode: Text.WordWrap; visible: edit.wrong; color: "#ef8a3d"; font.pixelSize: 13; text: Look.tr("Type a time like 07:30") }
            }
            Field { id: name; objectName: "name"; width: parent.width; most: 60; hint: Look.tr("Name, if you like"); onAccepted: edit.keep() }
            Row {
                spacing: 6
                Repeater {
                    model: 7
                    Choice { required property int index; objectName: "day-" + index; width: 48; text: Look.tr(win.days[index]); Accessible.name: Look.tr(win.longDays[index]); chosen: edit.days.indexOf(index) >= 0; onClicked: edit.days = chosen ? edit.days.filter(d => d !== index) : edit.days.concat(index).sort() }
                }
            }
            Txt { color: Look.dim; font.pixelSize: 13; text: edit.days.length ? win.repeats(edit.days) : Look.tr("No day chosen: it rings once.") }
            Row {
                anchors.right: parent.right; spacing: 10
                Choice { objectName: "remove"; visible: edit.number > 0; text: Look.tr("Remove"); onClicked: { win.backend.forget(edit.number); edit.close() } }
                Choice { objectName: "keep"; strong: true; text: Look.tr("Save"); onClicked: edit.keep() }
            }
        }
    }

    // --- Stopwatch
    Column {
        id: dial
        visible: win.page === "stopwatch"
        anchors { left: parent.left; right: parent.right; top: tabs.bottom; margins: 20; topMargin: 44 }
        spacing: 26
        Txt {
            id: count
            objectName: "count"
            property real seconds: win.watch.before + (win.watch.since ? Math.max(0, tick.moment - win.watch.since) / 1000 : 0)
            anchors.horizontalCenter: parent.horizontalCenter
            text: win.fine(seconds); font { pixelSize: 64; weight: Font.Bold; features: { "tnum": 1 } }
            Timer { id: tick; property double moment: Date.now(); interval: 40; repeat: true; running: win.page === "stopwatch" && win.watch.since > 0 && win.visible && win.visibility !== Window.Minimized; triggeredOnStart: true; onTriggered: moment = Date.now() }
        }
        Row {
            anchors.horizontalCenter: parent.horizontalCenter; spacing: 10
            Choice { objectName: "go"; strong: !win.watch.since; width: 130; text: Look.tr(win.watch.since ? "Pause" : "Start"); onClicked: win.backend.press(win.watch.since ? "pause" : "start") }
            Choice { objectName: "lap"; visible: win.watch.since > 0; width: 130; text: Look.tr("Lap"); onClicked: win.backend.press("lap") }
            Choice { objectName: "clear"; visible: !win.watch.since && win.watch.before > 0; width: 130; text: Look.tr("Clear"); onClicked: win.backend.press("clear") }
        }
    }
    ListView {
        objectName: "laps"
        visible: win.page === "stopwatch"
        anchors { left: parent.left; right: parent.right; top: dial.bottom; bottom: parent.bottom; margins: 20; topMargin: 26 }
        clip: true; spacing: 6; boundsBehavior: Flickable.StopAtBounds
        model: win.watch.laps.length
        ScrollBar.vertical: ScrollBar { }
        delegate: Rectangle {
            id: lap
            required property int index
            readonly property int n: win.watch.laps.length - 1 - index
            width: ListView.view.width; height: 44; radius: 14; color: Look.card
            Txt { x: 18; anchors.verticalCenter: parent.verticalCenter; color: Look.dim; text: Look.tr("Lap " + (lap.n + 1)) }
            Txt { anchors.centerIn: parent; font { weight: Font.Medium; features: { "tnum": 1 } } text: win.fine((win.watch.laps[lap.n] || 0) - (lap.n > 0 ? win.watch.laps[lap.n - 1] : 0)) }
            Txt { anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter } color: Look.dim; font { features: { "tnum": 1 } } text: win.fine(win.watch.laps[lap.n] || 0) }
        }
    }
    Ask { id: ask }
}
