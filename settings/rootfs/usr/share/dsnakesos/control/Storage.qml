import QtQuick
import QtQuick.Controls.Basic

ApplicationWindow {
    id: win
    required property var backend
    property string page: "disk"
    property var picked: []
    readonly property var paint: ["#4caf50", "#3d9be9", "#f2a03d", "#b06af0", "#ef5a6f", "#25b8a6", "#e8cf3f", "#e86fc0", "#8a97a5", "#6b7f73"]
    readonly property var files: page === "old" ? backend.old : backend.big
    readonly property real chosenSize: files.reduce((n, f) => n + (picked.includes(f.path) ? f.size : 0), 0)
    function amount(n) { return n >= 1e12 ? (n / 1e12).toFixed(1) + " TB" : n >= 1e10 ? Math.round(n / 1e9) + " GB" : n >= 1e9 ? (n / 1e9).toFixed(1) + " GB" : Math.round(n / 1e6) + " MB" }
    function age(days) { return days < 1 ? Look.tr("Today") : days < 60 ? Look.tr(days + " days old") : days < 730 ? Look.tr(Math.round(days / 30.4) + " months old") : Look.tr(Math.round(days / 365) + " years old") }
    function pick(path) { picked = picked.includes(path) ? picked.filter(p => p !== path) : picked.concat([path]) }
    width: 860; height: 640; minimumWidth: 700; minimumHeight: 480
    visible: true
    title: Look.tr("DSnakes Storage")
    color: Look.window
    onPageChanged: picked = []
    onClosing: backend.close()
    Shortcut { sequence: "Esc"; onActivated: win.close() }
    Connections { target: win.backend; function onMessage(text) { ask.show(Look.tr("DSnakes Storage"), Look.tr(text), null) } }
    Rectangle { width: 210; height: parent.height; color: Look.side }
    Txt { x: 24; y: 24; text: Look.tr("Storage"); font { pixelSize: 19; weight: Font.DemiBold } }
    Side {
        x: 12; y: 70; width: 186; height: parent.height - 170
        chosen: win.page
        model: [{ id: "disk", title: "What fills it", icon: "filelight" }, { id: "files", title: "Biggest files", icon: "text-x-generic" }, { id: "old", title: "Old downloads", icon: "download" }, { id: "clean", title: "Clean up", icon: "edit-clear" }]
        onPicked: id => win.page = id
    }
    Column {
        anchors { left: parent.left; bottom: parent.bottom; margins: 24 }
        spacing: 4
        Txt { text: win.amount(win.backend.free) + " " + Look.tr("free"); font.weight: Font.DemiBold; color: win.backend.free < win.backend.total * 0.1 ? "#ef8a3d" : Look.text }
        Txt { text: Look.tr("of") + " " + win.amount(win.backend.total); color: Look.dim; font.pixelSize: 13 }
    }
    Item {
        anchors { fill: parent; leftMargin: 234; topMargin: 22; rightMargin: 24; bottomMargin: 20 }

        // --- What fills it
        Item {
            anchors.fill: parent; visible: win.page === "disk"
            Rectangle {
                id: bar
                width: parent.width; height: 30; radius: 10; color: Look.card; clip: true
                Row {
                    Repeater {
                        model: win.backend.parts
                        Rectangle { required property var modelData; required property int index; width: bar.width * modelData.size / win.backend.total; height: bar.height; color: win.paint[index % win.paint.length] }
                    }
                }
            }
            Txt { id: said; y: 40; color: Look.dim; font.pixelSize: 13; text: win.backend.busy ? Look.tr("Looking…") + (win.backend.count ? "  " + Look.tr(win.backend.count + " files") : "") : Look.tr("Click a line to open that folder.") }
            Choice { objectName: "again"; anchors { right: parent.right; bottom: parent.bottom } text: Look.tr("Look again"); enabled: !win.backend.busy; onClicked: win.backend.look() }
            ListView {
                objectName: "parts"
                anchors { fill: parent; topMargin: 70; bottomMargin: 50 }
                clip: true; spacing: 6; boundsBehavior: Flickable.StopAtBounds
                ScrollBar.vertical: ScrollBar { }
                model: win.backend.parts
                delegate: Rectangle {
                    id: part
                    required property var modelData
                    required property int index
                    signal clicked
                    onClicked: if (modelData.opens) win.backend.open(modelData.name)
                    objectName: "part-" + modelData.name
                    width: ListView.view.width; height: 48; radius: 14; color: area.containsMouse && modelData.opens ? Look.hover : Look.card
                    activeFocusOnTab: modelData.opens
                    border { width: activeFocus ? 2 : 0; color: Look.accent }
                    Accessible.role: Accessible.Button; Accessible.name: Look.tr(modelData.name)
                    Keys.onReturnPressed: clicked()
                    Rectangle { x: 16; width: 12; height: 12; radius: 4; anchors.verticalCenter: parent.verticalCenter; color: win.paint[part.index % win.paint.length] }
                    Sym { x: 42; anchors.verticalCenter: parent.verticalCenter; name: part.modelData.icon }
                    Txt { x: 76; width: parent.width - 200; anchors.verticalCenter: parent.verticalCenter; elide: Text.ElideRight; text: Look.tr(part.modelData.name) }
                    Txt { anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter } text: win.amount(part.modelData.size) }
                    MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; cursorShape: part.modelData.opens ? Qt.PointingHandCursor : Qt.ArrowCursor; onClicked: part.clicked() }
                }
            }
        }

        // --- Biggest files, and old downloads
        Item {
            anchors.fill: parent; visible: win.page === "files" || win.page === "old"
            Txt { id: about; width: parent.width; wrapMode: Text.WordWrap; color: Look.dim; text: win.page === "old" ? Look.tr("Downloads you haven't used for three months. Tick what may go.") : Look.tr("Your files of 50 MB and more. Games are not here: remove those where you installed them.") }
            ListView {
                objectName: "files"
                anchors { fill: parent; topMargin: about.height + 14; bottomMargin: 54 }
                clip: true; spacing: 4; boundsBehavior: Flickable.StopAtBounds
                ScrollBar.vertical: ScrollBar { }
                model: win.files
                delegate: Rectangle {
                    id: file
                    required property var modelData
                    readonly property bool on: win.picked.includes(modelData.path)
                    signal clicked
                    onClicked: win.pick(modelData.path)
                    objectName: "file-" + modelData.name
                    width: ListView.view.width; height: 56; radius: 14; color: on ? Look.accentSoft : over.containsMouse ? Look.hover : Look.card
                    activeFocusOnTab: true
                    border { width: activeFocus ? 2 : 0; color: Look.accent }
                    Accessible.role: Accessible.CheckBox; Accessible.name: modelData.name; Accessible.checked: on
                    Keys.onSpacePressed: clicked()
                    MouseArea { id: over; anchors.fill: parent; hoverEnabled: true; onClicked: file.clicked() }
                    Rectangle {
                        x: 16; width: 22; height: 22; radius: 7; anchors.verticalCenter: parent.verticalCenter
                        color: file.on ? Look.accent : "transparent"; border { width: file.on ? 0 : 2; color: Look.dim }
                        Txt { anchors.centerIn: parent; visible: file.on; text: "✓"; color: Look.onAccent; font { pixelSize: 14; weight: Font.Bold } }
                    }
                    Column {
                        anchors { left: parent.left; leftMargin: 54; right: weight.left; rightMargin: 14; verticalCenter: parent.verticalCenter }
                        Txt { width: parent.width; elide: Text.ElideMiddle; text: file.modelData.name }
                        Txt { width: parent.width; elide: Text.ElideMiddle; color: Look.dim; font.pixelSize: 13; text: file.modelData.folder + "  ·  " + win.age(file.modelData.days) }
                    }
                    Txt { id: weight; anchors { right: show.left; rightMargin: 14; verticalCenter: parent.verticalCenter } text: win.amount(file.modelData.size) }
                    Choice { id: show; anchors { right: parent.right; rightMargin: 10; verticalCenter: parent.verticalCenter } text: Look.tr("Show"); onClicked: win.backend.show(file.modelData.path) }
                }
                Txt { anchors.centerIn: parent; visible: win.files.length === 0; color: Look.dim; text: win.backend.busy ? Look.tr("Looking…") : Look.tr("Nothing here. That's good!") }
            }
            Txt { anchors { left: parent.left; bottom: parent.bottom; bottomMargin: 10 } color: Look.dim; font.pixelSize: 13; text: win.picked.length ? Look.tr("Chosen:") + " " + win.amount(win.chosenSize) : "" }
            Choice {
                objectName: "trash"
                anchors { right: parent.right; bottom: parent.bottom }
                strong: true; text: Look.tr("Move to the trash"); enabled: win.picked.length > 0
                onClicked: { const go = win.picked; win.picked = []; win.backend.trash(go) }
            }
        }

        // --- Clean up
        Column {
            anchors { left: parent.left; right: parent.right } visible: win.page === "clean"; spacing: 10
            Txt { width: parent.width; wrapMode: Text.WordWrap; color: Look.dim; text: Look.tr("Safe to remove. Your own files stay, except what is in the trash.") }
            Repeater {
                model: [
                    { id: "empty", icon: "trash", title: "Trash", text: "Files you threw away. After this they are really gone.", size: win.backend.inTrash, button: "Empty trash" },
                    { id: "thumbs", icon: "wallpaper", title: "Small previews of pictures", text: "Files makes them again when you need them.", size: win.backend.thumbs, button: "Clean" },
                    { id: "packages", icon: "box", title: "Old installation files", text: "Old downloads of the system, and parts that nothing uses any more. Asks for your password.", size: -1, button: "Open" }]
                Rectangle {
                    id: job
                    required property var modelData
                    width: parent.width; height: 84; radius: 16; color: Look.card
                    Sym { x: 20; anchors.verticalCenter: parent.verticalCenter; size: 26; name: job.modelData.icon }
                    Column {
                        anchors { left: parent.left; leftMargin: 66; right: go.left; rightMargin: 16; verticalCenter: parent.verticalCenter }
                        spacing: 2
                        Txt { width: parent.width; elide: Text.ElideRight; text: Look.tr(job.modelData.title) + (job.modelData.size >= 0 ? "  ·  " + win.amount(job.modelData.size) : "") }
                        Txt { width: parent.width; wrapMode: Text.WordWrap; color: Look.dim; font.pixelSize: 13; text: Look.tr(job.modelData.text) }
                    }
                    Choice {
                        id: go
                        objectName: "clean-" + job.modelData.id
                        anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter }
                        text: Look.tr(job.modelData.button); enabled: !win.backend.busy && job.modelData.size !== 0
                        onClicked: {
                            if (job.modelData.id === "empty") ask.show(Look.tr("Empty the trash?"), Look.tr("These files are really gone after this. You can't get them back."), () => win.backend.emptyTrash())
                            else if (job.modelData.id === "thumbs") win.backend.clearThumbs()
                            else win.backend.packages()
                        }
                    }
                }
            }
        }
    }
    Ask { id: ask; objectName: "ask" }
}
