import QtQuick

// One of our line icons, in the colour you give it
Image {
    property string name
    property color ink: Look.text
    property int size: 20
    width: size; height: size
    sourceSize: Qt.size(size * 2, size * 2)
    mipmap: true
    source: name ? "image://icon/line/" + name + "/" + String(ink).slice(1) : ""
}
