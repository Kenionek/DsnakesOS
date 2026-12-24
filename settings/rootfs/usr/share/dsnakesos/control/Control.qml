import QtQuick
import QtQuick.Controls.Basic

ApplicationWindow {
    id: win
    required property var backend
    property string page: "home"
    property string find: ""
    readonly property var current: backend.pages.find(p => p.id === page) || backend.pages[0]
    readonly property string words: search.text.trim().toLowerCase()
    readonly property var items: {
        if (words === "") return current.items
        var out = [], seen = {}
        backend.pages.filter(p => !p.hidden).forEach(p => p.items.forEach(i => {
            if (!i.title || seen[i.title]) return
            var hay = (i.title + " " + i.text + " " + i.words + " " + Look.tr(i.title) + " " + Look.tr(i.text || "")).toLowerCase()
            if (words.split(/\s+/).every(w => hay.includes(w))) { seen[i.title] = true; out.push(i) }
        }))
        return out
    }

    width: 1040; height: 740; minimumWidth: 760; minimumHeight: 520
    visible: true
    title: Look.tr("Settings")
    color: Look.window
    Component.onCompleted: search.text = find
    onPageChanged: Qt.callLater(list.positionViewAtBeginning)

    Rectangle {
        id: side
        width: 250; height: parent.height; color: Look.side
        TextField {
            id: search
            objectName: "search"
            anchors { left: parent.left; right: parent.right; top: parent.top; margins: 16 }
            height: 42; leftPadding: 16; focus: true
            placeholderText: Look.tr("Find a setting"); placeholderTextColor: Look.dim; color: Look.text; font.pixelSize: 14
            background: Rectangle { radius: 21; color: Look.card; border { width: search.activeFocus ? 2 : 1; color: search.activeFocus ? Look.accent : Look.hover } }
            Keys.onEscapePressed: text = ""
        }
        Side {
            anchors { top: search.bottom; bottom: parent.bottom; left: parent.left; right: parent.right; margins: 12; topMargin: 14 }
            model: win.backend.pages.filter(p => !p.hidden)
            chosen: win.words === "" ? win.current.id : ""
            onPicked: id => { search.text = ""; win.page = id; list.positionViewAtBeginning() }
        }
    }

    Column {
        id: head
        anchors { left: side.right; right: parent.right; top: parent.top; leftMargin: 32; rightMargin: 32; topMargin: 24 }
        spacing: 6
        Txt { width: parent.width; elide: Text.ElideRight; text: win.words === "" ? Look.tr(win.current.title) : Look.tr("Results for “") + search.text.trim() + "”"; font { pixelSize: 26; weight: Font.DemiBold } }
        Txt { width: parent.width; wrapMode: Text.WordWrap; color: Look.dim; text: win.words === "" ? Look.tr(win.current.text || "") : win.items.length ? "" : Look.tr("Nothing found. Try another word, or look in Advanced > All KDE settings."); visible: text !== "" }
    }
    ListView {
        id: list
        objectName: "settings"
        anchors { left: side.right; right: parent.right; top: head.bottom; bottom: parent.bottom; leftMargin: 24; rightMargin: 12; topMargin: 18 }
        model: win.items; spacing: 6; clip: true; bottomMargin: 24
        ScrollBar.vertical: ScrollBar { }
        header: Loader {
            width: list.width - 20
            active: win.words === "" && win.page === "system"
            sourceComponent: Item { height: pc.height + 12; AboutPc { id: pc; width: parent.width; about: win.backend.about; onSecret: win.backend.secret() } }
        }
        delegate: Loader {
            id: slot
            required property var modelData
            width: list.width - 20
            sourceComponent: modelData.head ? heading : card
            Component { id: heading; Txt { text: Look.tr(slot.modelData.head); topPadding: 18; bottomPadding: 6; leftPadding: 8; font.weight: Font.DemiBold } }
            Component { id: card; Card { width: slot.width; backend: win.backend; ask: confirm; item: slot.modelData } }
        }
    }

    Ask { id: confirm; objectName: "confirm" }
    Connections { target: win.backend; function onMessage(text) { confirm.show(Look.tr("Settings"), text, null) } }
}
