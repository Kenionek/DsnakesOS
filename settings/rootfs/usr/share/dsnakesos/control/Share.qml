import QtQuick
import QtQuick.Controls.Basic

ApplicationWindow {
    id: win
    required property var backend
    property bool everyone: false
    width: 560; height: 640; minimumWidth: 440; minimumHeight: 480
    visible: true
    title: Look.tr("Share on DSnakes Social")
    color: Look.window
    Shortcut { sequence: "Esc"; onActivated: win.close() }
    Shortcut { sequence: "Ctrl+Return"; onActivated: if (send.enabled) send.clicked() }
    Column {
        anchors { fill: parent; margins: 24 }
        spacing: 14
        Row { spacing: 12
            Image { width: 38; height: 38; mipmap: true; sourceSize: Qt.size(76, 76); source: "image://icon/dsnakes-social" }
            Txt { anchors.verticalCenter: parent.verticalCenter; text: Look.tr("Share on DSnakes Social"); font { pixelSize: 20; weight: Font.DemiBold } } }
        Rectangle {
            width: parent.width; height: parent.height - 320; radius: 18; color: Look.card
            Grid {
                id: grid
                readonly property int many: win.backend.pictures.length
                anchors { fill: parent; margins: 10 }
                columns: many < 2 ? 1 : many < 5 ? 2 : 3; spacing: 8
                Repeater {
                    model: win.backend.pictures
                    Item {
                        id: photo
                        required property var modelData
                        required property int index
                        readonly property int rows: Math.ceil(grid.many / grid.columns)
                        width: (grid.width - 8 * (grid.columns - 1)) / grid.columns; height: (grid.height - 8 * (rows - 1)) / rows
                        Image { objectName: "picture"; anchors.fill: parent; source: photo.modelData; fillMode: Image.PreserveAspectFit; asynchronous: true; autoTransform: true; sourceSize: Qt.size(1200, 1200) }
                        Choice { objectName: "drop"; anchors { right: parent.right; top: parent.top } visible: grid.many > 1 && !win.backend.busy && !win.backend.done; width: 30; height: 30; text: "×"; Accessible.name: Look.tr("Leave this one out"); onClicked: win.backend.drop(photo.index) }
                    }
                }
            }
        }
        Rectangle {
            width: parent.width; height: 104; radius: 16; color: Look.card; border { width: words.activeFocus ? 2 : 0; color: Look.accent }
            Flickable {
                anchors { fill: parent; margins: 14 } clip: true; contentHeight: words.height; boundsBehavior: Flickable.StopAtBounds
                TextEdit { id: words; objectName: "words"; width: parent.width; focus: true; wrapMode: TextEdit.Wrap; textFormat: TextEdit.PlainText; color: Look.text; font.pixelSize: 15; selectByMouse: true
                    Txt { visible: words.text === ""; text: Look.tr("Say something about it"); color: Look.dim } }
            }
        }
        Row { spacing: 10
            Txt { anchors.verticalCenter: parent.verticalCenter; text: Look.tr("Who can see it?"); color: Look.dim }
            Choice { text: Look.tr("Friends"); chosen: !win.everyone; onClicked: win.everyone = false }
            Choice { objectName: "everyone"; text: Look.tr("Everyone"); chosen: win.everyone; onClicked: win.everyone = true } }
        Txt { width: parent.width; wrapMode: Text.WordWrap; font.pixelSize: 13; color: Look.dim; text: Look.tr(win.backend.state) || Look.tr("Hidden details, such as where a photo was taken, are left out.") }
        Row { anchors.right: parent.right; spacing: 10
            Choice { text: win.backend.done ? Look.tr("Close") : Look.tr("Cancel"); onClicked: win.close() }
            Choice { visible: win.backend.done; strong: true; text: Look.tr("See it on Social"); onClicked: { win.backend.site(); win.close() } }
            Choice { id: send; objectName: "send"; visible: !win.backend.done; strong: true; enabled: !win.backend.busy; text: win.backend.busy ? Look.tr("Sharing…") : Look.tr("Share"); onClicked: win.backend.share(words.text.trim(), win.everyone ? "public" : "friends") } }
    }
}
