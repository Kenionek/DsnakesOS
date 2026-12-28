import QtQuick
import QtQuick.Controls.Basic

ApplicationWindow {
    id: win
    required property var backend
    readonly property bool failed: backend.problem !== ""
    width: 560; height: 430; minimumWidth: 480; minimumHeight: 400
    visible: true
    title: Look.tr("Install DsnakesOS")
    color: Look.window
    Column {
        anchors { left: parent.left; right: parent.right; margins: 40; verticalCenter: parent.verticalCenter }
        spacing: 16
        Image { anchors.horizontalCenter: parent.horizontalCenter; sourceSize: Qt.size(96, 96); source: "image://icon/dsnakes"
            SequentialAnimation on scale { running: !win.failed; loops: Animation.Infinite; NumberAnimation { to: 1.06; duration: 900; easing.type: Easing.InOutQuad } NumberAnimation { to: 1; duration: 900; easing.type: Easing.InOutQuad } } }
        Txt { width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; font { pixelSize: 21; weight: Font.DemiBold } text: win.failed ? Look.tr("The installer could not be opened") : Look.tr("Getting the installer ready") }
        Txt { objectName: "text"; width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; color: Look.dim
            text: win.failed ? Look.tr("Most of the time this is the internet. Check your connection and try again. Nothing on this PC has changed.") : Look.tr(win.backend.text) + "…" }
        Row {
            visible: !win.failed; anchors.horizontalCenter: parent.horizontalCenter; spacing: 8
            Repeater { model: 3; Rectangle { required property int index; width: 90; height: 6; radius: 3; color: index <= win.backend.far ? Look.accent : Look.track
                SequentialAnimation on opacity { running: index === win.backend.far && !win.failed; alwaysRunToEnd: true; loops: Animation.Infinite; NumberAnimation { to: 0.4; duration: 700 } NumberAnimation { to: 1; duration: 700 } } } }
        }
        Txt { visible: !win.failed; width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; color: Look.dim; font.pixelSize: 13; text: Look.tr("This takes about a minute. Nothing on this PC changes until you say so.") }
        Rectangle { visible: win.failed; width: parent.width; height: Math.min(110, why.height + 20); radius: 12; color: Look.card; clip: true
            Txt { id: why; x: 14; y: 10; width: parent.width - 28; wrapMode: Text.WrapAnywhere; font { pixelSize: 12; family: "monospace" } color: Look.dim; text: win.backend.problem } }
        Row { visible: win.failed; anchors.horizontalCenter: parent.horizontalCenter; spacing: 10
            Choice { text: Look.tr("Open network settings"); onClicked: win.backend.network() }
            Choice { objectName: "again"; strong: true; text: Look.tr("Try again"); onClicked: win.backend.again() } }
    }
}
