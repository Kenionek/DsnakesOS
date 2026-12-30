import QtQuick
import QtQuick.Controls.Basic

ApplicationWindow {
    id: win
    required property var backend
    property string page: "internet"
    readonly property var rows: backend.rows[page] || []
    readonly property int bad: rows.filter(r => r.good === false).length
    readonly property var asks: ({ internet: "No internet?", sound: "No sound?", bluetooth: "Bluetooth doesn't work?", printer: "The printer doesn't print?", desktop: "The taskbar or desktop is messy?" })
    width: 860; height: 600; minimumWidth: 720; minimumHeight: 460
    visible: true
    title: Look.tr("DSnakes Fix")
    color: Look.window
    Component.onCompleted: backend.look(page)
    Shortcut { sequence: "Esc"; onActivated: win.close() }
    Connections { target: win.backend; function onMessage(text) { ask.show(Look.tr("DSnakes Fix"), Look.tr(text), null) } }
    Rectangle { width: 262; height: parent.height; color: Look.side }
    Txt { x: 24; y: 24; text: Look.tr("What's wrong?"); font { pixelSize: 19; weight: Font.DemiBold } }
    Side {
        x: 12; y: 70; width: 238; height: parent.height - 140
        enabled: win.backend.busy === ""
        chosen: win.page
        model: [{ id: "internet", title: "Internet", icon: "network-connect" }, { id: "sound", title: "Sound", icon: "preferences-desktop-sound" }, { id: "bluetooth", title: "Bluetooth", icon: "preferences-system-bluetooth" }, { id: "printer", title: "Printer", icon: "preferences-devices-printer" }, { id: "desktop", title: "Taskbar and desktop", icon: "video-display" }]
        onPicked: id => { win.page = id; win.backend.look(id) }
    }
    Choice { objectName: "guide"; anchors { left: parent.left; bottom: parent.bottom; margins: 20 } text: Look.tr("More help"); onClicked: win.backend.guide() }
    Item {
        anchors { fill: parent; leftMargin: 288; topMargin: 24; rightMargin: 24; bottomMargin: 20 }
        Txt { id: head; width: parent.width; wrapMode: Text.WordWrap; text: Look.tr(win.asks[win.page]); font { pixelSize: 22; weight: Font.DemiBold } }
        Txt {
            id: said
            objectName: "said"
            anchors { top: head.bottom; topMargin: 6 } width: parent.width; wrapMode: Text.WordWrap; color: Look.dim
            text: win.backend.busy === "look" ? Look.tr("Looking…") : win.backend.busy ? Look.tr("Working on it…") : win.bad ? Look.tr("Found it. Nothing changes until you press a button.") : win.page === "desktop" ? Look.tr("Choose what fits. Your files and programs stay as they are.") : Look.tr("This looks fine.")
        }
        ListView {
            objectName: "rows"
            anchors { fill: parent; topMargin: head.height + said.height + 26; bottomMargin: 54 }
            clip: true; spacing: 8; boundsBehavior: Flickable.StopAtBounds
            opacity: win.backend.busy ? 0.55 : 1
            ScrollBar.vertical: ScrollBar { }
            model: win.rows
            delegate: Rectangle {
                id: line
                required property var modelData
                width: ListView.view.width; height: Math.max(66, texts.height + 26); radius: 16; color: modelData.good === false ? "#26ef8a3d" : Look.card
                Sym { x: 20; anchors.verticalCenter: parent.verticalCenter; size: 24; name: line.modelData.good === true ? "check" : line.modelData.good === false ? "warning" : "info"; ink: line.modelData.good === true ? Look.good : line.modelData.good === false ? "#ef8a3d" : Look.dim }
                Column {
                    id: texts
                    anchors { left: parent.left; leftMargin: 62; right: go.visible ? go.left : parent.right; rightMargin: 16; verticalCenter: parent.verticalCenter }
                    spacing: 3
                    Txt { width: parent.width; wrapMode: Text.WordWrap; text: Look.tr(line.modelData.title); font.weight: Font.DemiBold }
                    Txt { width: parent.width; wrapMode: Text.WordWrap; color: Look.dim; font.pixelSize: 14; text: (Look.tr(line.modelData.text) + " " + line.modelData.name).trim() }
                }
                Choice {
                    id: go
                    objectName: "fix-" + line.modelData.fix
                    visible: line.modelData.fix !== ""; enabled: win.backend.busy === ""
                    anchors { right: parent.right; rightMargin: 16; verticalCenter: parent.verticalCenter }
                    strong: line.modelData.good === false; text: Look.tr(line.modelData.button)
                    onClicked: win.backend.fix(win.page, line.modelData.fix)
                }
            }
        }
        Choice { objectName: "again"; anchors { right: parent.right; bottom: parent.bottom } text: Look.tr("Look again"); enabled: win.backend.busy === ""; onClicked: win.backend.look(win.page) }
    }
    Ask { id: ask; objectName: "ask" }
}
