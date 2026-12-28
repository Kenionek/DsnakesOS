import QtQuick
import QtQuick.Controls.Basic

ApplicationWindow {
    id: win
    required property var backend
    readonly property var ways: ({
        picture: [["jpg", "JPG", "Opens everywhere, small files"], ["png", "PNG", "Best for drawings and screenshots"], ["pdf", "PDF", "All pictures in one document"]],
        video: [["mp4", "MP4", "Plays everywhere"], ["mp3", "MP3", "Only the sound"], ["gif", "GIF", "Moving picture of the first 15 seconds"]],
        sound: [["mp3", "MP3", "Plays everywhere"], ["m4a", "M4A", "For phones, small files"], ["wav", "WAV", "For editing, large files"], ["flac", "FLAC", "No loss of quality"]]
    })[backend.kind]
    readonly property bool sizes: backend.kind === "picture" || backend.kind === "video" && way === "mp4"
    property string way: ways[0][0]
    property string size: "same"
    width: 540; height: 600; minimumWidth: 440; minimumHeight: 540
    visible: true
    title: Look.tr("Convert or make smaller")
    color: Look.window
    Shortcut { sequence: "Esc"; onActivated: win.close() }
    Column {
        anchors { fill: parent; margins: 24 }
        spacing: 14
        Txt { width: parent.width; text: Look.tr("Convert or make smaller"); font { pixelSize: 20; weight: Font.DemiBold } }
        Txt { width: parent.width; elide: Text.ElideMiddle; color: Look.dim; text: (win.backend.names.length > 1 ? Look.tr(win.backend.names.length + " files") : win.backend.names[0]) + "  ·  " + win.backend.size }
        Column {
            width: parent.width; spacing: 8; enabled: !win.backend.busy
            Repeater {
                model: win.ways
                Rectangle {
                    id: one
                    required property var modelData
                    readonly property bool chosen: win.way === modelData[0]
                    signal clicked
                    onClicked: win.way = modelData[0]
                    objectName: "way-" + modelData[0]
                    width: parent.width; height: 58; radius: 16; color: chosen ? Look.accentSoft : area.containsMouse ? Look.hover : Look.card
                    border { width: chosen || activeFocus ? 2 : 0; color: Look.accent }
                    activeFocusOnTab: true
                    Accessible.role: Accessible.RadioButton; Accessible.name: modelData[1]; Accessible.checked: chosen
                    Keys.onSpacePressed: clicked()
                    Keys.onReturnPressed: clicked()
                    Txt { x: 18; anchors.verticalCenter: parent.verticalCenter; text: one.modelData[1]; font { pixelSize: 16; weight: Font.DemiBold } }
                    Txt { anchors { left: parent.left; leftMargin: 82; right: parent.right; rightMargin: 14; verticalCenter: parent.verticalCenter } elide: Text.ElideRight; color: Look.dim; text: Look.tr(one.modelData[2]) }
                    MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: one.clicked() }
                }
            }
        }
        Row {
            visible: win.sizes; spacing: 8; enabled: !win.backend.busy
            Txt { anchors.verticalCenter: parent.verticalCenter; text: Look.tr("Size"); color: Look.dim }
            Choice { text: Look.tr("As it is"); chosen: win.size === "same"; onClicked: win.size = "same" }
            Choice { text: Look.tr("Large"); chosen: win.size === "large"; onClicked: win.size = "large" }
            Choice { objectName: "small"; text: Look.tr("Small, to send"); chosen: win.size === "small"; onClicked: win.size = "small" }
        }
        Rectangle {
            visible: win.backend.busy; width: parent.width; height: 8; radius: 4; color: Look.track
            Rectangle { width: Math.max(8, parent.width * win.backend.far); height: 8; radius: 4; color: Look.accent }
        }
        Txt { objectName: "state"; width: parent.width; wrapMode: Text.WordWrap; font.pixelSize: 14; color: win.backend.done ? Look.good : Look.dim; text: win.backend.state || Look.tr("The new files come next to the old ones. The files you have stay as they are.") }
    }
    Row { anchors { right: parent.right; bottom: parent.bottom; margins: 24 } spacing: 10
        Choice { text: win.backend.busy ? Look.tr("Stop") : Look.tr("Close"); onClicked: win.backend.busy ? win.backend.stop() : win.close() }
        Choice { visible: win.backend.done; text: Look.tr("Show in folder"); onClicked: win.backend.show() }
        Choice { objectName: "start"; strong: true; enabled: !win.backend.busy; text: win.backend.busy ? Look.tr("Busy…") : Look.tr("Convert"); onClicked: win.backend.start(win.way, win.sizes ? win.size : "same") }
    }
}
