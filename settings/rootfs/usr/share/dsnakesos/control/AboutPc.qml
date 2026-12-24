import QtQuick

// This PC at a glance
Rectangle {
    id: card
    required property var about
    signal secret
    height: column.height + 40; radius: 20; color: Look.card
    Image { id: logo; x: 22; anchors.verticalCenter: parent.verticalCenter; width: 84; height: 84; mipmap: true; sourceSize: Qt.size(168, 168); source: "image://icon/dsnakes"
        MouseArea { property int times; anchors.fill: parent; onClicked: { times += 1; wobble.restart(); if (times === 5) { times = 0; card.secret() } } }
        SequentialAnimation { id: wobble; RotationAnimation { target: logo; to: 8; duration: 70 } RotationAnimation { target: logo; to: -8; duration: 90 } RotationAnimation { target: logo; to: 0; duration: 70 } }
    }
    Column {
        id: column
        anchors { left: logo.right; right: parent.right; leftMargin: 24; rightMargin: 20; verticalCenter: parent.verticalCenter }
        spacing: 5
        Txt { text: card.about.system; font { pixelSize: 19; weight: Font.DemiBold } bottomPadding: 3 }
        Repeater {
            model: [[Look.tr("Processor"), card.about.processor], [Look.tr("Graphics"), card.about.graphics], [Look.tr("Memory"), card.about.memory], [Look.tr("Storage"), card.about.disk], ["Kernel", card.about.kernel]]
            Row {
                id: line
                required property var modelData
                width: column.width
                Txt { width: 112; text: line.modelData[0]; color: Look.dim; font.pixelSize: 13 }
                Txt { width: parent.width - 112; text: Look.tr(line.modelData[1]); elide: Text.ElideRight; font.pixelSize: 13 }
            }
        }
    }
}
