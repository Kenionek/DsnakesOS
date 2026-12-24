import QtQuick

// One setting: opens something, or is a switch
Rectangle {
    id: box
    objectName: "card"
    required property var backend
    required property var ask
    required property var item
    readonly property bool isSwitch: item.check !== undefined
    function act() {
        if (isSwitch) return
        if (item.ask) ask.show(item.title, item.ask, () => backend.run(item.title))
        else backend.run(item.title)
    }
    height: Math.max(66, texts.height + 26); radius: 16
    activeFocusOnTab: !isSwitch
    Accessible.name: item.title; Accessible.description: item.text; Accessible.role: Accessible.Button
    Keys.onReturnPressed: act()
    border { width: activeFocus ? 2 : 0; color: Look.accent }
    color: area.containsMouse && !isSwitch ? Look.hover : Look.card
    Image { x: 18; anchors.verticalCenter: parent.verticalCenter; sourceSize: Qt.size(30, 30); source: "image://icon/" + box.item.icon }
    Column {
        id: texts
        anchors { left: parent.left; right: end.left; leftMargin: 66; rightMargin: 16; verticalCenter: parent.verticalCenter }
        spacing: 2
        Txt { width: parent.width; wrapMode: Text.WordWrap; text: Look.tr(box.item.title) }
        Txt { width: parent.width; wrapMode: Text.WordWrap; text: Look.tr(box.item.text || ""); color: Look.dim; font.pixelSize: 13 }
    }
    MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; cursorShape: box.isSwitch ? Qt.ArrowCursor : Qt.PointingHandCursor; onClicked: box.act() }
    Item {
        id: end
        anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter }
        width: box.isSwitch ? 48 : verb.implicitWidth; height: 28
        Txt { id: verb; visible: !box.isSwitch; anchors.verticalCenter: parent.verticalCenter; text: (box.item.button && box.item.button !== "Open" ? Look.tr(box.item.button) + "  " : "") + "›"; color: Look.dim }
        Toggle {
            id: toggle
            objectName: "switch"
            visible: box.isSwitch; anchors.centerIn: parent
            Accessible.name: box.item.title
            function set(on) { busy = true; box.backend.switch(box.item.title, on) }
            onToggled: {
                if (checked && box.item.ask) { checked = false; box.ask.show(box.item.title, box.item.ask, () => { checked = true; set(true) }) }
                else set(checked)
            }
            Connections { target: box.backend; function onSwitched(title, on) { if (title === box.item.title) { toggle.checked = on; toggle.busy = false } } }
            Component.onCompleted: if (box.isSwitch) box.backend.refresh(box.item.title)
        }
    }
}
