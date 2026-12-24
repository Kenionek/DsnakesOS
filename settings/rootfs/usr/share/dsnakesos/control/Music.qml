import QtQuick
import QtQuick.Controls.Basic

// Plays the music people share on DSnakes Social
ApplicationWindow {
    id: win
    required property var backend
    property string words: ""
    readonly property var shown: backend.tracks.filter(t => (t.title + " " + t.artist).toLowerCase().indexOf(words.toLowerCase()) >= 0)
    readonly property var now: backend.current
    function clock(s) { s = Math.max(0, Math.floor(s)); return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0") }
    width: 900; height: 700; minimumWidth: 640; minimumHeight: 460
    visible: true
    title: now ? now.title + Look.tr(" · DSnakes Music") : Look.tr("DSnakes Music")
    color: Look.window
    Shortcut { sequence: "Space"; enabled: !find.activeFocus; onActivated: win.backend.toggle() }
    Shortcut { sequence: "Ctrl+F"; onActivated: find.forceActiveFocus() }

    component Cover: Rectangle {
        property string address
        radius: 10; clip: true
        gradient: Gradient { GradientStop { position: 0; color: "#ff6b81" } GradientStop { position: 1; color: "#e84262" } }
        Image { anchors.centerIn: parent; width: parent.width * 0.62; height: width; mipmap: true; source: "image://icon/dsnakes-music"; sourceSize: Qt.size(128, 128) }
        Image { anchors.fill: parent; source: parent.address; asynchronous: true; fillMode: Image.PreserveAspectCrop; sourceSize: Qt.size(160, 160) }
    }
    component Round: Rectangle {
        id: round
        property alias symbol: sign.text
        property string name
        property bool strong: false
        signal clicked
        width: strong ? 50 : 40; height: width; radius: width / 2
        color: strong ? Look.accent : area.containsMouse ? Look.hover : "transparent"
        activeFocusOnTab: true
        border { width: activeFocus ? 2 : 0; color: Look.text }
        Accessible.name: name; Accessible.role: Accessible.Button
        Keys.onReturnPressed: clicked()
        Text { id: sign; anchors.centerIn: parent; color: round.strong ? Look.onAccent : Look.text; font.pixelSize: round.strong ? 20 : 17; textFormat: Text.PlainText }
        MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: round.clicked() }
    }

    Row {
        id: top
        x: 28; y: 22; spacing: 14; width: parent.width - 56; height: 44
        Txt { id: heading; anchors.verticalCenter: parent.verticalCenter; text: Look.tr("DSnakes Music"); font { pixelSize: 24; weight: Font.DemiBold } }
        Rectangle {
            anchors.verticalCenter: parent.verticalCenter
            width: parent.width - heading.width - site.width - 28; height: 40; radius: 20; color: Look.card; border { width: find.activeFocus ? 2 : 0; color: Look.accent }
            TextInput { id: find; anchors { fill: parent; leftMargin: 18; rightMargin: 18 } verticalAlignment: Text.AlignVCenter; color: Look.text; font.pixelSize: 15; clip: true; onTextChanged: win.words = text
                Txt { visible: !find.text; anchors.verticalCenter: parent.verticalCenter; text: Look.tr("Find a song or artist"); color: Look.dim } }
        }
        Choice { id: site; anchors.verticalCenter: parent.verticalCenter; text: Look.tr("Open in browser"); onClicked: win.backend.site() }
    }
    ListView {
        id: list
        anchors { left: parent.left; right: parent.right; top: top.bottom; bottom: bar.top; margins: 20; topMargin: 16; bottomMargin: 8 }
        clip: true; spacing: 4; boundsBehavior: Flickable.StopAtBounds
        model: win.shown
        ScrollBar.vertical: ScrollBar { }
        onAtYEndChanged: if (atYEnd && count > 0 && !win.words) win.backend.more()
        delegate: Rectangle {
            id: row
            required property var modelData
            readonly property bool on: win.now !== null && win.now !== undefined && win.now.id === modelData.id
            objectName: "track"
            width: list.width - 12; height: 62; radius: 14
            color: on ? Look.accentSoft : area.containsMouse ? Look.hover : "transparent"
            Cover { id: cover; x: 9; anchors.verticalCenter: parent.verticalCenter; width: 44; height: 44; address: row.modelData.cover }
            Column {
                anchors { left: cover.right; leftMargin: 14; right: time.left; rightMargin: 12; verticalCenter: parent.verticalCenter }
                Txt { width: parent.width; elide: Text.ElideRight; text: row.modelData.title; color: row.on ? Look.good : Look.text }
                Txt { width: parent.width; elide: Text.ElideRight; text: row.modelData.artist; color: Look.dim; font.pixelSize: 13 }
            }
            Txt { id: time; anchors { right: parent.right; rightMargin: 16; verticalCenter: parent.verticalCenter } text: row.modelData.seconds ? win.clock(row.modelData.seconds) : ""; color: Look.dim; font.pixelSize: 13 }
            MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: win.backend.play(row.modelData.id) }
        }
    }
    Column {
        anchors.centerIn: list; width: Math.min(list.width - 40, 460); spacing: 14; visible: win.shown.length === 0
        Txt { width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; color: Look.dim; text: win.backend.busy ? Look.tr("Loading…") : win.backend.problem || (win.words ? Look.tr("Nothing found.") : Look.tr("No music yet.")) }
        Choice { anchors.horizontalCenter: parent.horizontalCenter; visible: win.backend.problem !== "" && !win.backend.busy; text: Look.tr("Try again"); onClicked: win.backend.reload() }
    }
    Rectangle {
        id: bar
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
        height: 96; color: Look.side
        Slider {
            id: seek
            anchors { left: parent.left; right: parent.right; top: parent.top; topMargin: -8 }
            height: 16; from: 0; to: Math.max(1, win.backend.length); enabled: win.backend.length > 0
            Accessible.name: Look.tr("Position in the song")
            value: pressed ? value : win.backend.position
            onPressedChanged: if (!pressed) win.backend.seek(value)
            background: Rectangle { y: 6; width: seek.width; height: 4; color: Look.track; Rectangle { width: seek.visualPosition * parent.width; height: 4; color: Look.accent } }
            handle: Rectangle { x: seek.visualPosition * (seek.width - 14); y: 1; width: 14; height: 14; radius: 7; color: Look.accent; visible: seek.hovered || seek.pressed }
        }
        Cover { id: art; x: 24; anchors { verticalCenter: parent.verticalCenter; verticalCenterOffset: 4 } width: 56; height: 56; visible: !!win.now; address: win.now ? win.now.cover : "" }
        Column {
            anchors { left: art.right; leftMargin: 14; right: buttons.left; rightMargin: 14; verticalCenter: art.verticalCenter }
            Txt { width: parent.width; elide: Text.ElideRight; text: win.now ? win.now.title : Look.tr("Pick a song"); font.weight: Font.Medium }
            Txt { width: parent.width; elide: Text.ElideRight; text: win.now ? win.now.artist : ""; color: Look.dim; font.pixelSize: 13 }
        }
        Row {
            id: buttons
            anchors { horizontalCenter: parent.horizontalCenter; verticalCenter: art.verticalCenter } spacing: 10
            Round { symbol: "⏮\uFE0E"; name: Look.tr("Previous"); anchors.verticalCenter: parent.verticalCenter; onClicked: win.backend.step(-1) }
            Round { objectName: "playpause"; strong: true; symbol: win.backend.playing ? "⏸\uFE0E" : "▶\uFE0E"; name: win.backend.playing ? Look.tr("Pause") : Look.tr("Play"); onClicked: win.backend.toggle() }
            Round { symbol: "⏭\uFE0E"; name: Look.tr("Next"); anchors.verticalCenter: parent.verticalCenter; onClicked: win.backend.step(1) }
        }
        Row {
            anchors { right: parent.right; rightMargin: 24; verticalCenter: art.verticalCenter } spacing: 12
            Txt { anchors.verticalCenter: parent.verticalCenter; text: win.now ? win.clock(win.backend.position) + " / " + win.clock(win.backend.length) : ""; color: Look.dim; font.pixelSize: 13 }
            Slider {
                id: volume
                width: 100; anchors.verticalCenter: parent.verticalCenter; from: 0; to: 1; value: win.backend.volume; onMoved: win.backend.volume = value
                Accessible.name: Look.tr("Volume")
                background: Rectangle { y: volume.height / 2 - 2; width: volume.width; height: 4; radius: 2; color: Look.track; Rectangle { width: volume.visualPosition * parent.width; height: 4; radius: 2; color: Look.text } }
                handle: Rectangle { x: volume.visualPosition * (volume.width - 12); y: volume.height / 2 - 6; width: 12; height: 12; radius: 6; color: Look.text }
            }
        }
    }
}
