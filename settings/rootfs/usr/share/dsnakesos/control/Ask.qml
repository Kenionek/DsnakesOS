import QtQuick
import QtQuick.Controls.Basic

// A question, or a message when there is nothing to do after it
Popup {
    id: ask
    property string head
    property string body
    property var yes: null
    function show(title, text, then) { head = title; body = text; yes = then; open() }
    anchors.centerIn: parent; width: 460; padding: 26; modal: true; focus: true
    background: Rectangle { radius: 22; color: Look.popup; border { color: Look.hover; width: 1 } }
    Overlay.modal: Rectangle { color: "#99000000" }
    contentItem: Column {
        spacing: 14
        Txt { width: parent.width; wrapMode: Text.WordWrap; text: ask.head; font { pixelSize: 19; weight: Font.DemiBold } }
        Txt { width: parent.width; wrapMode: Text.WordWrap; text: ask.body; color: Look.dim }
        Row {
            anchors.right: parent.right; spacing: 10
            Choice { visible: ask.yes !== null; text: Look.tr("Cancel"); onClicked: ask.close() }
            Choice { strong: true; text: ask.yes ? Look.tr("Continue") : "OK"; onClicked: { var go = ask.yes; ask.close(); if (go) go() } }
        }
    }
}
