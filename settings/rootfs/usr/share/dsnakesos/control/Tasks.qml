import QtQuick
import QtQuick.Controls.Basic

ApplicationWindow {
    id: win
    required property var backend
    property string page: "apps"
    property string sort: "memory"
    property bool everything: false
    property string chosen
    readonly property var picked: backend.groups.find(g => g.key === chosen) || null
    readonly property var now: backend.now
    readonly property var rows: {
        const find = search.text.trim().toLowerCase()
        const list = backend.groups.filter(g => (everything || g.app) && (!find || g.name.toLowerCase().includes(find)))
        return list.sort((a, b) => sort === "name" ? a.name.localeCompare(b.name) : (b[sort] - a[sort]) || a.name.localeCompare(b.name))
    }
    function amount(n) { return n >= 1073741824 ? (n / 1073741824).toFixed(1) + " GB" : n >= 1048576 ? Math.round(n / 1048576) + " MB" : Math.round(n / 1024) + " kB" }
    function picture(icon) { return !icon ? "image://icon/application-x-executable" : icon[0] === "/" ? "file://" + icon : "image://icon/" + icon }
    function end() {
        const g = picked
        if (!g) return
        const go = () => backend.end(g.key, false)
        if (g.vital) ask.show(Look.tr("End a part of the desktop?"), Look.tr("Your desktop needs this. Without it, your apps may close and you may have to sign in again."), go)
        else ask.show(Look.tr("Close this app?") + "  " + g.name, Look.tr("Work you haven't saved may be lost."), go)
    }
    width: 860; height: 640; minimumWidth: 700; minimumHeight: 480
    visible: true
    title: Look.tr("Task Manager")
    color: Look.window
    onVisibilityChanged: visibility => backend.rest(visibility === Window.Minimized || visibility === Window.Hidden)
    onRowsChanged: { const y = list.contentY; list.model = rows; list.contentY = Math.max(0, Math.min(y, list.contentHeight - list.height)) }
    Shortcut { sequence: "Esc"; onActivated: search.text ? search.clear() : win.close() }
    Shortcut { sequence: "Ctrl+F"; onActivated: { win.page = "apps"; search.forceActiveFocus() } }
    Shortcut { sequence: "Delete"; enabled: win.page === "apps" && !search.activeFocus; onActivated: win.end() }
    Connections {
        target: win.backend
        function onStuck(key, name) { ask.show(Look.tr("This app doesn't answer") + "  " + name, Look.tr("Close it anyway? Work you haven't saved will be lost."), () => win.backend.end(key, true)) }
        function onMessage(text) { ask.show(Look.tr("Task Manager"), Look.tr(text), null) }
    }
    Rectangle { width: 210; height: parent.height; color: Look.side }
    Txt { x: 24; y: 24; text: Look.tr("Task Manager"); font { pixelSize: 19; weight: Font.DemiBold } }
    Side {
        x: 12; y: 70; width: 186; height: parent.height - 160
        chosen: win.page
        model: [{ id: "apps", title: "Apps", icon: "view-list-details" }, { id: "performance", title: "Performance", icon: "office-chart-line" }, { id: "startup", title: "Starts with the PC", icon: "system-run" }]
        onPicked: id => win.page = id
    }
    Column {
        anchors { left: parent.left; bottom: parent.bottom; margins: 24 }
        spacing: 3
        Txt { text: Look.tr("Processor") + "  " + Math.round(win.now.cpu || 0) + "%"; color: Look.dim; font.pixelSize: 13 }
        Txt { text: Look.tr("Memory") + "  " + Math.round(100 * (win.now.memory || 0) / Math.max(1, win.now.memoryTotal || 1)) + "%"; color: Look.dim; font.pixelSize: 13 }
    }
    Item {
        id: body
        anchors { fill: parent; leftMargin: 234; topMargin: 22; rightMargin: 24; bottomMargin: 20 }

        // --- Apps
        Item {
            anchors.fill: parent; visible: win.page === "apps"
            TextField {
                id: search
                objectName: "search"
                width: parent.width - more.width - 12; height: 40; leftPadding: 18; color: Look.text; font.pixelSize: 15
                placeholderText: Look.tr("Search"); placeholderTextColor: Look.dim
                background: Rectangle { radius: 20; color: Look.card; border { width: search.activeFocus ? 2 : 0; color: Look.accent } }
            }
            Choice { id: more; objectName: "everything"; anchors.right: parent.right; text: Look.tr("Show everything"); chosen: win.everything; onClicked: win.everything = !win.everything }
            Row {
                id: head
                y: 54; width: parent.width; height: 30
                Repeater {
                    model: [["name", "Name", head.width - 220], ["cpu", "Processor", 110], ["memory", "Memory", 110]]
                    Item {
                        id: column
                        required property var modelData
                        objectName: "sort-" + modelData[0]
                        width: modelData[2]; height: 30; activeFocusOnTab: true
                        signal clicked
                        onClicked: win.sort = modelData[0]
                        Accessible.role: Accessible.Button; Accessible.name: Look.tr(modelData[1])
                        Keys.onReturnPressed: clicked()
                        Txt { anchors { fill: parent; leftMargin: 16; rightMargin: 16 } horizontalAlignment: column.modelData[0] === "name" ? Text.AlignLeft : Text.AlignRight; font.pixelSize: 13
                            color: win.sort === column.modelData[0] ? Look.good : Look.dim; text: Look.tr(column.modelData[1]) + (win.sort === column.modelData[0] ? "  ▾" : "") }
                        MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: column.clicked() }
                    }
                }
            }
            ListView {
                id: list
                objectName: "list"
                anchors { fill: parent; topMargin: 86; bottomMargin: 54 }
                clip: true; spacing: 2; boundsBehavior: Flickable.StopAtBounds
                ScrollBar.vertical: ScrollBar { }
                delegate: Rectangle {
                    id: row
                    required property var modelData
                    objectName: "row-" + modelData.name
                    signal clicked
                    onClicked: { win.chosen = modelData.key; list.forceActiveFocus() }
                    width: list.width; height: 44; radius: 12
                    color: win.chosen === modelData.key ? Look.accentSoft : area.containsMouse ? Look.card : "transparent"
                    Accessible.role: Accessible.ListItem; Accessible.name: modelData.name
                    Image { x: 14; anchors.verticalCenter: parent.verticalCenter; sourceSize: Qt.size(24, 24); source: win.picture(row.modelData.icon) }
                    Txt { x: 50; anchors.verticalCenter: parent.verticalCenter; width: parent.width - 280; elide: Text.ElideRight; text: row.modelData.name + (row.modelData.count > 1 ? "  (" + row.modelData.count + ")" : "") }
                    Rectangle { anchors { right: parent.right; rightMargin: 116; verticalCenter: parent.verticalCenter } width: 92; height: 30; radius: 9; color: Qt.alpha(Look.accent, Math.min(0.5, row.modelData.cpu / 60)) }
                    Txt { anchors { right: parent.right; rightMargin: 126; verticalCenter: parent.verticalCenter } text: row.modelData.cpu.toFixed(1) + "%" }
                    Txt { anchors { right: parent.right; rightMargin: 16; verticalCenter: parent.verticalCenter } text: win.amount(row.modelData.memory) }
                    MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; onClicked: row.clicked() }
                }
                Txt { anchors.centerIn: parent; visible: list.count === 0; color: Look.dim; text: search.text ? Look.tr("Nothing found") : Look.tr("No apps are open.") }
            }
            Txt { anchors { left: parent.left; bottom: parent.bottom; bottomMargin: 10 } color: Look.dim; font.pixelSize: 13; text: Look.tr((win.now.count || 0) + " programs are running") }
            Choice { objectName: "end"; anchors { right: parent.right; bottom: parent.bottom } strong: true; text: Look.tr("Close app"); enabled: !!win.picked && win.picked.mine; onClicked: win.end() }
        }

        // --- Performance
        Item {
            id: speed
            anchors.fill: parent; visible: win.page === "performance"
            readonly property real half: (width - 14) / 2
            readonly property real low: (height - tall - 28) / 2
            readonly property real tall: height * 0.38
            readonly property int hours: Math.floor((win.now.uptime || 0) / 3600)
            Graph {
                objectName: "graph-cpu"
                width: parent.width; height: speed.tall; large: true; most: 100; title: Look.tr("Processor"); points: win.backend.history.cpu
                value: Math.round(win.now.cpu || 0) + "%" + (win.now.heat ? "  ·  " + Math.round(win.now.heat) + " °C" : "")
                details: [win.backend.cpuName, Look.tr(win.backend.cores + " threads"), Look.tr("on for") + " " + (speed.hours >= 24 ? Look.tr(Math.floor(speed.hours / 24) + " days") : speed.hours + ":" + String(Math.floor((win.now.uptime || 0) % 3600 / 60)).padStart(2, "0"))].filter(t => t).join("  ·  ")
            }
            Flow {  // not a Grid: there the wide one pushes its neighbours away
                objectName: "graphs"
                y: speed.tall + 14; width: parent.width; spacing: 14
                Graph { width: speed.half; height: speed.low; most: 100; title: Look.tr("Memory"); points: win.backend.history.memory; value: win.amount(win.now.memory || 0) + " / " + win.amount(win.now.memoryTotal || 0); details: win.now.swap ? Look.tr("Moved to swap:") + " " + win.amount(win.now.swap) : "" }
                Graph { width: speed.half; height: speed.low; title: Look.tr("Disk"); points: win.backend.history.disk; value: win.amount((win.now.disk || [0, 0])[0] + (win.now.disk || [0, 0])[1]) + "/s"; details: Look.tr("Reading") + " " + win.amount((win.now.disk || [0])[0]) + "/s  ·  " + Look.tr("Writing") + " " + win.amount((win.now.disk || [0, 0])[1]) + "/s" }
                Graph { width: speed.gpu ? speed.half : speed.width; height: speed.low; title: Look.tr("Internet and network"); points: win.backend.history.net; value: win.amount((win.now.net || [0, 0])[0] + (win.now.net || [0, 0])[1]) + "/s"; details: "↓ " + win.amount((win.now.net || [0])[0]) + "/s  ·  ↑ " + win.amount((win.now.net || [0, 0])[1]) + "/s" }
                Graph { visible: speed.gpu; width: speed.half; height: speed.low; most: 100; title: Look.tr("Graphics card"); points: win.backend.history.gpu; value: win.now.gpu + "%" }
            }
            readonly property bool gpu: win.now.gpu !== undefined && win.now.gpu >= 0
        }

        // --- Starts with the PC
        Item {
            anchors.fill: parent; visible: win.page === "startup"
            Txt { id: about; width: parent.width; wrapMode: Text.WordWrap; color: Look.dim; text: Look.tr("These apps open when you sign in. Fewer apps here means a faster start.") }
            ListView {
                anchors { fill: parent; topMargin: about.height + 16 }
                clip: true; spacing: 8; boundsBehavior: Flickable.StopAtBounds
                ScrollBar.vertical: ScrollBar { }
                model: win.backend.startup
                delegate: Rectangle {
                    id: item
                    required property var modelData
                    width: ListView.view.width; height: 64; radius: 16; color: Look.card
                    Image { x: 18; anchors.verticalCenter: parent.verticalCenter; sourceSize: Qt.size(30, 30); source: win.picture(item.modelData.icon) }
                    Column {
                        anchors { left: parent.left; leftMargin: 66; right: parent.right; rightMargin: 84; verticalCenter: parent.verticalCenter }
                        Txt { width: parent.width; elide: Text.ElideRight; text: Look.tr(item.modelData.name) }
                        Txt { visible: text !== ""; width: parent.width; elide: Text.ElideRight; color: Look.dim; font.pixelSize: 13; text: Look.tr(item.modelData.text) }
                    }
                    Toggle { objectName: "startup-" + item.modelData.id; anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter } checked: item.modelData.on; Accessible.name: item.modelData.name; onToggled: win.backend.setStartup(item.modelData.id, checked) }
                }
                Txt { anchors.centerIn: parent; visible: win.backend.startup.length === 0; color: Look.dim; text: Look.tr("No apps start with the PC.") }
            }
        }
    }
    Ask { id: ask; objectName: "ask" }
}
