import QtQuick

// What you see: plain Qt Quick, so it can be tested without a desktop.
FocusScope {
    id: view
    property bool dark: true
    property color accent: "#4caf50"
    property var now: ({})
    property Component icon
    property string language: Qt.locale().name.slice(0, 2)
    signal change(string name, string value)
    signal open(string command)
    signal done
    readonly property color ink: dark ? "#eeeff3" : "#12160f"
    readonly property color dim: Qt.alpha(ink, 0.66)
    function veil(a) { return dark ? Qt.rgba(1, 1, 1, a) : Qt.rgba(0, 0.08, 0.03, a) }
    readonly property var net: now.network || ({})
    readonly property var tiles: [
        net.wifi ? { id: "wifi", icon: net.wifi.on ? "dsnakes-sym-wifi" : "dsnakes-sym-wifi-off", on: net.wifi.on, text: net.wifi.on ? net.wifi.name || words.t.none : words.t.off, more: "systemsettings kcm_networkmanagement" }
                 : { id: "cable", icon: net.cable ? "dsnakes-sym-cable" : "dsnakes-sym-cable-off", on: !!net.cable, text: net.cable ? words.t.on : words.t.none, more: "systemsettings kcm_networkmanagement", fixed: true },
        now.bluetooth ? { id: "bluetooth", icon: "dsnakes-sym-bluetooth", on: now.bluetooth.on, text: now.bluetooth.name, more: "systemsettings kcm_bluetooth" } : null,
        { id: "quiet", icon: "dsnakes-sym-quiet", on: !!now.quiet }, { id: "game", icon: "dsnakes-sym-game", on: !!now.game },
        { id: "night", icon: "dsnakes-sym-night", on: !!now.night, more: "systemsettings kcm_nightlight" }, { id: "light", icon: "dsnakes-sym-light", on: !!now.light },
        now.saver === null || now.saver === undefined ? null : { id: "saver", icon: "dsnakes-sym-saver", on: now.saver },
        now.microphone ? { id: "microphone", icon: now.microphone.muted ? "dsnakes-sym-microphone-off" : "dsnakes-sym-microphone", on: !now.microphone.muted } : null
    ].filter(t => t)
    implicitWidth: 380
    implicitHeight: all.height + 36
    Texts { id: words; language: view.language }
    Keys.onEscapePressed: done()

    component Label: Text { color: view.ink; font.pixelSize: 14; textFormat: Text.PlainText; elide: Text.ElideRight }
    component Picture: Loader {
        property string name
        width: 22; height: 22; sourceComponent: view.icon
        onLoaded: item.name = Qt.binding(() => name)
    }
    component Press: Rectangle {
        id: press
        property string label
        property bool lit: false
        signal clicked
        activeFocusOnTab: true
        radius: 16
        color: lit ? Qt.alpha(view.accent, area.containsMouse ? 0.46 : 0.34) : view.veil(area.containsMouse ? 0.15 : 0.075)
        border { width: activeFocus ? 2 : lit ? 1 : 0; color: activeFocus ? view.accent : Qt.alpha(view.accent, 0.7) }
        Accessible.role: Accessible.Button; Accessible.name: label
        Keys.onReturnPressed: clicked()
        Keys.onSpacePressed: clicked()
        MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: press.clicked() }
        Behavior on color { ColorAnimation { duration: 120 } }
    }
    component Slide: Item {
        id: slide
        property string name
        property string label
        property string picture
        property real value: 0
        property bool muted: false
        property real shown: value
        signal toggled
        signal moved(int to)
        onValueChanged: if (!hold.pressed && !send.running) shown = value
        width: all.width; height: 40
        Press { id: button; width: 40; height: 40; radius: 20; label: slide.label; objectName: "mute-" + slide.name; onClicked: slide.toggled(); Picture { anchors.centerIn: parent; name: slide.picture } }
        Rectangle {
            id: bar
            objectName: "slide-" + slide.name
            anchors { left: button.right; leftMargin: 12; right: number.left; rightMargin: 10; verticalCenter: parent.verticalCenter }
            height: 26; radius: 13; color: view.veil(0.11); clip: true
            border { width: activeFocus ? 2 : 0; color: view.accent }
            activeFocusOnTab: true
            Accessible.role: Accessible.Slider; Accessible.name: slide.label
            Keys.onLeftPressed: go(slide.shown - 5)
            Keys.onRightPressed: go(slide.shown + 5)
            function go(to) { slide.shown = Math.max(0, Math.min(100, Math.round(to))); send.restart() }
            Rectangle { width: Math.max(26, bar.width * slide.shown / 100); height: parent.height; radius: 13; opacity: slide.muted ? 0.35 : 1
                gradient: Gradient { orientation: Gradient.Horizontal; GradientStop { position: 0; color: Qt.darker(view.accent, 1.25) } GradientStop { position: 1; color: view.accent } } }
            MouseArea { id: hold; anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onPressed: e => bar.go(100 * e.x / width); onPositionChanged: e => bar.go(100 * e.x / width); onWheel: e => bar.go(slide.shown + (e.angleDelta.y > 0 ? 5 : -5)) }
        }
        Label { id: number; anchors { right: parent.right; verticalCenter: parent.verticalCenter } width: 38; horizontalAlignment: Text.AlignRight; color: view.dim; text: Math.round(slide.shown) + "%" }
        Timer { id: send; interval: 60; onTriggered: slide.moved(slide.shown) }
    }

    Column {
        id: all
        x: 18; y: 18; width: view.width - 36; spacing: 14
        Item {
            width: parent.width; height: 24
            Label { text: words.t.title; font { pixelSize: 17; weight: Font.DemiBold } }
            Row {
                visible: !!view.now.battery; anchors.right: parent.right; spacing: 6
                Picture { width: 20; height: 20; name: view.now.battery ? "dsnakes-sym-battery-" + (view.now.battery.charging ? "charging" : Math.round(view.now.battery.value / 25)) : "" }
                Label { color: view.dim; text: view.now.battery ? view.now.battery.value + "%" + (view.now.battery.charging ? "  " + words.t.charging : "") : "" }
            }
        }
        Grid {
            columns: 2; spacing: 10
            Repeater {
                model: view.tiles.length
                Press {
                    id: tile
                    required property int index
                    readonly property var it: view.tiles[index] || ({ id: "", icon: "", on: false })
                    objectName: "tile-" + it.id
                    width: (all.width - 10) / 2; height: 58; lit: it.on; label: (words.t[it.id] || "") + ", " + (it.on ? words.t.on : words.t.off)
                    onClicked: it.fixed ? view.open(it.more) : view.change(it.id, it.on ? "off" : "on")
                    Picture { x: 14; anchors.verticalCenter: parent.verticalCenter; name: tile.it.icon }
                    Column {
                        anchors { left: parent.left; leftMargin: 46; right: parent.right; rightMargin: tile.it.more && !tile.it.fixed ? 34 : 10; verticalCenter: parent.verticalCenter }
                        Label { width: parent.width; font.weight: Font.Medium; text: words.t[tile.it.id] || "" }
                        Label { width: parent.width; color: view.dim; font.pixelSize: 12; text: tile.it.text || (tile.it.on ? words.t.on : words.t.off) }
                    }
                    Press {
                        visible: !!tile.it.more && !tile.it.fixed
                        objectName: "more-" + tile.it.id
                        label: words.t.more + " " + (words.t[tile.it.id] || "")
                        anchors { right: parent.right; rightMargin: 6; verticalCenter: parent.verticalCenter } width: 26; height: 40; radius: 10; color: "transparent"
                        onClicked: view.open(tile.it.more)
                        Label { anchors.centerIn: parent; text: "›"; font.pixelSize: 20; color: view.dim }
                    }
                }
            }
        }
        Slide {
            name: "volume"; label: words.t.sound; visible: !!view.now.volume
            value: view.now.volume ? view.now.volume.value : 0; muted: !!view.now.volume && view.now.volume.muted
            picture: muted || shown === 0 ? "dsnakes-sym-volume-off" : shown < 34 ? "dsnakes-sym-volume-low" : shown < 67 ? "dsnakes-sym-volume-medium" : "dsnakes-sym-volume-high"
            onToggled: view.change("sound", muted ? "on" : "off"); onMoved: to => view.change("volume", String(to))
        }
        Slide {
            name: "brightness"; label: words.t.brightness; visible: typeof view.now.brightness === "number"
            value: visible ? view.now.brightness : 0; picture: "dsnakes-sym-brightness"
            onToggled: view.open("systemsettings kcm_kscreen"); onMoved: to => view.change("brightness", String(to))
        }
        Rectangle {
            readonly property var song: view.now.music || ({ title: "", artist: "", cover: "" })
            id: player
            objectName: "music"
            visible: !!view.now.music
            width: parent.width; height: 72; radius: 16; color: view.veil(0.075)
            Rectangle {
                x: 12; anchors.verticalCenter: parent.verticalCenter; width: 48; height: 48; radius: 10; color: Qt.alpha(view.accent, 0.3); clip: true
                Picture { anchors.centerIn: parent; name: "dsnakes-sym-music"; width: 30; height: 30 }
                Image { anchors.fill: parent; source: player.song.cover; asynchronous: true; fillMode: Image.PreserveAspectCrop; sourceSize: Qt.size(96, 96); visible: status === Image.Ready }
            }
            Column {
                anchors { left: parent.left; leftMargin: 72; right: buttons.left; rightMargin: 8; verticalCenter: parent.verticalCenter } spacing: 2
                Label { width: parent.width; font.weight: Font.Medium; text: player.song.title }
                Label { width: parent.width; color: view.dim; font.pixelSize: 12; text: player.song.artist; visible: text !== "" }
            }
            Row {
                id: buttons
                anchors { right: parent.right; rightMargin: 10; verticalCenter: parent.verticalCenter } spacing: 4
                Repeater {
                    model: [["previous", "dsnakes-sym-previous"], ["play", player.song.playing ? "dsnakes-sym-pause" : "dsnakes-sym-play"], ["next", "dsnakes-sym-next"]]
                    Press {
                        required property var modelData
                        objectName: "music-" + modelData[0]
                        visible: modelData[0] === "play" || !!player.song[modelData[0]]
                        label: modelData[0] === "play" && player.song.playing ? words.t.pause : words.t[modelData[0]]; width: 36; height: 36; radius: 18; lit: modelData[0] === "play"
                        onClicked: view.change("music", modelData[0])
                        Picture { anchors.centerIn: parent; name: parent.modelData[1]; width: 18; height: 18 }
                    }
                }
            }
        }
        Row {
            spacing: 10
            Repeater {
                model: [["screenshot", "dsnakes-sym-screenshot", "spectacle -r"], ["text", "dsnakes-sym-text", "dsnakesos-text"], ["lock", "dsnakes-sym-lock", "loginctl lock-session"], ["settings", "dsnakes-sym-settings", "dsnakesos-control"]]
                Press {
                    required property var modelData
                    objectName: "do-" + modelData[0]
                    label: words.t[modelData[0]]; width: (all.width - 30) / 4; height: 62
                    onClicked: view.open(modelData[2])
                    Picture { anchors.horizontalCenter: parent.horizontalCenter; y: 11; name: parent.modelData[1] }
                    Label { anchors { bottom: parent.bottom; bottomMargin: 8 } width: parent.width; leftPadding: 4; rightPadding: 4; horizontalAlignment: Text.AlignHCenter; font.pixelSize: 11; color: view.dim; text: parent.label }
                }
            }
        }
    }
}
