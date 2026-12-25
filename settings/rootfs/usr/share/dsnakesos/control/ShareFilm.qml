import QtQuick
import QtQuick.Controls.Basic

// Share a video: choose the part, the shape and who may see it
ApplicationWindow {
    id: win
    required property var backend
    property bool everyone: false
    property string shape: "wide"
    readonly property real all: backend.about.seconds
    readonly property bool tall: backend.about.height > backend.about.width
    readonly property real begin: part.first.value
    readonly property real end: part.second.value
    readonly property bool tooLong: end - begin > backend.longest && !(end - begin > all - 0.2 && shape === "wide")
    function seek(s) { if (preview.item) preview.item.seek(s) }
    function clock(s) { return Math.floor(s / 60) + ":" + String(Math.floor(s % 60)).padStart(2, "0") }
    width: 900; height: 720; minimumWidth: 720; minimumHeight: 600
    visible: true
    title: Look.tr("Share on DSnakes Social")
    color: Look.window
    onClosing: backend.stop()
    Shortcut { sequence: "Esc"; onActivated: win.close() }
    Column {
        id: form
        anchors { left: parent.left; right: parent.right; top: parent.top; bottom: buttons.top; margins: 24 }
        spacing: 14
        Rectangle {
            id: stage
            width: parent.width; height: parent.height - 300; radius: 18; color: "black"; clip: true
            readonly property real ratio: win.backend.about.width / Math.max(1, win.backend.about.height)
            readonly property bool upright: win.shape !== "wide"
            Item {
                id: shown
                anchors.centerIn: parent
                height: stage.upright ? parent.height : Math.min(parent.height, parent.width / stage.ratio); width: stage.upright ? height * 9 / 16 : height * stage.ratio
                clip: true
                Rectangle { anchors.fill: parent; visible: win.shape === "whole"; color: "#26302b" }
                Loader { id: preview; anchors.fill: parent; source: "FilmPreview.qml"
                    onLoaded: { item.film = win.backend.source; item.begin = Qt.binding(() => win.begin); item.end = Qt.binding(() => win.end); item.crop = Qt.binding(() => win.shape === "middle") } }
            }
            MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: if (preview.item) preview.item.toggle() }
            Text { anchors.centerIn: parent; visible: preview.item !== null && !preview.item.playing; text: "▶\uFE0E"; color: "white"; opacity: 0.85; font.pixelSize: 54 }
        }
        Item {
            width: parent.width; height: 48
            RangeSlider {
                id: part
                objectName: "part"
                width: parent.width; height: 26; from: 0; to: Math.max(1, win.all); enabled: !win.backend.busy
                first.value: 0; second.value: to
                first.onMoved: { if (second.value - first.value < 1) first.value = Math.max(0, second.value - 1); win.seek(first.value) }
                second.onMoved: { if (second.value - first.value < 1) second.value = Math.min(to, first.value + 1); win.seek(second.value) }
                background: Rectangle { x: part.leftPadding; y: 10; width: part.availableWidth; height: 6; radius: 3; color: Look.track
                    Rectangle { x: part.first.visualPosition * parent.width; width: (part.second.visualPosition - part.first.visualPosition) * parent.width; height: 6; radius: 3; color: Look.accent } }
                first.handle: Rectangle { x: part.leftPadding + part.first.visualPosition * (part.availableWidth - width); y: 1; width: 14; height: 24; radius: 7; color: Look.text; border { width: part.first.hovered || part.activeFocus ? 3 : 0; color: Look.accent } }
                second.handle: Rectangle { x: part.leftPadding + part.second.visualPosition * (part.availableWidth - width); y: 1; width: 14; height: 24; radius: 7; color: Look.text; border { width: part.second.hovered || part.activeFocus ? 3 : 0; color: Look.accent } }
            }
            Txt { y: 28; font.pixelSize: 13; color: win.tooLong ? (Look.dark ? "#ffb4a8" : "#b3261e") : Look.dim
                text: win.tooLong ? Look.tr("Choose a part of " + Math.floor(win.backend.longest / 60) + " minutes or less.") : Look.tr("Drag the ends to share only a part.") }
            Txt { y: 28; anchors.right: parent.right; font.pixelSize: 13; color: Look.dim; text: win.clock(win.begin) + " – " + win.clock(win.end) + "  (" + win.clock(win.end - win.begin) + ")" }
        }
        Row { spacing: 8; visible: !win.tall; enabled: !win.backend.busy
            Repeater { model: [["wide", Look.tr("Wide, as a video")], ["middle", Look.tr("Upright, only the middle")], ["whole", Look.tr("Upright, the whole picture")]]
                delegate: Choice { required property var modelData; objectName: "shape-" + modelData[0]; text: modelData[1]; chosen: win.shape === modelData[0]; onClicked: win.shape = modelData[0] } }
        }
        component Words: Rectangle {
            id: box
            property alias text: input.text
            property alias input: input
            property string hint
            width: parent.width; radius: 14; color: Look.card; border { width: input.activeFocus ? 2 : 0; color: Look.accent }
            Flickable { anchors { fill: parent; margins: 12 } clip: true; contentHeight: input.height; boundsBehavior: Flickable.StopAtBounds
                TextEdit { id: input; width: parent.width; wrapMode: TextEdit.Wrap; textFormat: TextEdit.PlainText; color: Look.text; font.pixelSize: 15; selectByMouse: true
                    Txt { visible: input.text === ""; text: box.hint; color: Look.dim } } }
        }
        Words { id: title; height: 44; hint: Look.tr("Give it a title"); input.objectName: "title"; input.focus: true; input.onTextChanged: if (text.indexOf("\n") >= 0 || text.length > 128) text = text.replace(/\n/g, " ").slice(0, 128) }
        Words { id: words; height: 66; hint: Look.tr("Say something about it"); input.objectName: "words" }
        Row { spacing: 10
            Txt { anchors.verticalCenter: parent.verticalCenter; text: Look.tr("Who can see it?"); color: Look.dim }
            Choice { text: Look.tr("Friends"); chosen: !win.everyone; onClicked: win.everyone = false }
            Choice { objectName: "everyone"; text: Look.tr("Everyone"); chosen: win.everyone; onClicked: win.everyone = true } }
    }
    Item {
        id: buttons
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 24 } height: 44
        Column { anchors { left: parent.left; right: row.left; rightMargin: 16; verticalCenter: parent.verticalCenter } spacing: 6
            Txt { objectName: "state"; width: parent.width; wrapMode: Text.WordWrap; font.pixelSize: 13; color: Look.dim
                text: win.backend.state ? Look.tr(win.backend.state) + (win.backend.busy ? " " + Math.round(win.backend.far * 100) + "%" : "") : win.shape === "wide" && !win.tall ? Look.tr("It comes under Videos on DSnakes Social.") : Look.tr("It comes under Shorts on DSnakes Social.") }
            Rectangle { visible: win.backend.busy; width: parent.width; height: 4; radius: 2; color: Look.track; Rectangle { width: parent.width * win.backend.far; height: 4; radius: 2; color: Look.accent } } }
        Row { id: row; anchors { right: parent.right; verticalCenter: parent.verticalCenter } spacing: 10
            Choice { text: win.backend.done ? Look.tr("Close") : win.backend.busy ? Look.tr("Stop") : Look.tr("Cancel"); onClicked: win.backend.busy ? win.backend.stop() : win.close() }
            Choice { visible: win.backend.done; strong: true; text: Look.tr("See it on Social"); onClicked: { win.backend.site(); win.close() } }
            Choice { objectName: "send"; visible: !win.backend.done; strong: true; enabled: !win.backend.busy && win.all > 0 && !win.tooLong && title.text.trim() !== ""; text: Look.tr("Share"); onClicked: { if (preview.item) preview.item.pause(); win.backend.share(title.text, words.text.trim(), win.everyone ? "public" : "friends", win.begin, win.end, win.shape) } } }
    }
}
