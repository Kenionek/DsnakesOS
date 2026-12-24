import QtQuick
import QtQuick.Controls.Basic

// Update: one button for the system, DsnakesOS, DSnakes Browse and store apps
ApplicationWindow {
    id: win
    required property var backend
    readonly property var view: backend.view
    width: 560; height: 480; minimumWidth: 460; minimumHeight: 420
    visible: true
    title: Look.tr("Update")
    color: Look.window
    Shortcut { sequence: "Esc"; onActivated: win.close() }
    Column {
        anchors { left: parent.left; right: parent.right; top: parent.top; margins: 28 }
        spacing: 16
        Image { sourceSize: Qt.size(56, 56); source: "image://icon/" + (win.view.good ? "dsnakes" : "system-software-update") }
        Txt { objectName: "title"; width: parent.width; wrapMode: Text.WordWrap; text: Look.tr(win.view.title); font { pixelSize: 26; weight: Font.DemiBold } }
        Rectangle { // progress
            objectName: "bar"
            visible: win.view.progress > -2
            width: parent.width; height: 8; radius: 4; color: Look.track; clip: true
            Accessible.role: Accessible.ProgressBar; Accessible.name: win.view.text
            Rectangle {
                id: fill
                readonly property bool known: win.view.progress >= 0
                height: 8; radius: 4; color: Look.accent
                width: known ? parent.width * win.view.progress : parent.width * 0.3
                x: known ? 0 : slide.at * (parent.width - width)
                Behavior on width { enabled: fill.known; NumberAnimation { duration: 400 } }
            }
            SequentialAnimation {
                id: slide
                property real at: 0
                running: win.visible && win.view.progress === -1; loops: Animation.Infinite
                NumberAnimation { target: slide; property: "at"; from: 0; to: 1; duration: 1400; easing.type: Easing.InOutQuad }
                NumberAnimation { target: slide; property: "at"; from: 1; to: 0; duration: 1400; easing.type: Easing.InOutQuad }
            }
        }
        Txt { objectName: "text"; width: parent.width; wrapMode: Text.WordWrap; lineHeight: 1.25; text: Look.tr(win.view.text); color: Look.dim }
        Flow {
            width: parent.width; spacing: 8; height: Math.min(implicitHeight, 124); clip: true
            Repeater {
                model: win.view.names
                Rectangle {
                    required property string modelData
                    width: Math.min(name.implicitWidth + 24, parent.width); height: 32; radius: 16; color: Look.card
                    Txt { id: name; anchors.centerIn: parent; width: Math.min(implicitWidth, parent.width - 24); elide: Text.ElideRight; text: Look.tr(parent.modelData); font.pixelSize: 13 }
                }
            }
        }
    }
    Row {
        anchors { left: parent.left; bottom: parent.bottom; margins: 28 }
        spacing: 10
        Choice { objectName: "main"; visible: text !== ""; strong: true; focus: true; text: Look.tr(win.view.main); onClicked: win.backend.main() }
        Choice { objectName: "side"; visible: text !== ""; text: Look.tr(win.view.side); onClicked: win.backend.fix() }
        Choice { objectName: "details"; visible: win.view.details; text: Look.tr("Show details"); onClicked: win.backend.details() }
    }
}
