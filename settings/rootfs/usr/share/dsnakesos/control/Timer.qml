import QtQuick
import QtQuick.Controls.Basic

ApplicationWindow {
    id: win
    required property var backend
    property double now: Date.now()
    property var ends: backend.ends
    width: 460; height: 600; minimumWidth: 400; minimumHeight: 560
    visible: true
    title: Look.tr("DSnakes Timer")
    color: Look.window
    Shortcut { sequence: "Esc"; onActivated: win.close() }
    Timer { interval: 500; repeat: true; running: win.visible && win.visibility !== Window.Minimized; onTriggered: win.now = Date.now() }
    function left(kind) { return Math.max(0, Math.ceil(((ends[kind] || 0) - now) / 1000)) }
    function clock(s) { const two = n => String(n).padStart(2, "0"); return (s >= 3600 ? Math.floor(s / 3600) + ":" : "") + two(Math.floor(s / 60) % 60) + ":" + two(s % 60) }

    Column {
        anchors { fill: parent; margins: 20 }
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
                width: parent.width; height: 172; radius: 22; color: seconds ? Look.accentSoft : Look.card
                Column {
                    anchors { fill: parent; margins: 20 }
                    spacing: 6
                    Txt { text: card.modelData.title; font { pixelSize: 18; weight: Font.DemiBold } }
                    Txt { width: parent.width; elide: Text.ElideRight; text: card.modelData.text; color: Look.dim; font.pixelSize: 13 }
                    Item { width: 1; height: 8 }
                    Row {
                        visible: !card.seconds; spacing: 8
                        Repeater {
                            model: card.modelData.times
                            Choice { required property int modelData; objectName: card.modelData.id + modelData; width: 86; text: modelData < 60 ? modelData + Look.tr(" min") : modelData / 60 + " h"; onClicked: win.backend.begin(card.modelData.id, modelData) }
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
    }
}
