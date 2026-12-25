import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Dialogs

// Your screen, camera, pictures and words in one picture, live on DSnakes Social
ApplicationWindow {
    id: win
    required property var backend
    readonly property var now: backend.state
    readonly property bool off: now.phase === "off"
    property string chosen: ""
    property bool leaving: false
    property int frame: 0
    readonly property var kinds: [["gaming", Look.tr("Gaming")], ["irl", Look.tr("Real life")], ["music", Look.tr("Music")], ["talk", Look.tr("Talking")], ["other", Look.tr("Something else")]]
    function two(n) { return String(n).padStart(2, "0") }
    function clock(s) { return Math.floor(s / 3600) + ":" + two(Math.floor(s / 60) % 60) + ":" + two(s % 60) }
    width: 1120; height: 740; minimumWidth: 940; minimumHeight: 640
    visible: true
    title: off ? Look.tr("DSnakes Live") : Look.tr("You are live") + " · DSnakes Live"
    color: Look.window
    onClosing: close => { if (!off && !leaving) { close.accepted = false; sure.open() } }
    Connections {
        target: win.backend
        function onFrame() { win.frame++ }
        function onMessage(text) { note.text = Look.tr(text); fade.restart() }
        function onChanged() { if (!title.activeFocus && !title.text && win.now.title) title.text = win.now.title }
    }

    component Volume: Row {
        id: volume
        property string name
        property string label
        property string icon
        spacing: 10; width: parent.width
        Toggle { id: on; objectName: "sound-" + volume.name; anchors.verticalCenter: parent.verticalCenter; checked: win.now[volume.name]; Accessible.name: volume.label
            onToggled: { win.backend.sound(volume.name, checked, bar.value); checked = Qt.binding(() => win.now[volume.name]) } }
        Column {
            width: parent.width - 58; spacing: 2
            Txt { text: volume.label; font.pixelSize: 14 }
            Slider {
                id: bar
                width: parent.width; height: 18; from: 0; to: 1.5; enabled: win.now[volume.name]; opacity: enabled ? 1 : 0.4
                value: win.now[volume.name + "Loud"]; Accessible.name: volume.label
                onMoved: win.backend.sound(volume.name, true, value)
                background: Rectangle { y: 7; width: bar.width; height: 4; radius: 2; color: Look.track; Rectangle { width: bar.visualPosition * parent.width; height: 4; radius: 2; color: Look.accent } }
                handle: Rectangle { x: bar.visualPosition * (bar.width - 14); y: 2; width: 14; height: 14; radius: 7; color: Look.text }
            }
        }
    }

    // --- the picture
    Item {
        id: left
        anchors { left: parent.left; top: parent.top; bottom: parent.bottom; right: panel.left; margins: 20 }
        Item {
            id: room
            width: parent.width; height: parent.height - adding.height - 16
            Rectangle {
                id: stage
                readonly property real scaled: Math.min(room.width / 16, room.height / 9)
                anchors.centerIn: parent; width: scaled * 16; height: scaled * 9; radius: 4; color: "black"; clip: true
                Image { objectName: "preview"; anchors.fill: parent; cache: false; source: "image://frames/" + win.frame; visible: win.now.ready }
                Column {
                    anchors.centerIn: parent; width: parent.width - 80; spacing: 14; visible: win.backend.sources.length === 0 && !win.now.away
                    Txt { width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; color: "white"; font { pixelSize: 20; weight: Font.DemiBold } text: Look.tr("What do you want to show?") }
                    Txt { width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; color: "#b8c4bd"; text: Look.tr("Add your screen or a game first. Then your camera, a picture or some text on top. Nobody sees it until you go live.") }
                    Choice { anchors.horizontalCenter: parent.horizontalCenter; strong: true; text: Look.tr("Add screen or window"); onClicked: win.backend.addScreen() }
                }
                MouseArea { anchors.fill: parent; visible: win.backend.sources.length > 0; onClicked: win.chosen = "" }
                Repeater {
                    model: win.now.away ? [] : win.backend.sources
                    delegate: Rectangle {
                        id: box
                        required property var modelData
                        readonly property bool on: win.chosen === modelData.name
                        objectName: "box-" + modelData.kind
                        visible: modelData.shown
                        x: modelData.x * stage.width; y: modelData.y * stage.height; width: modelData.w * stage.width; height: modelData.h * stage.height
                        color: "transparent"; border { width: on ? 2 : hover.containsMouse ? 1 : 0; color: Look.accent }
                        MouseArea {
                            id: hover
                            property point from
                            anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.SizeAllCursor
                            onPressed: mouse => { win.chosen = box.modelData.name; from = mapToItem(stage, mouse.x, mouse.y); from.x -= box.x; from.y -= box.y }
                            onPositionChanged: mouse => { if (pressed) { const p = mapToItem(stage, mouse.x, mouse.y); win.backend.place(box.modelData.name, (p.x - from.x) / stage.width, (p.y - from.y) / stage.height, box.modelData.w) } }
                        }
                        Rectangle {
                            objectName: "grip"
                            visible: box.on; width: 18; height: 18; radius: 9; color: Look.accent; border { width: 2; color: "white" }
                            x: Math.min(parent.width - 9, stage.width - box.x - 18); y: Math.min(parent.height - 9, stage.height - box.y - 18)
                            MouseArea { anchors { fill: parent; margins: -6 } cursorShape: Qt.SizeFDiagCursor
                                onPositionChanged: mouse => { if (pressed) win.backend.place(box.modelData.name, box.modelData.x, box.modelData.y, (mapToItem(stage, mouse.x, 0).x - box.x) / stage.width) } }
                        }
                    }
                }
                Rectangle {
                    visible: !win.off; x: 14; y: 14; width: tag.implicitWidth + 24; height: 30; radius: 15; color: win.now.phase === "live" ? "#d92d3a" : "#b26a00"
                    Txt { id: tag; objectName: "tag"; anchors.centerIn: parent; color: "white"; font { pixelSize: 14; weight: Font.DemiBold }
                        text: win.now.phase === "live" ? Look.tr("LIVE") + "  " + win.clock(win.backend.seconds) : win.now.phase === "again" ? Look.tr("Connecting again…") : Look.tr("Connecting…") }
                }
            }
        }
        Column {
            id: adding
            anchors.bottom: parent.bottom; width: parent.width; spacing: 10
            Flow {
                width: parent.width; spacing: 8
                Choice { objectName: "add-screen"; text: Look.tr("Screen or window"); onClicked: win.backend.addScreen() }
                Repeater { model: win.backend.cameras; delegate: Choice { required property var modelData; text: win.backend.cameras.length > 1 ? modelData.name : Look.tr("Camera"); onClicked: win.backend.addCamera(modelData.device) } }
                Choice { text: Look.tr("Picture"); onClicked: pick.open() }
                Choice { objectName: "add-text"; text: Look.tr("Text"); onClicked: { words.visible = !words.visible; if (words.visible) say.forceActiveFocus() } }
                Txt { visible: win.backend.cameras.length === 0; height: 38; verticalAlignment: Text.AlignVCenter; color: Look.dim; font.pixelSize: 13; text: Look.tr("No camera found") }
            }
            Row {
                id: words
                visible: false; width: parent.width; spacing: 8
                Rectangle { width: parent.width - put.width - 8; height: 38; radius: 19; color: Look.card; border { width: say.activeFocus ? 2 : 0; color: Look.accent }
                    TextInput { id: say; objectName: "say"; anchors { fill: parent; leftMargin: 16; rightMargin: 16 } verticalAlignment: Text.AlignVCenter; clip: true; maximumLength: 200; color: Look.text; font.pixelSize: 15; onAccepted: put.clicked() } }
                Choice { id: put; objectName: "put"; strong: true; text: Look.tr("Add"); onClicked: { win.backend.addText(say.text); say.text = ""; words.visible = false } }
            }
            ListView {
                width: parent.width; height: Math.min(contentHeight, 132); clip: true; spacing: 4; boundsBehavior: Flickable.StopAtBounds
                model: win.backend.sources.slice().reverse()
                delegate: Rectangle {
                    id: line
                    required property var modelData
                    width: ListView.view.width; height: 40; radius: 12; color: win.chosen === modelData.name ? Look.accentSoft : Look.card
                    MouseArea { anchors.fill: parent; onClicked: win.chosen = line.modelData.name }
                    Txt { anchors { left: parent.left; leftMargin: 16; right: tools.left; rightMargin: 10; verticalCenter: parent.verticalCenter } elide: Text.ElideRight; maximumLineCount: 1; text: line.modelData.kind === "screen" ? Look.tr(line.modelData.label) : line.modelData.label.replace(/\s+/g, " ") }
                    Row { id: tools; anchors { right: parent.right; rightMargin: 5; verticalCenter: parent.verticalCenter } spacing: 6
                        Choice { height: 30; visible: win.backend.sources.length > 1; text: Look.tr("To the front"); onClicked: win.backend.front(line.modelData.name) }
                        Choice { objectName: "remove-" + line.modelData.kind; height: 30; text: Look.tr("Remove"); onClicked: win.backend.remove(line.modelData.name) } }
                }
            }
        }
    }

    // --- everything about the stream
    Rectangle {
        id: panel
        anchors { right: parent.right; top: parent.top; bottom: parent.bottom }
        width: 340; color: Look.side
        Flickable {
            anchors { left: parent.left; right: parent.right; top: parent.top; bottom: end.top; margins: 22; bottomMargin: 10 }
            contentHeight: settings.height; clip: true; boundsBehavior: Flickable.StopAtBounds
            ScrollBar.vertical: ScrollBar { }
            Column {
                id: settings
                width: parent.width; spacing: 16
                Txt { text: Look.tr("DSnakes Live"); font { pixelSize: 22; weight: Font.DemiBold } }
                Column { width: parent.width; spacing: 6
                    Txt { text: Look.tr("What is your stream about?"); color: Look.dim; font.pixelSize: 13 }
                    Rectangle { width: parent.width; height: 42; radius: 14; color: Look.card; border { width: title.activeFocus ? 2 : 0; color: Look.accent }
                        TextInput { id: title; objectName: "title"; enabled: win.off; anchors { fill: parent; leftMargin: 14; rightMargin: 14 } verticalAlignment: Text.AlignVCenter; clip: true; maximumLength: 150; color: Look.text; font.pixelSize: 15; selectByMouse: true
                            Component.onCompleted: text = win.now.title
                            Txt { visible: !title.text; anchors.verticalCenter: parent.verticalCenter; color: Look.dim; text: Look.tr("Give it a title") } } }
                }
                Flow { width: parent.width; spacing: 6; enabled: win.off
                    property string value: win.now.kind
                    id: about
                    Repeater { model: win.kinds; delegate: Choice { required property var modelData; height: 32; text: modelData[1]; chosen: about.value === modelData[0]; onClicked: about.value = modelData[0] } } }
                Rectangle { width: parent.width; height: 1; color: Look.hover }
                Volume { name: "mic"; label: Look.tr("Microphone") }
                Volume { name: "pc"; label: Look.tr("Sound of the PC") }
                Rectangle { width: parent.width; height: 6; radius: 3; color: Look.track; Accessible.name: Look.tr("How loud it is")
                    Rectangle { width: parent.width * win.backend.level; height: 6; radius: 3; color: win.backend.level > 0.97 ? "#d92d3a" : Look.accent; Behavior on width { NumberAnimation { duration: 120 } } } }
                Rectangle { width: parent.width; height: 1; color: Look.hover }
                Column { width: parent.width; spacing: 6
                    Txt { text: Look.tr("Quality"); color: Look.dim; font.pixelSize: 13 }
                    Flow { width: parent.width; spacing: 6; enabled: win.off && win.backend.sources.length === 0
                        Repeater { model: [["480p", Look.tr("Light")], ["720p", Look.tr("Good")], ["720p60", Look.tr("Smooth")], ["1080p", Look.tr("Sharp")]]
                            delegate: Choice { required property var modelData; height: 32; text: modelData[1]; chosen: win.now.quality === modelData[0]; onClicked: win.backend.quality(modelData[0]) } } }
                    Txt { width: parent.width; wrapMode: Text.WordWrap; color: Look.dim; font.pixelSize: 13
                        text: win.off && win.backend.sources.length > 0 ? Look.tr("Remove everything from the picture to change this.") :
                              ({"480p": Look.tr("854×480. For slow internet or a slow PC."), "720p": Look.tr("1280×720. Right for most people."), "720p60": Look.tr("1280×720 at 60 pictures a second. For fast games."), "1080p": Look.tr("1920×1080. Needs a fast PC and 6 Mbit/s upload.")})[win.now.quality] }
                }
                Row { visible: win.now.canSave; spacing: 10; width: parent.width
                    Toggle { id: keep; enabled: win.off; anchors.verticalCenter: parent.verticalCenter; checked: win.now.save; Accessible.name: keepText.text }
                    Txt { id: keepText; width: parent.width - 58; wrapMode: Text.WordWrap; font.pixelSize: 14; text: Look.tr("Also keep it as a video on Social") } }
            }
        }
        Column {
            id: end
            anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 22 }
            spacing: 10
            Txt { objectName: "problem"; width: parent.width; wrapMode: Text.WordWrap; visible: text !== ""; font.pixelSize: 14; color: Look.dark ? "#ffb4a8" : "#b3261e"; text: Look.tr(win.now.problem) }
            Txt { width: parent.width; wrapMode: Text.WordWrap; visible: win.off && win.now.signedIn; color: Look.dim; font.pixelSize: 13; text: Look.tr("Everyone on DSnakes Social can watch.") }
            Txt { width: parent.width; wrapMode: Text.WordWrap; visible: !win.now.signedIn; color: Look.dim; font.pixelSize: 14; text: Look.tr("Sign in to your DSnakes account to go live.") }
            Txt { objectName: "numbers"; width: parent.width; visible: !win.off; font.pixelSize: 14; wrapMode: Text.WordWrap; color: Look.dim
                text: (win.now.viewers === 1 ? Look.tr("1 person is watching") : Look.tr(win.now.viewers + " people are watching")) + " · " + (win.now.kbits / 1000).toFixed(1) + " Mbit/s" }
            Row { visible: !win.off; spacing: 8
                Choice { objectName: "break"; chosen: win.now.away; text: win.now.away ? Look.tr("I'm back") : Look.tr("Take a break"); onClicked: win.backend.away(!win.now.away) }
                Choice { text: Look.tr("See it and chat"); onClicked: win.backend.seeIt() } }
            Rectangle {
                id: big
                objectName: "go"
                readonly property bool can: !win.now.signedIn || !win.off || (win.now.ready && !win.now.busy && title.text.trim() !== "" && win.backend.sources.length > 0)
                signal clicked
                width: parent.width; height: 50; radius: 25; opacity: can ? 1 : 0.45; activeFocusOnTab: true
                color: !win.now.signedIn ? Look.accent : "#d92d3a"; border { width: activeFocus ? 2 : 0; color: Look.text }
                Accessible.name: goText.text; Accessible.role: Accessible.Button
                Keys.onReturnPressed: clicked()
                onClicked: { if (!can) return; if (!win.now.signedIn) win.backend.signIn(); else if (win.off) win.backend.go(title.text, about.value, keep.checked); else win.backend.end() }
                Txt { id: goText; anchors.centerIn: parent; color: win.now.signedIn ? "white" : Look.onAccent; font { pixelSize: 17; weight: Font.DemiBold } text: !win.now.signedIn ? Look.tr("Sign in") : win.off ? Look.tr("Go live") : Look.tr("End the stream") }
                MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: big.clicked() }
            }
            Choice { visible: !win.now.signedIn || (win.now.problem !== "" && win.off); text: Look.tr("Try again"); onClicked: win.backend.load() }
        }
    }

    Rectangle {
        anchors { horizontalCenter: left.horizontalCenter; top: parent.top; topMargin: 30 }
        width: Math.min(note.implicitWidth + 40, left.width - 40); height: note.height + 24; radius: 18; color: Look.popup; border { width: 1; color: Look.hover } visible: fade.running
        Txt { id: note; objectName: "note"; anchors.centerIn: parent; width: Math.min(implicitWidth, left.width - 80); wrapMode: Text.WordWrap; horizontalAlignment: Text.AlignHCenter }
        Timer { id: fade; interval: 6000 }
    }
    Popup {
        id: sure
        anchors.centerIn: Overlay.overlay; modal: true; padding: 24
        background: Rectangle { radius: 20; color: Look.popup }
        contentItem: Column { spacing: 18
            Txt { text: Look.tr("You are still live. End the stream and close?") }
            Row { anchors.right: parent.right; spacing: 10
                Choice { text: Look.tr("Stay live"); onClicked: sure.close() }
                Choice { objectName: "leave"; strong: true; text: Look.tr("End and close"); onClicked: { win.leaving = true; win.backend.end(); win.close() } } } }
    }
    FileDialog { id: pick; title: Look.tr("Choose a picture"); nameFilters: [Look.tr("Pictures") + " (*.png *.jpg *.jpeg *.webp *.gif *.svg)"]; onAccepted: win.backend.addPicture(selectedFile) }
}
