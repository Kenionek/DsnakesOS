import QtQuick
import QtQuick.Controls.Basic
import QtMultimedia

// One video, with its buttons; used by Watch.qml
Rectangle {
    id: all
    property var win: null
    readonly property var item: win ? win.playing : null
    property bool awake: true
    function toggle() { media.playbackState === MediaPlayer.PlayingState ? media.pause() : media.play() }
    function jump(s) { media.position = Math.max(0, Math.min(media.duration, media.position + s * 1000)); awake = true; rest.restart() }
    color: "black"
    MediaPlayer {
        id: media
        source: all.item ? all.item.url : ""
        videoOutput: picture; audioOutput: AudioOutput { id: sound }
        onSourceChanged: play()
    }
    VideoOutput { id: picture; anchors.fill: parent }
    BusyIndicator { anchors.centerIn: parent; running: media.mediaStatus === MediaPlayer.LoadingMedia || media.mediaStatus === MediaPlayer.StalledMedia }
    MouseArea { anchors.fill: parent; hoverEnabled: true; cursorShape: all.awake ? Qt.ArrowCursor : Qt.BlankCursor
        onPositionChanged: { all.awake = true; rest.restart() } onClicked: all.toggle(); onDoubleClicked: all.win.full = !all.win.full }
    Timer { id: rest; interval: 2500; running: true; onTriggered: if (media.playbackState === MediaPlayer.PlayingState) all.awake = false }
    Column { anchors.centerIn: parent; visible: media.error !== MediaPlayer.NoError; spacing: 14
        Txt { anchors.horizontalCenter: parent.horizontalCenter; color: "white"; text: Look.tr("This video can't be played here.") }
        Choice { anchors.horizontalCenter: parent.horizontalCenter; strong: true; text: Look.tr("Open in browser"); onClicked: all.win.backend.site("videos", all.item.token) } }
    component Sign: Text { id: sign; property string name; property string picture; signal clicked; color: "white"; font.pixelSize: 24; width: 40; horizontalAlignment: Text.AlignHCenter; textFormat: Text.PlainText
        height: 32; Accessible.name: name; Accessible.role: Accessible.Button
        Sym { anchors.centerIn: parent; name: sign.picture; size: 24; ink: "#ffffff" }
        MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: parent.clicked() } }
    Rectangle {
        width: parent.width; height: 76; visible: all.awake || media.playbackState !== MediaPlayer.PlayingState
        gradient: Gradient { GradientStop { position: 0; color: "#c0000000" } GradientStop { position: 1; color: "transparent" } }
        Row { x: 20; y: 16; spacing: 14; width: parent.width - 220
            Sign { objectName: "closeVideo"; text: "‹"; name: Look.tr("Back"); font.pixelSize: 32; onClicked: all.win.stop() }
            Column { width: parent.width - 60
                Txt { width: parent.width; elide: Text.ElideRight; color: "white"; font { pixelSize: 17; weight: Font.DemiBold } text: all.item ? all.item.title : "" }
                Txt { color: "#cccccc"; font.pixelSize: 13; text: all.item ? all.item.name : "" } } }
        Choice { anchors { right: parent.right; rightMargin: 20 } y: 18; text: Look.tr("Like or reply"); color: "#40ffffff"; onClicked: { media.pause(); all.win.backend.site("videos", all.item.token) } }
    }
    Rectangle {
        anchors.bottom: parent.bottom; width: parent.width; height: 92; visible: all.awake || media.playbackState !== MediaPlayer.PlayingState
        gradient: Gradient { GradientStop { position: 0; color: "transparent" } GradientStop { position: 1; color: "#d0000000" } }
        Slider {
            id: seek
            x: 20; y: 22; width: parent.width - 40; height: 18; from: 0; to: Math.max(1, media.duration); Accessible.name: Look.tr("Position in the video")
            value: pressed ? value : media.position
            onPressedChanged: if (!pressed) media.position = value
            background: Rectangle { y: 7; width: seek.width; height: 4; radius: 2; color: "#50ffffff"; Rectangle { width: seek.visualPosition * parent.width; height: 4; radius: 2; color: Look.accent } }
            handle: Rectangle { x: seek.visualPosition * (seek.width - 14); y: 2; width: 14; height: 14; radius: 7; color: "white" }
        }
        Row { x: 14; y: 46; spacing: 4
            Sign { picture: "previous"; name: Look.tr("Previous"); onClicked: all.win.next(-1) }
            Sign { picture: media.playbackState === MediaPlayer.PlayingState ? "pause" : "play"; name: Look.tr("Play"); onClicked: all.toggle() }
            Sign { picture: "next"; name: Look.tr("Next"); onClicked: all.win.next(1) }
            Txt { height: 30; verticalAlignment: Text.AlignVCenter; color: "white"; font.pixelSize: 13; text: all.win ? all.win.clock(media.position / 1000) + " / " + all.win.clock(media.duration / 1000) : "" } }
        Row { anchors { right: parent.right; rightMargin: 20 } y: 46; spacing: 10
            Slider { id: loud; anchors.verticalCenter: parent.verticalCenter; width: 100; height: 18; from: 0; to: 1; value: 1; onMoved: sound.volume = value; Accessible.name: Look.tr("Volume")
                background: Rectangle { y: 7; width: loud.width; height: 4; radius: 2; color: "#50ffffff"; Rectangle { width: loud.visualPosition * parent.width; height: 4; radius: 2; color: "white" } }
                handle: Rectangle { x: loud.visualPosition * (loud.width - 12); y: 3; width: 12; height: 12; radius: 6; color: "white" } }
            Sign { picture: "screenshot"; name: Look.tr("Whole screen"); onClicked: all.win.full = !all.win.full } }
    }
}
