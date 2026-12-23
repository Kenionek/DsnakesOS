import QtQuick

// A rounded button
Rectangle {
    id: choice
    property alias text: label.text
    property bool strong: false
    property bool chosen: false
    signal clicked
    width: label.implicitWidth + 36; height: 38; radius: 19
    activeFocusOnTab: true
    opacity: enabled ? 1 : 0.45
    color: strong ? (area.containsMouse ? Look.accentHover : Look.accent) : area.containsMouse ? Look.press : Look.hover
    border { width: chosen || activeFocus ? 2 : 0; color: strong ? "white" : Look.accent }
    Accessible.name: text; Accessible.role: Accessible.Button
    Keys.onReturnPressed: clicked()
    Keys.onSpacePressed: clicked()
    Txt { id: label; anchors.centerIn: parent; color: choice.strong ? Look.onAccent : Look.text; font.weight: Font.Medium }
    MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: choice.clicked() }
}
