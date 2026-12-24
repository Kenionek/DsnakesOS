import QtQuick
import QtQuick.Controls.Basic

ApplicationWindow {
    id: win
    required property var backend
    property bool copied: false
    width: 600; height: 680; minimumWidth: 480; minimumHeight: 560
    visible: true
    title: Look.tr("Report a problem")
    color: Look.window
    Shortcut { sequence: "Esc"; onActivated: win.close() }
    Column {
        anchors { fill: parent; margins: 24 }
        spacing: 14
        Txt { text: Look.tr("Report a problem"); font { pixelSize: 24; weight: Font.DemiBold } }
        Txt { width: parent.width; wrapMode: Text.WordWrap; color: Look.dim; text: Look.tr("Tell us what went wrong. Copy everything, open the feedback page and paste it there. It goes straight to the DSnakes team. Nothing is sent by itself.") }
        Rectangle {
            width: parent.width; height: 150; radius: 16; color: Look.card; border { width: story.activeFocus ? 2 : 0; color: Look.accent }
            Flickable {
                anchors { fill: parent; margins: 16 } clip: true; contentHeight: story.height; boundsBehavior: Flickable.StopAtBounds
                TextEdit { id: story; objectName: "story"; width: parent.width; focus: true; wrapMode: TextEdit.Wrap; textFormat: TextEdit.PlainText; color: Look.text; font.pixelSize: 15; selectByMouse: true; onTextChanged: win.copied = false
                    Txt { visible: story.text === ""; text: Look.tr("What did you do, and what happened?"); color: Look.dim } }
            }
        }
        Txt { text: Look.tr("This goes with it"); font.weight: Font.DemiBold }
        Rectangle {
            width: parent.width; height: parent.height - 420; radius: 16; color: Look.card
            Flickable {
                anchors { fill: parent; margins: 16 } clip: true; contentHeight: facts.height; boundsBehavior: Flickable.StopAtBounds
                Txt { id: facts; width: parent.width; wrapMode: Text.Wrap; lineHeight: 1.3; font.pixelSize: 13; text: win.backend.facts }
            }
        }
        Txt { width: parent.width; wrapMode: Text.WordWrap; color: Look.dim; font.pixelSize: 13; text: Look.tr("Your name, this PC's name and network addresses are left out.") }
        Row {
            spacing: 10
            Choice { objectName: "copy"; strong: true; text: win.copied ? Look.tr("Copied") : Look.tr("Copy everything"); onClicked: { win.backend.copy(story.text); win.copied = true } }
            Choice { text: Look.tr("Open the feedback page"); onClicked: win.backend.social() }
        }
    }
}
