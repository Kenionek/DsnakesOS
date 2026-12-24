import QtQuick
import QtQuick.Controls.Basic

ApplicationWindow {
    id: win
    required property var backend
    readonly property var urls: win.backend.mine.map(m => m.url)
    width: 620; height: 700; minimumWidth: 520; minimumHeight: 480
    visible: true
    title: Look.tr("Websites as apps")
    color: Look.window
    Shortcut { sequence: "Esc"; onActivated: win.close() }

    component Field: Rectangle {
        property alias text: input.text
        property alias hint: tip.text
        property alias input: input
        height: 44; radius: 22; color: Look.card; border { width: input.activeFocus ? 2 : 0; color: Look.accent }
        TextInput { id: input; anchors { fill: parent; leftMargin: 18; rightMargin: 18 } verticalAlignment: Text.AlignVCenter; color: Look.text; font.pixelSize: 15; clip: true; activeFocusOnTab: true
            Txt { id: tip; visible: !input.text; anchors.verticalCenter: parent.verticalCenter; color: Look.dim } }
    }

    Flickable {
        anchors.fill: parent; contentHeight: all.height + 48; boundsBehavior: Flickable.StopAtBounds
        Column {
            id: all
            x: 24; y: 24; width: parent.width - 48; spacing: 14
            Txt { text: Look.tr("Websites as apps"); font { pixelSize: 24; weight: Font.DemiBold } }
            Txt { width: parent.width; wrapMode: Text.WordWrap; color: Look.dim; text: Look.tr("They get an icon in Start, and you can pin them to the taskbar.") }
            Rectangle {
                visible: !win.backend.ownWindow
                width: parent.width; height: hint.height + 28; radius: 16; color: Look.accentSoft
                Txt { id: hint; anchors { left: parent.left; leftMargin: 18; right: more.left; rightMargin: 12; verticalCenter: parent.verticalCenter } wrapMode: Text.WordWrap; font.pixelSize: 14; text: Look.tr("For a window of their own they need Chromium. Without it they open in your browser.") }
                Choice { id: more; anchors { right: parent.right; rightMargin: 14; verticalCenter: parent.verticalCenter } text: Look.tr("Install Chromium"); onClicked: win.backend.install(["Chromium"]) }
            }
            Flow {
                width: parent.width; spacing: 8
                Repeater {
                    model: win.backend.ready
                    Choice { required property var modelData; objectName: "ready"; readonly property bool there: win.urls.indexOf(modelData.url) >= 0; enabled: !there; text: (there ? "✓ " : "+ ") + modelData.name; onClicked: win.backend.add(modelData.name, modelData.url) }
                }
            }
            Txt { text: Look.tr("Another website"); font.weight: Font.DemiBold }
            Row {
                width: parent.width; spacing: 8
                Field { id: name; objectName: "name"; width: 150; hint: Look.tr("Name") }
                Field { id: url; objectName: "url"; width: parent.width - 158 - addIt.width - 8; hint: "www.example.com"; input.onAccepted: addIt.clicked() }
                Choice { id: addIt; objectName: "add"; height: 44; radius: 22; strong: true; text: Look.tr("Add"); onClicked: if (win.backend.add(name.text, url.text)) { name.text = ""; url.text = "" } }
            }
            Txt { visible: win.backend.mine.length > 0; text: Look.tr("Yours"); font.weight: Font.DemiBold }
            Repeater {
                model: win.backend.mine
                Rectangle {
                    id: site
                    required property var modelData
                    width: all.width; height: 60; radius: 16; color: Look.card
                    Column { anchors { left: parent.left; leftMargin: 18; right: act.left; rightMargin: 10; verticalCenter: parent.verticalCenter }
                        Txt { width: parent.width; elide: Text.ElideRight; text: site.modelData.name; font.weight: Font.DemiBold }
                        Txt { width: parent.width; elide: Text.ElideRight; text: site.modelData.url; color: Look.dim; font.pixelSize: 13 } }
                    Row { id: act; spacing: 8; anchors { right: parent.right; rightMargin: 12; verticalCenter: parent.verticalCenter }
                        Choice { objectName: "open"; text: Look.tr("Open"); onClicked: win.backend.openSite(site.modelData.url) }
                        Choice { objectName: "remove"; text: Look.tr("Remove"); onClicked: win.backend.remove(site.modelData.file) } }
                }
            }
        }
    }
    Ask { id: note }
    Connections { target: win.backend; function onMessage(text) { note.show(Look.tr("Websites as apps"), text, null) } }
}
