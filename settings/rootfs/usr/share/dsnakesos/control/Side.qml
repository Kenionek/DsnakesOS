import QtQuick

// The list of pages on the left
ListView {
    id: side
    property string chosen
    signal picked(string id)
    spacing: 2; clip: true; boundsBehavior: Flickable.StopAtBounds
    delegate: Rectangle {
        id: tab
        required property var modelData
        readonly property bool on: side.chosen === modelData.id
        objectName: "tab-" + modelData.id
        width: side.width; height: 42; radius: 12
        activeFocusOnTab: true
        border { width: activeFocus ? 2 : 0; color: Look.accent }
        color: on ? Look.hover : area.containsMouse ? Look.card : "transparent"
        Accessible.name: modelData.title; Accessible.role: Accessible.PageTab
        Keys.onReturnPressed: side.picked(modelData.id)
        Rectangle { visible: tab.on; width: 4; height: 18; radius: 2; color: Look.accent; anchors.verticalCenter: parent.verticalCenter }
        Image { x: 16; anchors.verticalCenter: parent.verticalCenter; sourceSize: Qt.size(22, 22); source: "image://icon/" + tab.modelData.icon }
        Txt { x: 50; anchors.verticalCenter: parent.verticalCenter; text: Look.tr(tab.modelData.title) }
        MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; onClicked: side.picked(tab.modelData.id) }
    }
}
