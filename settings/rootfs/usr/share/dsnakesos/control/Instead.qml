import QtQuick
import QtQuick.Controls.Basic

ApplicationWindow {
    id: win
    required property var backend
    readonly property var entry: win.backend.entry
    property string find: ""
    width: 620; height: entry ? 330 : 680; minimumWidth: 520; minimumHeight: 330
    visible: true
    title: Look.tr("Find my Windows app")
    color: Look.window
    Shortcut { sequence: "Esc"; onActivated: win.close() }
    Component.onCompleted: win.backend.findInstalled()

    component Answers: Flow {
        id: row
        property var of
        readonly property bool there: win.backend.installed.indexOf(of.get) >= 0
        spacing: 10
        Choice { objectName: "have"; visible: !!row.of.run; strong: true; text: Look.tr("Open"); onClicked: win.backend.have(row.of.windows) }
        Choice { objectName: "get"; visible: !!row.of.get; strong: !row.of.run; enabled: !row.there; text: row.there ? row.of.get + Look.tr(" is installed") : Look.tr("Install ") + row.of.get; onClicked: win.backend.install([row.of.get]) }
        Choice { objectName: "web"; visible: !!row.of.web; text: row.of.no ? Look.tr("Look up a game") : Look.tr("Use it on the web"); onClicked: win.backend.web(row.of.windows) }
    }

    Column { // one answer: a double-clicked installer or document
        visible: !!win.entry
        anchors { fill: parent; margins: 28 }
        spacing: 16
        Image { width: 56; height: 56; sourceSize: Qt.size(112, 112); source: "image://icon/dsnakes-windows" }
        Txt { width: parent.width; wrapMode: Text.WordWrap; text: win.entry ? win.entry.windows : ""; font { pixelSize: 22; weight: Font.DemiBold } }
        Txt { width: parent.width; wrapMode: Text.WordWrap; color: Look.dim; text: win.entry ? Look.tr(win.entry.text) : "" }
        Loader { width: parent.width; active: !!win.entry; sourceComponent: Answers { of: win.entry } }
        Choice { objectName: "anyway"; visible: win.backend.file !== ""; text: Look.tr("Try the Windows version anyway"); onClicked: { win.backend.anyway(); win.close() } }
    }

    Column { // the whole list
        visible: !win.entry
        anchors { fill: parent; margins: 24 }
        spacing: 14
        Txt { text: Look.tr("What did you use on Windows?"); font { pixelSize: 24; weight: Font.DemiBold } }
        Rectangle {
            width: parent.width; height: 46; radius: 23; color: Look.card; border { width: field.activeFocus ? 2 : 0; color: Look.accent }
            TextInput {
                id: field; objectName: "find"; focus: true
                anchors { fill: parent; leftMargin: 20; rightMargin: 20 }
                verticalAlignment: Text.AlignVCenter; color: Look.text; font.pixelSize: 15; clip: true
                onTextChanged: win.find = text.trim().toLowerCase()
                Txt { visible: !field.text; anchors.verticalCenter: parent.verticalCenter; text: Look.tr("Word, Photoshop, Steam…"); color: Look.dim }
            }
        }
        ListView {
            id: list
            width: parent.width; height: parent.height - y; clip: true; spacing: 8; boundsBehavior: Flickable.StopAtBounds
            model: win.backend.answers.filter(a => (a.windows + " " + (a.get || "")).toLowerCase().indexOf(win.find) >= 0)
            delegate: Rectangle {
                id: item
                required property var modelData
                objectName: "answer"
                width: list.width; height: inside.height + 32; radius: 16; color: Look.card
                Column {
                    id: inside
                    x: 18; y: 16; width: parent.width - 36; spacing: 8
                    Txt { width: parent.width; elide: Text.ElideRight; text: item.modelData.windows; font { pixelSize: 16; weight: Font.DemiBold } }
                    Txt { width: parent.width; wrapMode: Text.WordWrap; color: Look.dim; text: Look.tr(item.modelData.text); font.pixelSize: 14 }
                    Answers { width: parent.width; of: item.modelData }
                }
            }
            Column {
                visible: list.count === 0; width: parent.width; spacing: 12; y: 20
                Txt { width: parent.width; wrapMode: Text.WordWrap; color: Look.dim; text: Look.tr("Not in our list. Try the App store, or double-click its Windows installer: many programs simply work.") }
                Choice { text: Look.tr("Open the App store"); onClicked: win.backend.store() }
            }
        }
    }
    Ask { id: note }
    Connections { target: win.backend; function onMessage(text) { note.show(Look.tr("Find my Windows app"), text, null) } }
}
