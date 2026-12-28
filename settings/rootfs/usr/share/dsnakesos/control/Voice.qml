import QtQuick
import QtMultimedia

// Plays one voice message at a time; used by Friends.qml
Item {
    readonly property bool playing: media.playbackState === MediaPlayer.PlayingState
    readonly property bool broken: media.error !== MediaPlayer.NoError
    readonly property real position: media.position / 1000
    function play(address) {
        if (media.source.toString() !== address) media.source = address
        else if (playing) return media.pause()
        media.play()
    }
    function seek(seconds) { media.position = seconds * 1000 }
    function stop() { media.stop(); media.source = "" }
    MediaPlayer { id: media; audioOutput: AudioOutput { } }
}
