import QtQuick
import QtMultimedia

// The film itself, apart from the window: without a player you can still share
Item {
    id: item
    property url film
    property real begin: 0
    property real end: 0
    property bool crop: false
    readonly property bool playing: media.playbackState === MediaPlayer.PlayingState
    function seek(seconds) { media.pause(); media.position = seconds * 1000 }
    function pause() { media.pause() }
    function toggle() {
        if (playing) return media.pause()
        if (media.position / 1000 < begin || media.position / 1000 >= end - 0.1) media.position = begin * 1000
        media.play()
    }
    MediaPlayer {
        id: media
        source: item.film; videoOutput: picture; audioOutput: AudioOutput { muted: !media.shown }
        onPositionChanged: if (item.playing && position / 1000 >= item.end) { pause(); position = item.begin * 1000 }
        property bool shown: false
        // Paused right away it stays black: play until there is a picture
        onMediaStatusChanged: if (!shown && mediaStatus === MediaPlayer.LoadedMedia) play()
    }
    Connections { target: picture.videoSink; enabled: !media.shown; function onVideoFrameChanged() { if (picture.sourceRect.width > 0) { media.shown = true; media.pause() } } }
    VideoOutput { id: picture; anchors.fill: parent; fillMode: item.crop ? VideoOutput.PreserveAspectCrop : VideoOutput.PreserveAspectFit }
}
