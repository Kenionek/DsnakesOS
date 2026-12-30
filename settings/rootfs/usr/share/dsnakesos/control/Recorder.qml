import QtQuick
import QtQuick.Controls.Basic

ApplicationWindow {
    id: win
    required property var backend
    property string from: "voice"
    property string playing: ""
    property string naming: ""
    property double now: Date.now()
    width: 560; height: 640; minimumWidth: 460; minimumHeight: 480
    visible: true
    title: Look.tr("DSnakes Recorder")
    color: Look.window
    function two(n) { return String(n).padStart(2, "0") }
    function clock(s) { s = Math.max(0, Math.floor(s)); return (s >= 3600 ? Math.floor(s / 3600) + ":" : "") + two(Math.floor(s / 60) % 60) + ":" + two(s % 60) }
    function date(ms) { const d = new Date(ms); return two(d.getDate()) + "/" + two(d.getMonth() + 1) + "/" + d.getFullYear() + " " + two(d.getHours()) + ":" + two(d.getMinutes()) }
    function press() { if (backend.recording) backend.stop(); else { if (voice.item) voice.item.stop(); playing = ""; now = Date.now(); backend.begin(from) } }
    onClosing: backend.stop()
    Shortcut { sequence: "Esc"; onActivated: win.naming ? win.naming = "" : win.close() }
    Timer { interval: 250; repeat: true; running: win.backend.recording; onTriggered: win.now = Date.now() }
    Connections { target: win.backend; function onMessage(text) { ask.show(Look.tr("DSnakes Recorder"), Look.tr(text), null) } }
    // Only loaded when you play something
    Loader { id: voice; active: false; source: "Voice.qml" }
    function play(file) {
        voice.active = true
        if (!voice.item) return
        voice.item.play(file.address); playing = file.path
    }

    Column {
        id: top
        anchors { top: parent.top; topMargin: 28; horizontalCenter: parent.horizontalCenter }
        spacing: 14
        Txt { objectName: "clock"; anchors.horizontalCenter: parent.horizontalCenter; text: win.clock(win.backend.recording ? (win.now - win.backend.began) / 1000 : 0); font { pixelSize: 46; weight: Font.Bold; features: { "tnum": 1 } } color: win.backend.recording ? Look.text : Look.dim }
        Rectangle {
            id: button
            objectName: "record"
            signal clicked
            onClicked: win.press()
            anchors.horizontalCenter: parent.horizontalCenter
            width: 92; height: 92; radius: 46; color: area.containsMouse ? "#f2677a" : "#e8495f"
            activeFocusOnTab: true
            border { width: activeFocus ? 3 : 0; color: Look.text }
            Accessible.role: Accessible.Button; Accessible.name: win.backend.recording ? Look.tr("Stop") : Look.tr("Record")
            Keys.onSpacePressed: clicked()
            Keys.onReturnPressed: clicked()
            Rectangle { anchors.centerIn: parent; width: win.backend.recording ? 30 : 40; height: width; radius: win.backend.recording ? 6 : 20; color: "white"; Behavior on radius { NumberAnimation { duration: 150 } } }
            MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: button.clicked() }
        }
        Row {
            anchors.horizontalCenter: parent.horizontalCenter; spacing: 10; enabled: !win.backend.recording
            Choice { objectName: "from-voice"; text: Look.tr("Microphone"); chosen: win.from === "voice"; onClicked: win.from = "voice" }
            Choice { objectName: "from-pc"; text: Look.tr("Sound of the PC"); chosen: win.from === "pc"; onClicked: win.from = "pc" }
        }
        Txt { anchors.horizontalCenter: parent.horizontalCenter; color: Look.dim; font.pixelSize: 13; text: win.backend.recording ? Look.tr("Recording…") : Look.tr("Recording other people? Ask them first.") }
    }
    ListView {
        id: list
        objectName: "files"
        anchors { fill: parent; margins: 20; topMargin: top.height + 52; bottomMargin: 66 }
        clip: true; spacing: 6; boundsBehavior: Flickable.StopAtBounds
        ScrollBar.vertical: ScrollBar { }
        model: win.backend.files
        delegate: Rectangle {
            id: file
            required property var modelData
            readonly property bool on: win.playing === modelData.path
            readonly property bool named: win.naming === modelData.path
            width: ListView.view.width; height: 64; radius: 16; color: on ? Look.accentSoft : Look.card
            component Mini: Rectangle {
                id: mini
                property string icon
                property string tip
                signal clicked
                width: 38; height: 38; radius: 19; color: spot.containsMouse ? Look.press : "transparent"
                activeFocusOnTab: true
                border { width: activeFocus ? 2 : 0; color: Look.accent }
                Accessible.role: Accessible.Button; Accessible.name: tip
                Keys.onSpacePressed: clicked()
                Sym { anchors.centerIn: parent; name: mini.icon }
                MouseArea { id: spot; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: mini.clicked() }
                ToolTip.visible: spot.containsMouse; ToolTip.delay: 500; ToolTip.text: tip
            }
            Mini { objectName: "play-" + file.modelData.name; x: 12; anchors.verticalCenter: parent.verticalCenter; enabled: !win.backend.recording; icon: file.on && voice.item && voice.item.playing ? "pause" : "play"; tip: Look.tr("Play"); onClicked: win.play(file.modelData) }
            Column {
                visible: !file.named
                anchors { left: parent.left; leftMargin: 62; right: buttons.left; rightMargin: 10; verticalCenter: parent.verticalCenter }
                spacing: 2
                Txt { width: parent.width; elide: Text.ElideRight; text: file.modelData.name }
                Txt { width: parent.width; elide: Text.ElideRight; color: Look.dim; font.pixelSize: 13; text: (file.on && voice.item ? win.clock(voice.item.position) + " / " : "") + win.clock(file.modelData.seconds) + "  ·  " + win.date(file.modelData.when) }
            }
            Rectangle {
                visible: file.named
                anchors { left: parent.left; leftMargin: 58; right: buttons.left; rightMargin: 10; verticalCenter: parent.verticalCenter }
                height: 38; radius: 12; color: Look.hover; border { width: 2; color: box.bad ? "#ef8a3d" : Look.accent }
                TextInput {
                    id: box
                    property bool bad: false
                    objectName: "name-" + file.modelData.name
                    anchors { fill: parent; leftMargin: 12; rightMargin: 12 }
                    verticalAlignment: TextInput.AlignVCenter; clip: true; color: Look.text; font.pixelSize: 15; selectByMouse: true; selectionColor: Look.accent
                    onVisibleChanged: if (visible) { text = file.modelData.name; bad = false; forceActiveFocus(); selectAll() }
                    onTextEdited: bad = false
                    onAccepted: { if (file.on && voice.item) { voice.item.stop(); win.playing = "" } const all = win; if (all.backend.rename(file.modelData.path, text)) all.naming = ""; else bad = true  /* this line is gone after a new name */ }
                }
            }
            Row {
                id: buttons
                anchors { right: parent.right; rightMargin: 10; verticalCenter: parent.verticalCenter }
                Mini { objectName: "rename-" + file.modelData.name; icon: "pen"; tip: Look.tr("Rename"); onClicked: win.naming = file.named ? "" : file.modelData.path }
                Mini { icon: "folder"; tip: Look.tr("Show"); onClicked: win.backend.show(file.modelData.path) }
                Mini { objectName: "trash-" + file.modelData.name; icon: "trash"; tip: Look.tr("Move to the trash"); onClicked: { if (file.on && voice.item) { voice.item.stop(); win.playing = "" } win.backend.trash(file.modelData.path) } }
            }
        }
        Txt { anchors.centerIn: parent; visible: list.count === 0; color: Look.dim; text: Look.tr("Your recordings come here.") }
    }
    Choice { anchors { left: parent.left; bottom: parent.bottom; margins: 20 } text: Look.tr("Open the folder"); onClicked: win.backend.show("") }
    Ask { id: ask; objectName: "ask" }
}
