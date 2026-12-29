import QtQuick
import QtQuick.Window

// One window on every screen. The first touch closes them all.
QtObject {
    id: saver
    property var windows: Instantiator {
        model: Qt.application.screens
        delegate: Window {
            id: win
            required property var modelData
            property real time: 0
            property point first: Qt.point(-1, -1)
            screen: modelData
            x: modelData.virtualX; y: modelData.virtualY
            width: modelData.width; height: modelData.height
            visibility: Window.FullScreen
            flags: Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
            color: "black"
            title: "DSnakes"
            Loader { anchors.fill: parent; Component.onCompleted: setSource(ribbons, { colours: colours }) }
            // Drifts slowly, so nothing stays in one place on the screen
            Timer { interval: 40; repeat: true; running: true; onTriggered: win.time += 0.04 }
            Timer { interval: 1000; repeat: true; running: true; triggeredOnStart: true; onTriggered: { const now = new Date(); hours.text = Qt.formatTime(now, "HH:mm"); day.text = now.toLocaleDateString(Qt.locale(), "dddd d MMMM") } }
            Column {
                objectName: "middle"
                x: (win.width - width) * (0.5 + 0.36 * Math.sin(win.time * 0.031))
                y: (win.height - height) * (0.36 + 0.26 * Math.sin(win.time * 0.043 + 1))
                spacing: 6
                Image { anchors.horizontalCenter: parent.horizontalCenter; height: win.height * 0.3; width: height; fillMode: Image.PreserveAspectFit; mipmap: true; source: "logo-os.png"; sourceSize.height: 600 }
                Text { id: hours; anchors.horizontalCenter: parent.horizontalCenter; color: "#f2f5f3"; font.pixelSize: win.height * 0.13; font.weight: Font.DemiBold; textFormat: Text.PlainText }
                Text { id: day; anchors.horizontalCenter: parent.horizontalCenter; color: "#c4cdc7"; font.pixelSize: win.height * 0.03; textFormat: Text.PlainText }
            }
            MouseArea {
                anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.BlankCursor
                onPressed: Qt.quit()
                onWheel: Qt.quit()
                // Where the pointer is while the window opens is not a touch
                onPositionChanged: e => { if (win.first.x < 0 || win.time < 0.8) win.first = Qt.point(e.x, e.y); else if (Math.abs(e.x - win.first.x) + Math.abs(e.y - win.first.y) > 12) Qt.quit() }
            }
            Item { focus: true; Keys.onPressed: Qt.quit() }
        }
    }
}
