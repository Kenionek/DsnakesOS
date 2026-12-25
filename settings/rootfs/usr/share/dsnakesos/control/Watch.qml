import QtQuick
import QtQuick.Controls.Basic

// Videos, shorts and tutorials from DSnakes Social, and who is live
ApplicationWindow {
    id: win
    required property var backend
    property string page: "videos"
    property string topic: ""
    property var playing: null
    property bool full: false
    readonly property bool wide: page !== "shorts"
    function clock(s) { s = Math.max(0, Math.floor(s)); const h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60; return (h ? h + ":" + String(m).padStart(2, "0") : m) + ":" + String(s % 60).padStart(2, "0") }
    function go(id) { stop(); find.text = ""; topic = ""; page = id; backend.open(id, "", "") }
    function stop() { playing = null; full = false }
    function start(item) {
        if (page === "live") return backend.site("live", item.token)
        if (page === "tutorials") { reader.contentY = 0; return backend.read(item.token) }
        playing = item; backend.watched(item.token)
    }
    function next(by) { const all = backend.items, n = all.findIndex(i => i.token === playing.token) + by; if (n >= 0 && n < all.length) start(all[n]) }
    width: 1060; height: 760; minimumWidth: 700; minimumHeight: 520
    visible: true
    visibility: full ? Window.FullScreen : Window.AutomaticVisibility
    title: playing ? playing.title + " · DSnakes Watch" : "DSnakes Watch"
    color: Look.window
    Component.onCompleted: backend.open(page, "", "")
    Shortcut { sequence: "Esc"; onActivated: win.full ? win.full = false : win.playing ? win.stop() : win.backend.reading ? win.backend.back() : win.close() }
    Shortcut { sequences: ["F", "F11"]; enabled: win.playing !== null; onActivated: win.full = !win.full }
    Shortcut { sequence: "Space"; enabled: win.playing !== null; onActivated: player.item.toggle() }
    Shortcut { sequence: "Left"; enabled: win.playing !== null; onActivated: player.item.jump(-10) }
    Shortcut { sequence: "Right"; enabled: win.playing !== null; onActivated: player.item.jump(10) }

    Item {
        id: top
        x: 26; y: 20; width: parent.width - 52; height: 40
        visible: !win.playing && !win.backend.reading
        Row { spacing: 8
            Repeater {
                model: [["videos", Look.tr("Videos")], ["shorts", Look.tr("Shorts")], ["tutorials", Look.tr("Tutorials")], ["live", Look.tr("Live now")]]
                delegate: Choice { required property var modelData; objectName: "page-" + modelData[0]; text: modelData[1]; strong: win.page === modelData[0]; onClicked: win.go(modelData[0]) }
            }
        }
        Rectangle {
            visible: win.page === "tutorials"
            anchors.right: parent.right; width: Math.min(300, parent.width - 480); height: 40; radius: 20; color: Look.card; border { width: find.activeFocus ? 2 : 0; color: Look.accent }
            TextInput { id: find; objectName: "find"; anchors { fill: parent; leftMargin: 18; rightMargin: 18 } verticalAlignment: Text.AlignVCenter; clip: true; color: Look.text; font.pixelSize: 15
                onTextEdited: wait.restart()
                Txt { visible: !find.text; anchors.verticalCenter: parent.verticalCenter; color: Look.dim; text: Look.tr("What do you want to learn?") } }
            Timer { id: wait; interval: 450; onTriggered: { win.topic = ""; win.backend.open("tutorials", "", find.text) } }
        }
    }
    ListView {
        id: subjects
        visible: top.visible && win.page === "tutorials" && count > 0
        anchors { left: top.left; right: top.right; top: top.bottom; topMargin: 14 }
        height: visible ? 34 : 0; orientation: ListView.Horizontal; spacing: 8; clip: true
        model: win.page === "tutorials" ? [{slug: "", name: Look.tr("All")}, ...win.backend.topics] : []
        delegate: Choice { required property var modelData; height: 34; text: modelData.name; chosen: win.topic === modelData.slug && !find.text; onClicked: { find.text = ""; win.topic = modelData.slug; win.backend.open("tutorials", modelData.slug, "") } }
    }
    GridView {
        id: grid
        readonly property int across: Math.max(2, Math.round(width / (win.wide ? 320 : 200)))
        visible: top.visible
        anchors { left: parent.left; right: parent.right; top: subjects.bottom; bottom: parent.bottom; leftMargin: 20; rightMargin: 14; topMargin: 14 }
        cellWidth: Math.floor((width - 12) / across); cellHeight: (cellWidth - 14) * (win.wide ? 9 / 16 : 16 / 10) + 84
        clip: true; boundsBehavior: Flickable.StopAtBounds
        model: win.backend.items
        onAtYEndChanged: if (atYEnd && count > 0) win.backend.more()
        ScrollBar.vertical: ScrollBar { }
        delegate: Item {
            id: cell
            required property var modelData
            objectName: "card"
            width: grid.cellWidth; height: grid.cellHeight
            activeFocusOnTab: true
            Accessible.name: modelData.title; Accessible.role: Accessible.Button
            Keys.onReturnPressed: win.start(modelData)
            Rectangle { anchors { fill: parent; margins: 2 } radius: 18; color: area.containsMouse ? Look.card : "transparent"; border { width: cell.activeFocus ? 2 : 0; color: Look.accent } }
            Rectangle {
                id: cover
                x: 7; y: 7; width: parent.width - 14; height: parent.height - 84; radius: 12; clip: true
                gradient: Gradient { GradientStop { position: 0; color: "#1d6b43" } GradientStop { position: 1; color: "#0c2a1b" } }
                Image { anchors.centerIn: parent; width: 56; height: 56; mipmap: true; opacity: 0.85; source: win.page === "live" ? "image://icon/dsnakes-live" : "image://icon/dsnakes-watch"; sourceSize: Qt.size(112, 112) }
                Image { anchors.fill: parent; source: cell.modelData.picture; asynchronous: true; fillMode: Image.PreserveAspectCrop; sourceSize.width: 640 }
                Rectangle { visible: corner.text !== ""; anchors { right: parent.right; bottom: parent.bottom; margins: 8 } width: corner.implicitWidth + 14; height: 22; radius: 7; color: win.page === "live" ? "#d92d3a" : "#c0000000"
                    Txt { id: corner; anchors.centerIn: parent; color: "white"; font.pixelSize: 12
                        text: win.page === "live" ? Look.tr("LIVE") : win.page === "tutorials" ? Look.tr(cell.modelData.minutes + " min") : cell.modelData.seconds ? win.clock(cell.modelData.seconds) : "" } }
            }
            Column {
                anchors { left: cover.left; right: cover.right; top: cover.bottom; margins: 6; topMargin: 8 }
                Txt { width: parent.width; elide: Text.ElideRight; wrapMode: Text.WordWrap; maximumLineCount: 2; font.weight: Font.Medium; text: cell.modelData.title || cell.modelData.name }
                Txt { width: parent.width; elide: Text.ElideRight; color: Look.dim; font.pixelSize: 13; text: cell.modelData.name }
            }
            MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: win.start(cell.modelData) }
        }
    }
    Column {
        anchors.centerIn: parent; width: Math.min(parent.width - 80, 460); spacing: 14
        visible: !win.playing && !win.backend.reading && win.backend.items.length === 0
        Txt { objectName: "empty"; width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; color: Look.dim
            text: win.backend.busy ? Look.tr("Loading…") : win.backend.problem ? Look.tr(win.backend.problem) : win.page === "live" ? Look.tr("Nobody is live right now.") : Look.tr("Nothing found.") }
        Choice { anchors.horizontalCenter: parent.horizontalCenter; visible: win.backend.problem !== "" && !win.backend.busy; text: Look.tr("Open in browser"); onClicked: win.backend.site(win.page, "") }
    }

    // --- reading a tutorial
    Item {
        anchors.fill: parent; visible: !!win.backend.reading
        Row { id: bar; x: 26; y: 20; spacing: 10
            Choice { objectName: "back"; text: "‹  " + Look.tr("Back"); onClicked: win.backend.back() }
            Choice { text: Look.tr("Open in browser"); onClicked: win.backend.site("tutorials", win.backend.reading.token) } }
        Flickable {
            id: reader
            anchors { left: parent.left; right: parent.right; top: bar.bottom; bottom: parent.bottom; topMargin: 16 }
            contentHeight: story.height + 60; clip: true; boundsBehavior: Flickable.StopAtBounds
            ScrollBar.vertical: ScrollBar { }
            Column {
                id: story
                width: Math.min(reader.width - 80, 720); anchors.horizontalCenter: parent.horizontalCenter; spacing: 14
                Txt { width: parent.width; wrapMode: Text.WordWrap; font { pixelSize: 28; weight: Font.DemiBold } text: win.backend.reading ? win.backend.reading.title : "" }
                Txt { color: Look.dim; text: win.backend.reading ? win.backend.reading.name + " · " + Look.tr(win.backend.reading.minutes + " min") : "" }
                TextEdit { objectName: "story"; width: parent.width; readOnly: true; selectByMouse: true; wrapMode: TextEdit.Wrap; textFormat: TextEdit.RichText; color: Look.text; selectionColor: Look.accent; font.pixelSize: 16
                    text: win.backend.reading ? "<style>a { color: " + Look.good + " }</style>" + win.backend.reading.body : ""
                    onLinkActivated: link => win.backend.link(link)
                    HoverHandler { cursorShape: parent.hoveredLink ? Qt.PointingHandCursor : Qt.IBeamCursor } }
            }
        }
    }

    // --- playing a video; its parts are only loaded when you watch one
    Loader {
        id: player
        anchors.fill: parent; active: win.playing !== null
        source: active ? "Player.qml" : ""
        onLoaded: item.win = win
    }
}
