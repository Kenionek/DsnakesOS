import QtQuick

// A line that moves to the left as time passes
Rectangle {
    id: graph
    property string title
    property string value
    property string details
    property var points: []
    property real most: 0 // 0: as high as the highest point
    property bool large: false
    radius: 18; color: Look.card
    Accessible.role: Accessible.Graphic; Accessible.name: title + ": " + value
    Txt { x: 18; y: 14; text: graph.title; color: Look.dim; font.pixelSize: 14 }
    Txt { x: 18; y: 34; width: parent.width - 36; elide: Text.ElideRight; text: graph.value; font { pixelSize: graph.large ? 26 : 21; weight: Font.DemiBold } }
    Txt { x: 18; anchors { bottom: parent.bottom; bottomMargin: 12 } width: parent.width - 36; elide: Text.ElideRight; text: graph.details; color: Look.dim; font.pixelSize: 13 }
    Canvas {
        id: line
        anchors { fill: parent; topMargin: graph.large ? 74 : 66; bottomMargin: graph.details ? 38 : 14; leftMargin: 18; rightMargin: 18 }
        property color ink: Look.accent
        onInkChanged: requestPaint()
        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()
        Connections { target: graph; function onPointsChanged() { line.requestPaint() } }
        onPaint: {
            const c = getContext("2d"), p = graph.points, w = width, h = height
            c.reset()
            c.strokeStyle = Look.track; c.lineWidth = 1; c.beginPath(); c.moveTo(0, h - 0.5); c.lineTo(w, h - 0.5); c.stroke()
            if (!p || p.length < 2) return
            const high = graph.most || Math.max(1, ...p) * 1.15
            c.beginPath()
            for (let i = 0; i < p.length; i++) c.lineTo(i * w / (p.length - 1), h - 1 - Math.min(1, p[i] / high) * (h - 3))
            c.strokeStyle = ink; c.lineWidth = 2; c.lineJoin = "round"; c.stroke()
            c.lineTo(w, h); c.lineTo(0, h); c.closePath()
            c.fillStyle = Qt.alpha(ink, 0.16); c.fill()
        }
    }
}
