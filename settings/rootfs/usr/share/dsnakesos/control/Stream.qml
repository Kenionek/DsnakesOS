import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Dialogs

// A small studio: scenes on the left, the picture in the middle with the sound
// under it, and on the right what you add, change, read and say.
ApplicationWindow {
    id: win
    required property var backend
    readonly property var now: backend.state
    readonly property bool off: now.phase === "off"
    property string chosen: ""
    readonly property var item: backend.items[chosen] || null
    property string tab: "add"
    property bool leaving: false
    property int frame: 0
    property real guideX: -1
    property real guideY: -1
    readonly property bool typing: activeFocusItem !== null && activeFocusItem.cursorPosition !== undefined
    readonly property color red: "#d92d3a"
    readonly property var kinds: [["gaming", Look.tr("Gaming")], ["irl", Look.tr("Real life")], ["music", Look.tr("Music")], ["talk", Look.tr("Talking")], ["other", Look.tr("Something else")]]
    readonly property var names: ({screen: Look.tr("Screen or window"), camera: Look.tr("Camera"), picture: Look.tr("Picture"), text: Look.tr("Text"), backdrop: Look.tr("Background"), countdown: Look.tr("Countdown"), clock: Look.tr("Clock"), chat: Look.tr("Chat on screen"), poll: Look.tr("Poll"), goal: Look.tr("Goal")})
    readonly property var tints: ({screen: "#3f7fd1", camera: "#d17f3f", picture: "#a05fd1", text: "#e2e8e4", backdrop: "#2c5a40", countdown: "#5fe08a", clock: "#5fe08a", chat: "#d15fa0", poll: "#d1b03f", goal: "#d1b03f"})
    readonly property var themes: [["green", "#2fa35c", Look.tr("Green")], ["blue", "#2f86d6", Look.tr("Blue")], ["pink", "#d6408f", Look.tr("Pink")], ["dark", "#59615d", Look.tr("Dark")]]
    readonly property color shade: (themes.find(t => t[0] === backend.look) || themes[0])[1]
    function two(n) { return String(n).padStart(2, "0") }
    function clock(s) { return (s >= 3600 ? Math.floor(s / 3600) + ":" : "") + two(Math.floor(s / 60) % 60) + ":" + two(s % 60) }
    function called(i) { const own = i.kind === "text" ? i.text : i.kind === "backdrop" ? i.title : i.label; return own ? String(own).replace(/\s+/g, " ") : names[i.kind] }
    readonly property var tools: backend.tools
    property int unread: 0
    function space(m) { return m >= 120 ? Look.tr("Room for about " + Math.min(99, Math.floor(m / 60)) + " hours of video.") : Look.tr("Room for about " + m + " minutes of video.") }
    onTabChanged: if (tab === "chat") unread = 0
    function pickItem(name) { chosen = name; if (name) tab = "edit"; else if (tab === "edit") tab = "add"; stage.forceActiveFocus() }
    function nudge(x, y) { if (item) backend.place(chosen, item.x + x, item.y + y, item.w) }
    width: 1320; height: 820; minimumWidth: 1040; minimumHeight: 660
    visible: true
    title: off ? Look.tr("DSnakes Live") : Look.tr("You are live") + " · DSnakes Live"
    color: Look.window
    onClosing: close => { if ((!off || now.recording) && !leaving) { close.accepted = false; sure.open() } }
    onItemChanged: if (!item && tab === "edit") tab = "add"
    Connections {
        target: win.backend
        function onFrame() { win.frame++ }
        function onMessage(text) { note.text = Look.tr(text); fade.restart() }
        function onChanged() { if (!title.activeFocus && !title.text && win.now.title) title.text = win.now.title }
        function onChatChanged() { if (win.tab !== "chat" && win.backend.chat.length && !win.backend.chat[win.backend.chat.length - 1].mine) win.unread++ }
        function onFinished() { after.open() }
        function onRaised() { win.show(); win.raise(); win.requestActivate() }
    }
    Shortcut { sequences: [StandardKey.Undo]; enabled: !win.typing; onActivated: win.backend.undo() }
    Shortcut { sequences: [StandardKey.Delete, "Backspace"]; enabled: !win.typing && win.item !== null; onActivated: win.backend.remove(win.chosen) }
    Repeater { model: 9; delegate: Item { required property int index; Shortcut { sequence: String(index + 1); enabled: !win.typing && index < win.backend.order.length; onActivated: win.backend.scene(win.backend.order[index]) } } }

    component Head: Txt { color: Look.dim; font { pixelSize: 13; weight: Font.Medium } }
    component Small: Txt { width: parent.width; wrapMode: Text.WordWrap; color: Look.dim; font.pixelSize: 13 }
    component Slide: Column {
        id: slide
        property alias label: slideText.text
        property real from: 0
        property real to: 1
        property real value: 0
        signal moved(real value)
        width: parent.width; spacing: 2
        Head { id: slideText; visible: text !== "" }
        Slider {
            id: bar
            width: parent.width; height: 20; from: slide.from; to: slide.to; Accessible.name: slide.label
            onMoved: slide.moved(value)
            Binding on value { value: slide.value; when: !bar.pressed }
            background: Rectangle { y: 8; width: bar.width; height: 4; radius: 2; color: Look.track; Rectangle { width: bar.visualPosition * parent.width; height: 4; radius: 2; color: Look.accent } }
            handle: Rectangle { x: bar.visualPosition * (bar.width - 16); y: 2; width: 16; height: 16; radius: 8; color: Look.text; border { width: bar.activeFocus ? 3 : 0; color: Look.accent } }
        }
    }
    component Field: Rectangle {
        id: field
        property alias text: input.text
        property alias input: input
        property string hint: ""
        signal accepted
        width: parent.width; height: 40; radius: 13; color: Look.card; border { width: input.activeFocus ? 2 : 0; color: Look.accent }
        TextInput {
            id: input
            anchors { fill: parent; leftMargin: 14; rightMargin: 14 }
            verticalAlignment: Text.AlignVCenter; clip: true; color: Look.text; font.pixelSize: 15; selectByMouse: true; selectionColor: Look.accent; selectedTextColor: Look.onAccent
            onAccepted: field.accepted()
            Txt { visible: !input.text; anchors.verticalCenter: parent.verticalCenter; color: Look.dim; text: field.hint }
        }
    }
    component SwitchLine: Row {
        id: line
        property alias text: lineText.text
        property bool on: false
        signal switched(bool on)
        width: parent.width; spacing: 12
        Toggle { anchors.verticalCenter: parent.verticalCenter; checked: line.on; Accessible.name: line.text; onToggled: { line.switched(checked); checked = Qt.binding(() => line.on) } }
        Txt { id: lineText; anchors.verticalCenter: parent.verticalCenter; width: parent.width - 60; wrapMode: Text.WordWrap; font.pixelSize: 14 }
    }
    component Meter: Rectangle {
        property real level: 0
        height: 6; radius: 3; color: Look.track
        Rectangle { width: parent.width * parent.level; height: 6; radius: 3; color: parent.level > 0.97 ? win.red : parent.level > 0.86 ? "#e0a030" : Look.accent; Behavior on width { NumberAnimation { duration: 110 } } }
    }
    component Tag: Rectangle {
        property alias text: tagText.text
        width: tagText.implicitWidth + 24; height: 30; radius: 15; color: Look.hover
        Txt { id: tagText; anchors.centerIn: parent; font { pixelSize: 14; weight: Font.DemiBold } color: "white" }
    }

    // --- above: how it goes, and the big buttons
    Rectangle {
        id: top
        width: parent.width; height: 66; color: Look.side
        Row {
            anchors { left: parent.left; leftMargin: 20; verticalCenter: parent.verticalCenter } spacing: 14
            Txt { anchors.verticalCenter: parent.verticalCenter; text: Look.tr("DSnakes Live"); font { pixelSize: 20; weight: Font.DemiBold } }
            Tag { objectName: "tag"; visible: !win.off; anchors.verticalCenter: parent.verticalCenter; color: win.now.phase === "live" ? win.red : "#b26a00"
                text: win.now.phase === "live" ? Look.tr("LIVE") + "  " + win.clock(win.backend.seconds) : win.now.phase === "again" ? Look.tr("Connecting again…") : Look.tr("Connecting…") }
            Txt { objectName: "numbers"; visible: win.now.phase === "live"; anchors.verticalCenter: parent.verticalCenter; font.pixelSize: 14; text: win.now.viewers === 1 ? Look.tr("1 person is watching") : Look.tr(win.now.viewers + " people are watching") }
            Row {
                visible: win.now.phase === "live" && win.now.health !== "" && win.width > 1180; anchors.verticalCenter: parent.verticalCenter; spacing: 7
                Rectangle { width: 10; height: 10; radius: 5; anchors.verticalCenter: parent.verticalCenter; color: win.now.health === "good" ? Look.good : win.now.health === "fair" ? "#e0a030" : win.red }
                Txt { font.pixelSize: 14; color: Look.dim; text: (win.now.health === "good" ? Look.tr("Good connection") : win.now.health === "fair" ? Look.tr("Slow internet, less sharp") : Look.tr("Very slow internet")) + " · " + (win.now.kbits / 1000).toFixed(1) + " Mbit/s" }
            }
        }
        Row {
            anchors { right: parent.right; rightMargin: 20; verticalCenter: parent.verticalCenter } spacing: 8
            Choice { objectName: "break"; anchors.verticalCenter: parent.verticalCenter; visible: !win.off || win.now.away; chosen: win.now.away; text: win.now.away ? Look.tr("I'm back") : Look.tr("Take a break"); onClicked: win.backend.away(!win.now.away) }
            Choice { objectName: "clip"; anchors.verticalCenter: parent.verticalCenter; enabled: win.now.ready; chosen: win.now.replay; text: Look.tr("Clip"); onClicked: win.backend.clip(); ToolTip.visible: clipHover.hovered; ToolTip.delay: 600; ToolTip.text: Look.tr("Save the last 30 seconds as a video"); HoverHandler { id: clipHover } }
            Choice { objectName: "record"; anchors.verticalCenter: parent.verticalCenter; enabled: win.now.ready; chosen: win.now.recording; text: win.now.recording ? "■  " + win.clock(win.backend.recorded) : Look.tr("Record"); onClicked: win.backend.record() }
            Rectangle {
                id: big
                objectName: "go"
                readonly property bool can: !win.now.signedIn || !win.off || (win.now.ready && !win.now.busy)
                signal clicked
                width: Math.max(130, goText.implicitWidth + 44); height: 42; radius: 21; opacity: can ? 1 : 0.45; activeFocusOnTab: true
                color: !win.now.signedIn ? Look.accent : win.red; border { width: activeFocus ? 2 : 0; color: Look.text }
                Accessible.name: goText.text; Accessible.role: Accessible.Button
                Keys.onReturnPressed: clicked()
                onClicked: {
                    if (!can) return
                    if (!win.now.signedIn) win.backend.signIn()
                    else if (!win.off) win.backend.end()
                    else if (title.text.trim() === "") { win.tab = "stream"; title.input.forceActiveFocus(); note.text = Look.tr("First give your stream a title."); fade.restart() }
                    else if (win.backend.names.length === 0) { win.tab = "add"; note.text = Look.tr("This scene is still empty. Add something first."); fade.restart() }
                    else win.backend.go(title.text, about.value, keep.on)
                }
                Txt { id: goText; anchors.centerIn: parent; color: win.now.signedIn ? "white" : Look.onAccent; font { pixelSize: 16; weight: Font.DemiBold } text: !win.now.signedIn ? Look.tr("Sign in") : win.off ? Look.tr("Go live") : Look.tr("End the stream") }
                MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: big.clicked() }
            }
        }
    }

    // --- left: scenes
    Rectangle {
        id: left
        anchors { left: parent.left; top: top.bottom; bottom: parent.bottom }
        width: 206; color: Look.side
        Head { id: scenesHead; x: 18; y: 8; text: Look.tr("Scenes") }
        ListView {
            id: scenes
            anchors { left: parent.left; right: parent.right; top: scenesHead.bottom; bottom: under.top; margins: 12; topMargin: 8 }
            clip: true; spacing: 8; boundsBehavior: Flickable.StopAtBounds; model: win.backend.order
            ScrollBar.vertical: ScrollBar { }
            delegate: Rectangle {
                id: scene
                required property var modelData
                required property int index
                readonly property var info: win.backend.scenes[modelData] || ({name: "", parts: []})
                readonly property bool on: win.backend.current === modelData
                objectName: "scene-" + index
                width: ListView.view.width; height: 128; radius: 14; color: on ? Look.accentSoft : over.containsMouse ? Look.hover : Look.card; border { width: on || activeFocus ? 2 : 0; color: win.off ? Look.accent : on ? win.red : Look.accent }
                activeFocusOnTab: true; Accessible.role: Accessible.Button; Accessible.name: info.name; Keys.onReturnPressed: win.backend.scene(modelData)
                MouseArea { id: over; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; acceptedButtons: Qt.LeftButton | Qt.RightButton
                    onClicked: mouse => { win.chosen = ""; if (mouse.button === Qt.RightButton) { menu.which = scene.modelData; menu.popup() } else win.backend.scene(scene.modelData) } }
                Rectangle {
                    id: small
                    x: 8; y: 8; width: parent.width - 16; height: width * 9 / 16 - 6; radius: 7; clip: true; color: "#0b0f0d"
                    Repeater { model: scene.info.parts
                        delegate: Rectangle { required property var modelData; x: modelData.x * small.width; y: modelData.y * small.height; width: modelData.w * small.width; height: Math.min(1, modelData.h) * small.height; radius: modelData.round ? width / 2 : 3; color: modelData.kind === "backdrop" ? Qt.darker(win.shade, 1.7) : win.tints[modelData.kind]; border { width: 1; color: "#40000000" } } }
                }
                Txt { anchors { left: parent.left; leftMargin: 12; right: dots.left; bottom: parent.bottom; bottomMargin: 6 } elide: Text.ElideRight; maximumLineCount: 1; font { pixelSize: 13; weight: scene.on ? Font.DemiBold : Font.Normal } text: (scene.index < 9 ? (scene.index + 1) + "  " : "") + scene.info.name }
                Txt { id: dots; anchors { right: parent.right; rightMargin: 10; bottom: parent.bottom; bottomMargin: 6 } text: "⋯"; color: Look.dim; MouseArea { anchors { fill: parent; margins: -8 } cursorShape: Qt.PointingHandCursor; onClicked: { menu.which = scene.modelData; menu.popup() } } }
            }
        }
        Column {
            id: under
            anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 14 } spacing: 12
            Row { spacing: 8
                Choice { objectName: "add-scene"; text: "+  " + Look.tr("Scene"); enabled: win.backend.order.length < 12; onClicked: win.backend.addScene() }
                Choice { visible: win.backend.canUndo; text: "↶"; Accessible.name: Look.tr("Undo"); onClicked: win.backend.undo() } }
            Column { spacing: 6
                Head { text: Look.tr("Colours") }
                Row { spacing: 10
                    Repeater { model: win.themes
                        delegate: Rectangle { required property var modelData; objectName: "theme-" + modelData[0]; width: 28; height: 28; radius: 14; color: modelData[1]; border { width: win.backend.look === modelData[0] || activeFocus ? 3 : 0; color: Look.text }
                            activeFocusOnTab: true; Accessible.name: modelData[2]; Accessible.role: Accessible.Button; Keys.onReturnPressed: win.backend.theme(modelData[0])
                            MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: win.backend.theme(parent.modelData[0]) } } } } }
        }
        Menu {
            id: menu
            property string which: ""
            component Line: MenuItem { id: one; contentItem: Txt { text: one.text; opacity: one.enabled ? 1 : 0.4 } background: Rectangle { radius: 9; color: one.highlighted ? Look.hover : "transparent" } }
            padding: 6; background: Rectangle { implicitWidth: 210; radius: 14; color: Look.popup; border { width: 1; color: Look.hover } }
            Line { text: Look.tr("Change the name"); onTriggered: { renaming.which = menu.which; renamed.text = win.backend.scenes[menu.which].name; renaming.open(); renamed.input.forceActiveFocus(); renamed.input.selectAll() } }
            Line { text: Look.tr("Make a copy"); onTriggered: win.backend.copyScene(menu.which) }
            Line { text: Look.tr("Move up"); onTriggered: win.backend.moveScene(menu.which, -1) }
            Line { text: Look.tr("Move down"); onTriggered: win.backend.moveScene(menu.which, 1) }
            Line { text: Look.tr("Remove"); enabled: win.backend.order.length > 1; onTriggered: win.backend.removeScene(menu.which) }
        }
    }

    // --- the picture
    Item {
        id: middle
        anchors { left: left.right; right: panel.left; top: top.bottom; bottom: parent.bottom; margins: 18 }
        Item {
            id: room
            anchors { left: parent.left; right: parent.right; top: parent.top; bottom: tools.top; bottomMargin: 14 }
            Rectangle {
                id: stage
                readonly property real scaled: Math.min(room.width / 16, room.height / 9)
                objectName: "stage"
                anchors.centerIn: parent; width: scaled * 16; height: scaled * 9; radius: 4; color: "black"; clip: true; focus: true
                Keys.onPressed: event => {
                    const step = event.modifiers & Qt.ShiftModifier ? 0.05 : 0.005
                    const way = {[Qt.Key_Left]: [-step, 0], [Qt.Key_Right]: [step, 0], [Qt.Key_Up]: [0, -step], [Qt.Key_Down]: [0, step]}[event.key]
                    if (way && win.item) { win.nudge(way[0], way[1]); event.accepted = true } else if (event.key === Qt.Key_Escape) win.pickItem("")
                }
                Image { objectName: "preview"; anchors.fill: parent; cache: false; source: "image://frames/" + win.frame; visible: win.now.ready }
                MouseArea { anchors.fill: parent; onClicked: win.pickItem("") }
                Repeater {
                    model: win.backend.names
                    delegate: Rectangle {
                        id: box
                        required property var modelData
                        readonly property var info: win.backend.items[modelData] || ({x: 0, y: 0, w: 0, h: 0, kind: "", off: false})
                        readonly property bool on: win.chosen === modelData
                        objectName: "box-" + info.kind
                        x: info.x * stage.width; y: info.y * stage.height; width: info.w * stage.width; height: info.h * stage.height
                        color: info.off ? "#c0141a17" : "transparent"; radius: info.off ? 8 : 0
                        border { width: on ? 2 : hover.containsMouse || info.off ? 1 : 0; color: info.off && !on ? "#80ffffff" : Look.accent }
                        MouseArea {
                            id: hover
                            property point from
                            anchors.fill: parent; hoverEnabled: true; cursorShape: box.info.kind === "backdrop" ? Qt.ArrowCursor : Qt.SizeAllCursor
                            onPressed: mouse => { win.pickItem(box.modelData); from = mapToItem(stage, mouse.x, mouse.y); from.x -= box.x; from.y -= box.y }
                            onPositionChanged: mouse => {
                                if (!pressed || box.info.kind === "backdrop") return
                                const p = mapToItem(stage, mouse.x, mouse.y), i = box.info
                                let x = (p.x - from.x) / stage.width, y = (p.y - from.y) / stage.height
                                win.guideX = win.guideY = -1
                                if (!(mouse.modifiers & Qt.ShiftModifier)) {  // to the edges and the middle; Shift moves freely
                                    for (const [at, line] of [[0, 0], [0.02, 0.02], [(1 - i.w) / 2, 0.5], [0.98 - i.w, 0.98], [1 - i.w, 1]]) if (Math.abs(x - at) < 0.01) { x = at; win.guideX = line; break }
                                    for (const [at, line] of [[0, 0], [0.035, 0.035], [(1 - i.h) / 2, 0.5], [0.965 - i.h, 0.965], [1 - i.h, 1]]) if (Math.abs(y - at) < 0.016) { y = at; win.guideY = line; break }
                                }
                                win.backend.place(box.modelData, x, y, i.w)
                            }
                            onReleased: win.guideX = win.guideY = -1
                        }
                        Column {
                            anchors.centerIn: parent; spacing: 8; visible: box.info.off; width: parent.width - 16
                            Txt { width: parent.width; visible: box.height > 90; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight; color: "white"; font.pixelSize: 13; text: win.names[box.info.kind] || "" }
                            Choice { objectName: "start-" + box.info.kind; anchors.horizontalCenter: parent.horizontalCenter; strong: true; height: 32; text: box.info.kind === "screen" ? Look.tr("Choose") : Look.tr("Turn on"); onClicked: { win.chosen = box.modelData; win.backend.turnOn(box.modelData) } }
                        }
                        Rectangle {
                            objectName: "grip"
                            visible: box.on; width: 18; height: 18; radius: 9; color: Look.accent; border { width: 2; color: "white" }
                            x: Math.min(parent.width - 9, stage.width - box.x - 18); y: Math.min(parent.height - 9, stage.height - box.y - 18)
                            MouseArea { anchors { fill: parent; margins: -6 } cursorShape: Qt.SizeFDiagCursor
                                onPositionChanged: mouse => { if (pressed) win.backend.place(box.modelData, box.info.x, box.info.y, (mapToItem(stage, mouse.x, 0).x - box.x) / stage.width) } }
                        }
                    }
                }
                Rectangle { visible: win.guideX >= 0; x: win.guideX * stage.width - 1; width: 1; height: parent.height; color: Look.accent }
                Rectangle { visible: win.guideY >= 0; y: win.guideY * stage.height - 1; height: 1; width: parent.width; color: Look.accent }
                Rectangle {
                    anchors.fill: parent; visible: win.backend.fresh && win.backend.names.length === 0; color: "#f0101512"
                    Column {
                        anchors.centerIn: parent; width: Math.min(parent.width - 40, 620); spacing: 16
                        Txt { width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; color: "white"; font { pixelSize: 22; weight: Font.DemiBold } text: Look.tr("What kind of stream do you want to make?") }
                        Txt { width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; color: "#b8c4bd"; text: Look.tr("You get ready-made scenes and can change everything. Nobody sees it until you go live.") }
                        Flow {
                            anchors.horizontalCenter: parent.horizontalCenter; spacing: 10; width: Math.min(parent.width, 4 * 140)
                            Repeater { model: [["gaming", Look.tr("Gaming"), "game"], ["talk", Look.tr("Chatting"), "chat"], ["learn", Look.tr("Explaining"), "learn"], ["music", Look.tr("Music"), "music"]]
                                delegate: Rectangle { required property var modelData; objectName: "begin-" + modelData[0]; width: 130; height: 92; radius: 18; color: startArea.containsMouse ? "#2c3a33" : "#1d2822"; border { width: activeFocus ? 2 : 1; color: activeFocus ? Look.accent : "#33443b" }
                                    activeFocusOnTab: true; Accessible.name: modelData[1]; Accessible.role: Accessible.Button; Keys.onReturnPressed: win.backend.begin(modelData[0])
                                    Column { anchors.centerIn: parent; spacing: 6; Sym { anchors.horizontalCenter: parent.horizontalCenter; name: modelData[2]; size: 32; ink: "#ffffff" } Txt { anchors.horizontalCenter: parent.horizontalCenter; color: "white"; text: modelData[1] } }
                                    MouseArea { id: startArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: win.backend.begin(parent.modelData[0]) } } }
                        }
                        Choice { objectName: "begin-screen"; anchors.horizontalCenter: parent.horizontalCenter; text: Look.tr("Only my screen"); color: "#1d2822"; onClicked: win.backend.addScreen() }
                    }
                }
            }
        }
        Row {
            id: tools
            anchors { horizontalCenter: parent.horizontalCenter; bottom: mixer.top; bottomMargin: 14 } spacing: 8
            readonly property bool has: { const all = Object.values(win.backend.items); return all.some(i => i.kind === "camera") && all.some(i => i.kind === "screen" || i.kind === "picture") }
            height: 40; opacity: has ? 1 : 0.35; enabled: has
            Head { anchors.verticalCenter: parent.verticalCenter; text: Look.tr("Layout") }
            Repeater {
                // the screen, then the camera
                model: [["full", [0, 0, 1, 1], null, Look.tr("Only the screen")], ["top-left", [0, 0, 1, 1], [0.05, 0.08, 0.35, 0.38], Look.tr("Camera top left")], ["top-right", [0, 0, 1, 1], [0.6, 0.08, 0.35, 0.38], Look.tr("Camera top right")],
                        ["bottom-left", [0, 0, 1, 1], [0.05, 0.54, 0.35, 0.38], Look.tr("Camera bottom left")], ["bottom-right", [0, 0, 1, 1], [0.6, 0.54, 0.35, 0.38], Look.tr("Camera bottom right")],
                        ["side", [0.04, 0.2, 0.58, 0.6], [0.67, 0.2, 0.29, 0.6], Look.tr("Next to each other")], ["big-camera", [0.6, 0.54, 0.35, 0.38], [0, 0, 1, 1], Look.tr("Camera large")]]
                delegate: Rectangle {
                    id: layout
                    required property var modelData
                    readonly property bool cameraFirst: modelData[0] === "big-camera"
                    objectName: "layout-" + modelData[0]
                    width: 58; height: 36; radius: 9; color: layoutArea.containsMouse ? Look.press : Look.card; border { width: activeFocus ? 2 : 0; color: Look.accent }
                    activeFocusOnTab: true; Accessible.name: modelData[3]; Accessible.role: Accessible.Button; Keys.onReturnPressed: win.backend.arrange(modelData[0])
                    ToolTip.visible: layoutArea.containsMouse; ToolTip.delay: 500; ToolTip.text: modelData[3]
                    Item { id: mini; x: 7; y: 6; width: 44; height: 24
                        Repeater { model: layout.cameraFirst ? [[layout.modelData[2], win.tints.camera], [layout.modelData[1], win.tints.screen]] : [[layout.modelData[1], win.tints.screen], [layout.modelData[2], win.tints.camera]]
                            delegate: Rectangle { required property var modelData; readonly property var r: modelData[0] || [0, 0, 0, 0]; x: r[0] * mini.width; y: r[1] * mini.height; width: r[2] * mini.width; height: r[3] * mini.height; radius: 2; color: modelData[1] } } }
                    MouseArea { id: layoutArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: win.backend.arrange(layout.modelData[0]) }
                }
            }
        }
        Rectangle {
            id: mixer
            anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
            height: 92; radius: 18; color: Look.card
            Row {
                id: strips
                anchors { fill: parent; margins: 14 } spacing: 22
                Repeater {
                    model: [["mic", Look.tr("Microphone")], ["pc", Look.tr("Sound of the PC")]]
                    delegate: Row {
                        id: strip
                        required property var modelData
                        width: (strips.width - 44) * 0.38; height: parent.height; spacing: 12
                        Toggle { objectName: "sound-" + strip.modelData[0]; anchors.verticalCenter: parent.verticalCenter; checked: win.now[strip.modelData[0]]; Accessible.name: strip.modelData[1]
                            onToggled: { win.backend.sound(strip.modelData[0], checked, win.now[strip.modelData[0] + "Loud"]); checked = Qt.binding(() => win.now[strip.modelData[0]]) } }
                        Column { anchors.verticalCenter: parent.verticalCenter; width: parent.width - 60; spacing: 6
                            Item { width: parent.width; height: 18; Txt { font.pixelSize: 14; text: strip.modelData[1] } Head { anchors.right: parent.right; text: win.now[strip.modelData[0]] ? Math.round(win.now[strip.modelData[0] + "Loud"] * 100) + "%" : Look.tr("Off") } }
                            Meter { width: parent.width; level: win.now[strip.modelData[0]] ? win.backend.levels[strip.modelData[0]] || 0 : 0 }
                            Slide { label: ""; to: 1.5; value: win.now[strip.modelData[0] + "Loud"]; enabled: win.now[strip.modelData[0]]; opacity: enabled ? 1 : 0.4; onMoved: v => win.backend.sound(strip.modelData[0], true, v) } }
                    }
                }
                Column { anchors.verticalCenter: parent.verticalCenter; width: (strips.width - 44) * 0.24; spacing: 8
                    Txt { font.pixelSize: 14; text: Look.tr("What viewers hear") }
                    Meter { objectName: "heard"; width: parent.width; level: win.backend.levels.all || 0 }
                    Head { width: parent.width; elide: Text.ElideRight; text: win.backend.scenes[win.backend.current]?.hush ? Look.tr("This scene is silent") : (win.backend.levels.all || 0) > 0.97 ? Look.tr("Too loud") : " " } }
            }
        }
    }

    // --- right: add, change, chat, the stream
    Rectangle {
        id: panel
        anchors { right: parent.right; top: top.bottom; bottom: parent.bottom }
        width: 350; color: Look.side
        Row {
            id: tabs
            x: 8; y: 6
            Repeater {
                model: [["add", Look.tr("Add")], ["edit", Look.tr("Change")], ["chat", Look.tr("Chat")], ["tools", Look.tr("Extras")], ["stream", Look.tr("Stream")]]
                delegate: Item {
                    id: tabItem
                    required property var modelData
                    readonly property bool on: win.tab === modelData[0]
                    objectName: "tab-" + modelData[0]
                    enabled: modelData[0] !== "edit" || win.item !== null; opacity: enabled ? 1 : 0.4
                    width: 67; height: 40; activeFocusOnTab: true; Accessible.name: modelData[1]; Accessible.role: Accessible.PageTab
                    Keys.onReturnPressed: win.tab = modelData[0]
                    Txt { anchors.centerIn: parent; text: tabItem.modelData[1]; font.pixelSize: 14; color: tabItem.on ? Look.text : Look.dim; font.weight: tabItem.on ? Font.DemiBold : Font.Normal }
                    Rectangle { objectName: "unread"; visible: tabItem.modelData[0] === "chat" && win.unread > 0; x: parent.width - 14; y: 4; width: 9; height: 9; radius: 5; color: win.red }
                    Rectangle { visible: tabItem.on || tabItem.activeFocus; anchors { bottom: parent.bottom; horizontalCenter: parent.horizontalCenter } width: 34; height: 3; radius: 2; color: Look.accent }
                    MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: win.tab = tabItem.modelData[0] }
                }
            }
        }
        component Page: Flickable {
            property string name
            default property alias content: inside.data
            anchors { left: parent.left; right: parent.right; top: tabs.bottom; bottom: problem.visible ? problem.top : parent.bottom; margins: 18; topMargin: 14 }
            visible: win.tab === name; contentHeight: inside.height + 10; clip: true; boundsBehavior: Flickable.StopAtBounds
            ScrollBar.vertical: ScrollBar { }
            Column { id: inside; width: parent.width; spacing: 14 }
        }

        Page {
            name: "add"
            Grid {
                columns: 2; spacing: 8; width: parent.width
                Repeater {
                    model: [["screen", "cable"], ["camera", "camera"], ["picture", "wallpaper"], ["text", "text"], ["backdrop", "effects"], ["countdown", "countdown"], ["clock", "clock"], ["chat", "chat"], ["poll", "poll"], ["goal", "goal"]]
                    delegate: Rectangle {
                        id: addition
                        required property var modelData
                        objectName: "add-" + modelData[0]
                        function add() {
                            const kind = modelData[0]
                            if (kind === "picture") return pick.open()
                            if (kind === "camera") { win.backend.lookAgain(); if (win.backend.cameras.length > 1) return cameraMenu.open() }
                            const name = kind === "screen" ? win.backend.addScreen() : kind === "camera" ? win.backend.addCamera(win.backend.cameras.length ? win.backend.cameras[0].device : "") : win.backend.addCard(kind)
                            if (name && kind !== "screen") win.pickItem(name)
                        }
                        width: (parent.width - 8) / 2; height: 74; radius: 16; color: addArea.containsMouse ? Look.hover : Look.card; border { width: activeFocus ? 2 : 0; color: Look.accent }
                        activeFocusOnTab: true; Accessible.name: win.names[modelData[0]]; Accessible.role: Accessible.Button; Keys.onReturnPressed: add()
                        Column { anchors.centerIn: parent; spacing: 5; width: parent.width - 12
                            Sym { anchors.horizontalCenter: parent.horizontalCenter; name: addition.modelData[1]; size: 24 }
                            Txt { width: parent.width; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight; font.pixelSize: 13; text: win.names[addition.modelData[0]] } }
                        MouseArea { id: addArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: addition.add() }
                    }
                }
            }
            Head { visible: win.backend.elsewhere.length > 0; text: Look.tr("From your other scenes") }
            Flow { width: parent.width; spacing: 6; visible: win.backend.elsewhere.length > 0
                Repeater { model: win.backend.elsewhere; delegate: Choice { required property var modelData; height: 32; text: win.called(modelData).slice(0, 28); onClicked: { win.backend.again(modelData.name); win.pickItem(modelData.name) } } } }
            Head { visible: win.backend.names.length > 0; text: Look.tr("In this scene, the top one in front") }
            Column {
                width: parent.width; spacing: 4
                Repeater {
                    model: win.backend.names.slice().reverse()
                    delegate: Rectangle {
                        id: row
                        required property var modelData
                        readonly property var info: win.backend.items[modelData] || ({kind: ""})
                        width: parent.width; height: 40; radius: 12; color: win.chosen === modelData ? Look.accentSoft : rowArea.containsMouse ? Look.hover : Look.card
                        MouseArea { id: rowArea; anchors.fill: parent; hoverEnabled: true; onClicked: win.pickItem(row.modelData) }
                        Rectangle { x: 14; width: 10; height: 10; radius: 3; anchors.verticalCenter: parent.verticalCenter; color: win.tints[row.info.kind] || "gray" }
                        Txt { anchors { left: parent.left; leftMargin: 34; right: arrows.left; rightMargin: 6; verticalCenter: parent.verticalCenter } elide: Text.ElideRight; maximumLineCount: 1; font.pixelSize: 14; text: win.called(row.info) || "" }
                        Row { id: arrows; anchors { right: parent.right; rightMargin: 6; verticalCenter: parent.verticalCenter } spacing: 2
                            Repeater { model: [["↑", 1, Look.tr("Move forward")], ["↓", -1, Look.tr("Move back")], ["✕", 0, Look.tr("Remove")]]
                                delegate: Rectangle { required property var modelData; width: 28; height: 28; radius: 9; color: arrowArea.containsMouse ? Look.press : "transparent"; Accessible.name: modelData[2]; Accessible.role: Accessible.Button
                                    Txt { anchors.centerIn: parent; text: modelData[0]; color: Look.dim; font.pixelSize: 14 }
                                    MouseArea { id: arrowArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: parent.modelData[1] ? win.backend.lift(row.modelData, parent.modelData[1]) : win.backend.remove(row.modelData) } } } }
                    }
                }
            }
            SwitchLine { visible: win.backend.names.length > 0; text: Look.tr("No sound in this scene"); on: win.backend.scenes[win.backend.current]?.hush ?? false; onSwitched: on => win.backend.hush(on) }
        }

        Page {
            name: "edit"
            readonly property var it: win.item || ({kind: "", cut: {}})
            id: edit
            function set(key, value) { win.backend.change(win.chosen, key, value) }
            Txt { width: parent.width; elide: Text.ElideRight; maximumLineCount: 1; text: win.names[edit.it.kind] || ""; font { pixelSize: 18; weight: Font.DemiBold } }
            Column { visible: edit.it.kind === "text"; width: parent.width; spacing: 10
                Field { id: words; objectName: "say"; hint: Look.tr("Your text"); input.maximumLength: 200; onTextChanged: if (input.activeFocus) edit.set("text", text)
                    Binding on text { value: edit.it.text || ""; when: !words.input.activeFocus } }
                Flow { width: parent.width; spacing: 6; Repeater { model: [["plate", Look.tr("On a plate")], ["plain", Look.tr("With an edge")], ["neon", Look.tr("Neon")], ["banner", Look.tr("Name banner")]]
                    delegate: Choice { required property var modelData; objectName: "style-" + modelData[0]; height: 32; text: modelData[1]; chosen: edit.it.style === modelData[0]; onClicked: edit.set("style", modelData[0]) } } } }
            Column { visible: edit.it.kind === "backdrop"; width: parent.width; spacing: 10
                Field { id: words2; hint: Look.tr("Words on it, or leave it empty"); input.maximumLength: 80; onTextChanged: if (input.activeFocus) edit.set("title", text)
                    Binding on text { value: edit.it.title || ""; when: !words2.input.activeFocus } }
                SwitchLine { text: Look.tr("With the DSnakes logo"); on: edit.it.logo || false; onSwitched: on => edit.set("logo", on) }
                Small { text: Look.tr("The colours are at the bottom left.") } }
            Column { visible: edit.it.kind === "countdown"; width: parent.width; spacing: 10
                Flow { width: parent.width; spacing: 6; Repeater { model: [1, 3, 5, 10, 15, 30]; delegate: Choice { required property var modelData; height: 32; text: Look.tr(modelData + " min"); chosen: edit.it.minutes === modelData; onClicked: edit.set("minutes", modelData) } } }
                SwitchLine { text: Look.tr("Go to the next scene at 0:00"); on: edit.it.next || false; onSwitched: on => edit.set("next", on) }
                Choice { text: Look.tr("Start again"); onClicked: win.backend.restart(win.chosen) } }
            Column { visible: edit.it.kind === "poll"; width: parent.width; spacing: 8
                Field { id: asks; hint: Look.tr("Your question"); input.maximumLength: 80; onTextChanged: if (input.activeFocus) edit.set("text", text)
                    Binding on text { value: edit.it.text || ""; when: !asks.input.activeFocus } }
                Repeater { model: 4; delegate: Field { id: choiceField; required property int index; objectName: "option-" + (index + 1); hint: Look.tr("Answer " + (index + 1)); input.maximumLength: 40; onTextChanged: if (input.activeFocus) edit.set("option" + (index + 1), text)
                    Binding on text { value: edit.it["option" + (choiceField.index + 1)] || ""; when: !choiceField.input.activeFocus } } }
                Small { text: Look.tr("Viewers vote by writing the number in the chat. Everybody counts once.") }
                Choice { height: 34; text: Look.tr("Start again at zero"); onClicked: win.backend.voteAgain(win.chosen) } }
            Column { visible: edit.it.kind === "goal"; width: parent.width; spacing: 10
                Field { id: goalName; hint: Look.tr("Name of the goal"); input.maximumLength: 60; onTextChanged: if (input.activeFocus) edit.set("text", text)
                    Binding on text { value: edit.it.text || ""; when: !goalName.input.activeFocus } }
                Flow { width: parent.width; spacing: 6; Repeater { model: [["viewers", Look.tr("Viewers now")], ["messages", Look.tr("Chat messages")], ["hand", Look.tr("I count myself")]]
                    delegate: Choice { required property var modelData; height: 32; text: modelData[1]; chosen: edit.it.count === modelData[0]; onClicked: edit.set("count", modelData[0]) } } }
                Head { text: Look.tr("How many") }
                Field { id: goalNumber; objectName: "target"; input.maximumLength: 7; input.validator: IntValidator { bottom: 1; top: 1000000 } onTextChanged: if (input.activeFocus && Number(text) > 0) edit.set("target", Number(text))
                    Binding on text { value: String(edit.it.target || 1); when: !goalNumber.input.activeFocus } }
                Row { visible: edit.it.count === "hand"; spacing: 6
                    Choice { height: 34; text: "−1"; onClicked: edit.set("have", edit.it.have - 1) }
                    Txt { width: 60; height: 34; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; text: edit.it.have ?? 0 }
                    Choice { objectName: "plus"; height: 34; strong: true; text: "+1"; onClicked: edit.set("have", edit.it.have + 1) } } }
            Small { visible: edit.it.kind === "chat"; text: Look.tr("Your viewers see the newest messages in the picture. The examples are gone as soon as you go live.") }
            Column { visible: edit.it.kind === "camera"; width: parent.width; spacing: 12
                Flow { width: parent.width; spacing: 6; Repeater { model: [["circle", Look.tr("Round")], ["round", Look.tr("Soft corners")], ["square", Look.tr("Square")], ["", Look.tr("Whole picture")]]
                    delegate: Choice { required property var modelData; objectName: "shape-" + modelData[0]; height: 32; text: modelData[1]; chosen: edit.it.shape === modelData[0]; onClicked: edit.set("shape", modelData[0]) } } }
                Flow { width: parent.width; spacing: 6; visible: win.backend.cameras.length > 1; Repeater { model: win.backend.cameras; delegate: Choice { required property var modelData; height: 32; text: modelData.name; chosen: edit.it.device === modelData.device; onClicked: { edit.set("label", modelData.name); edit.set("device", modelData.device) } } } }
                SwitchLine { text: Look.tr("Like a mirror"); on: edit.it.mirror || false; onSwitched: on => edit.set("mirror", on) }
                Slide { label: Look.tr("Brightness"); from: -0.5; to: 0.5; value: edit.it.bright || 0; onMoved: v => edit.set("bright", v) }
                Slide { label: Look.tr("Contrast"); from: 0.5; to: 1.6; value: edit.it.contrast ?? 1; onMoved: v => edit.set("contrast", v) }
                Slide { label: Look.tr("Colour"); from: 0; to: 2; value: edit.it.colour ?? 1; onMoved: v => edit.set("colour", v) } }
            Slide { visible: edit.it.kind !== "backdrop"; label: Look.tr("Size"); from: 0.05; value: edit.it.w || 0; onMoved: v => win.backend.place(win.chosen, edit.it.x, edit.it.y, v) }
            Slide { visible: edit.it.kind !== "backdrop"; label: Look.tr("How visible"); from: 0.1; value: edit.it.see || 1; onMoved: v => win.backend.see(win.chosen, v) }
            Column { visible: edit.it.kind === "screen" || edit.it.kind === "camera"; width: parent.width; spacing: 8
                Head { text: Look.tr("Cut off the edges") }
                Repeater { model: [["left", Look.tr("Left")], ["right", Look.tr("Right")], ["top", Look.tr("Top")], ["bottom", Look.tr("Bottom")]]
                    delegate: Slide { required property var modelData; label: modelData[1]; to: 0.45; value: edit.it.cut ? edit.it.cut[modelData[0]] || 0 : 0; onMoved: v => edit.set(modelData[0], v) } } }
            Flow { width: parent.width; spacing: 6
                Choice { visible: edit.it.kind === "screen" || edit.it.kind === "camera"; height: 34; text: edit.it.off ? Look.tr("Turn on") : Look.tr("Turn off"); onClicked: edit.it.off ? win.backend.turnOn(win.chosen) : win.backend.turnOff(win.chosen) }
                Choice { height: 34; text: Look.tr("Move forward"); onClicked: win.backend.lift(win.chosen, 1) }
                Choice { height: 34; text: Look.tr("Move back"); onClicked: win.backend.lift(win.chosen, -1) }
                Choice { objectName: "remove"; height: 34; text: Look.tr("Remove"); onClicked: win.backend.remove(win.chosen) } }
        }

        Item {
            anchors { left: parent.left; right: parent.right; top: tabs.bottom; bottom: parent.bottom; margins: 14 }
            visible: win.tab === "chat"
            Small { anchors.centerIn: parent; width: parent.width - 30; horizontalAlignment: Text.AlignHCenter; visible: win.backend.chat.length === 0; text: win.off ? Look.tr("When you are live you read and answer your viewers here.") : win.now.chat ? Look.tr("Nobody wrote anything yet.") : Look.tr("Connecting to the chat…") }
            ListView {
                id: chat
                objectName: "chat"
                property bool follow: true
                anchors { left: parent.left; right: parent.right; top: parent.top; bottom: writing.top; bottomMargin: 10 }
                clip: true; spacing: 4; boundsBehavior: Flickable.StopAtBounds; model: win.backend.chat
                ScrollBar.vertical: ScrollBar { }
                onMovementEnded: follow = atYEnd
                onModelChanged: Qt.callLater(() => { if (follow) positionViewAtEnd() })
                delegate: Rectangle {
                    id: said
                    required property var modelData
                    width: ListView.view.width; height: lines.height + 14; radius: 11; color: saidArea.containsMouse ? Look.card : "transparent"
                    MouseArea { id: saidArea; anchors.fill: parent; hoverEnabled: true; onClicked: if (!said.modelData.mine) { mod.message = said.modelData; mod.open() } }
                    Column { id: lines; x: 8; y: 7; width: parent.width - 16; spacing: 2
                        Txt { width: parent.width; elide: Text.ElideRight; maximumLineCount: 1; color: said.modelData.mine ? Look.dim : Look.good; font { pixelSize: 13; weight: Font.DemiBold } text: said.modelData.name + (said.modelData.fresh ? "  ·  " + Look.tr("writes for the first time") : "") }
                        Txt { width: parent.width; wrapMode: Text.Wrap; font.pixelSize: 14; text: said.modelData.text } }
                }
            }
            Field { id: writing; objectName: "write"; anchors.bottom: parent.bottom; enabled: win.now.chat; opacity: enabled ? 1 : 0.5; hint: Look.tr("Say something"); input.maximumLength: 300; onAccepted: { win.backend.say(text); text = ""; chat.follow = true } }
        }

        Page {
            name: "tools"
            Head { text: Look.tr("Sounds") }
            Flow { width: parent.width; spacing: 6
                Repeater { model: win.backend.board
                    delegate: Choice { id: button; required property var modelData; required property int index; objectName: "sound-" + index; height: 34; text: modelData.name; onClicked: win.backend.play(index)
                        TapHandler { acceptedButtons: Qt.RightButton; enabled: button.modelData.own; onTapped: win.backend.tool("sounds", win.tools.sounds.filter(p => p !== button.modelData.path)) } } }
                Choice { height: 34; text: "+"; Accessible.name: Look.tr("Add a sound"); onClicked: pickSound.open() }
                Choice { height: 34; text: Look.tr("Stop"); onClicked: win.backend.hush_all() } }
            Small { text: win.now.pc ? Look.tr("Your viewers hear them too. Right-click your own sounds to remove them.") : Look.tr("Only you hear them now: turn on the sound of the PC for your viewers.") }
            Rectangle { width: parent.width; height: 1; color: Look.hover }
            Head { text: Look.tr("Pick a winner") }
            Row { spacing: 8
                Choice { objectName: "winner"; height: 34; enabled: win.now.phase === "live"; text: win.now.winner ? Look.tr("Somebody else") : Look.tr("Pick somebody from the chat"); onClicked: win.backend.winner() } }
            Txt { objectName: "won"; visible: win.now.winner !== ""; width: parent.width; elide: Text.ElideRight; text: "🎉  " + win.now.winner; font { pixelSize: 18; weight: Font.DemiBold } }
            Choice { visible: win.now.winner !== "" && win.now.chat; height: 34; text: Look.tr("Tell the chat"); onClicked: win.backend.say("🎉 " + Look.tr("The winner is") + " " + win.now.winner + "!") }
            Rectangle { width: parent.width; height: 1; color: Look.hover }
            Head { text: Look.tr("Answers by itself") }
            Small { visible: win.tools.replies.length === 0; text: Look.tr("When somebody writes this word, your answer comes by itself. For example !rules or !music.") }
            Repeater { model: win.tools.replies
                delegate: Rectangle { id: reply; required property var modelData; required property int index; width: parent.width; height: 40; radius: 12; color: Look.card
                    Txt { anchors { left: parent.left; leftMargin: 14; right: gone.left; rightMargin: 6; verticalCenter: parent.verticalCenter } elide: Text.ElideRight; maximumLineCount: 1; font.pixelSize: 14; text: reply.modelData.word + "  →  " + reply.modelData.text }
                    Txt { id: gone; anchors { right: parent.right; rightMargin: 14; verticalCenter: parent.verticalCenter } text: "✕"; color: Look.dim; Accessible.name: Look.tr("Remove"); Accessible.role: Accessible.Button
                        MouseArea { anchors { fill: parent; margins: -10 } cursorShape: Qt.PointingHandCursor; onClicked: win.backend.tool("replies", win.tools.replies.filter((r, n) => n !== reply.index)) } } } }
            Field { id: when; objectName: "word"; hint: Look.tr("Word, such as !rules"); input.maximumLength: 30 }
            Field { id: then; objectName: "answer"; hint: Look.tr("Your answer"); input.maximumLength: 300; onAccepted: addReply.clicked() }
            Choice { id: addReply; objectName: "add-answer"; height: 34; enabled: when.text.trim() !== "" && then.text.trim() !== "" && win.tools.replies.length < 12; text: Look.tr("Add")
                onClicked: { win.backend.tool("replies", [...win.tools.replies, {word: when.text, text: then.text}]); when.text = then.text = "" } }
            Rectangle { width: parent.width; height: 1; color: Look.hover }
            Head { text: Look.tr("Say this now and then") }
            Field { hint: Look.tr("For example: follow me on DSnakes!"); input.maximumLength: 300; Component.onCompleted: text = win.tools.say; onTextChanged: if (input.activeFocus) win.backend.tool("say", text) }
            Flow { width: parent.width; spacing: 6; Repeater { model: [10, 15, 30, 60]; delegate: Choice { required property var modelData; height: 32; text: Look.tr(modelData + " min"); chosen: win.tools.every === modelData; onClicked: win.backend.tool("every", modelData) } } }
            Small { text: Look.tr("Only when somebody wrote since the last time.") }
            Rectangle { width: parent.width; height: 1; color: Look.hover }
            Head { text: Look.tr("Words you don't want in your chat") }
            Field { objectName: "blocked"; hint: Look.tr("With commas in between"); input.maximumLength: 1000; Component.onCompleted: text = win.tools.blocked; onTextChanged: if (input.activeFocus) win.backend.tool("blocked", text) }
            Small { text: Look.tr("Messages with these words are removed at once.") }
        }

        Page {
            name: "stream"
            Rectangle { visible: win.off; width: parent.width; height: checks.height + 26; radius: 14; color: Look.card
                Column { id: checks; x: 14; y: 13; width: parent.width - 28; spacing: 6
                    Txt { font { pixelSize: 14; weight: Font.DemiBold } color: win.backend.hints.length ? Look.text : Look.good; text: win.backend.hints.length ? Look.tr("Before you go live") : "✓  " + Look.tr("Ready to go live") }
                    Repeater { model: win.backend.hints; delegate: Txt { required property string modelData; objectName: "hint"; width: parent.width; wrapMode: Text.WordWrap; font.pixelSize: 13; color: Look.dim; text: "•  " + Look.tr(modelData) } } } }
            Head { text: Look.tr("What is your stream about?") }
            Field { id: title; objectName: "title"; hint: Look.tr("Give it a title"); input.maximumLength: 150; Component.onCompleted: text = win.now.title; onAccepted: win.backend.describe(text, about.value) }
            Flow { id: about; property string value: win.now.kind; width: parent.width; spacing: 6
                Repeater { model: win.kinds; delegate: Choice { required property var modelData; height: 32; text: modelData[1]; chosen: about.value === modelData[0]; onClicked: about.value = modelData[0] } } }
            Choice { visible: !win.off && (title.text.trim() !== win.now.title || about.value !== win.now.kind); strong: true; text: Look.tr("Show the new title"); onClicked: win.backend.describe(title.text, about.value) }
            SwitchLine { id: keep; visible: win.now.canSave; enabled: win.off; on: win.now.save; text: Look.tr("Also keep it as a video on Social"); onSwitched: value => { on = value } }
            SwitchLine { objectName: "here"; text: Look.tr("Also keep it as a video on this PC"); on: win.now.here; onSwitched: on => win.backend.here(on) }
            Small { visible: win.now.here || win.now.recording; text: win.space(win.now.room) }
            Rectangle { width: parent.width; height: 1; color: Look.hover }
            Head { text: Look.tr("Quality") }
            Flow { width: parent.width; spacing: 6; enabled: win.off && !win.now.recording
                Repeater { model: [["480p", Look.tr("Light")], ["720p", Look.tr("Good")], ["720p60", Look.tr("Smooth")], ["1080p", Look.tr("Sharp")]]
                    delegate: Choice { required property var modelData; objectName: "quality-" + modelData[0]; height: 32; text: modelData[1]; chosen: win.now.quality === modelData[0]; onClicked: win.backend.quality(modelData[0]) } } }
            Small { text: ({"480p": Look.tr("854×480. For slow internet or a slow PC."), "720p": Look.tr("1280×720. Right for most people."), "720p60": Look.tr("1280×720 at 60 pictures a second. For fast games."), "1080p": Look.tr("1920×1080. Needs a fast PC and 6 Mbit/s upload.")})[win.now.quality] }
            Head { visible: win.backend.mics.length > 0; text: Look.tr("Which microphone") }
            Flow { width: parent.width; spacing: 6; visible: win.backend.mics.length > 0
                Repeater { model: [{device: "", name: Look.tr("The normal one")}, ...win.backend.mics]; delegate: Choice { required property var modelData; height: 32; width: Math.min(implicitWidth, 300); clip: true; text: modelData.name.slice(0, 36); chosen: win.now.micDevice === modelData.device; onClicked: win.backend.microphone(modelData.device, win.now.clean) } } }
            SwitchLine { visible: win.now.canClean; text: Look.tr("Less noise, such as a fan or keyboard"); on: win.now.clean; onSwitched: on => win.backend.microphone(win.now.micDevice, on) }
            Rectangle { width: parent.width; height: 1; color: Look.hover }
            SwitchLine { objectName: "replay"; text: Look.tr("Keep the last 30 seconds ready for a clip"); on: win.now.replay; onSwitched: on => win.backend.replay(on) }
            Choice { objectName: "moment"; visible: win.now.recording; text: Look.tr("Mark this moment"); onClicked: win.backend.moment() }
            Head { visible: win.backend.moments.length > 0; text: Look.tr("Marked moments") }
            Moments { width: parent.width }
            Flow { visible: win.now.saved !== ""; width: parent.width; spacing: 6
                Choice { height: 34; text: Look.tr("Show my last video"); onClicked: win.backend.showIt() }
                Choice { objectName: "share"; height: 34; strong: true; text: Look.tr("Share it"); onClicked: win.backend.share("") } }
            Choice { visible: !win.off; text: Look.tr("See it on Social"); onClicked: win.backend.seeIt() }
            Head { text: Look.tr("Also in the middle of a game") }
            Repeater { model: [["Win+Shift+M", Look.tr("Microphone on or off")], ["Win+Shift+B", Look.tr("Break")], ["Win+Shift+C", Look.tr("Clip")], ["Win+Shift+K", Look.tr("Mark this moment")]]
                delegate: Item { required property var modelData; width: parent.width; height: 20; Txt { font.pixelSize: 14; text: modelData[1] } Head { anchors.right: parent.right; text: modelData[0] } } }
            Small { text: Look.tr("In this window: 1 to 9 for a scene, arrows to move, Delete to remove, Ctrl+Z to undo.") }
            Choice { visible: win.off; text: Look.tr("Start with new scenes"); onClicked: again.open() }
        }
        Column {
            id: problem
            anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 18 }
            visible: win.now.problem !== "" || !win.now.signedIn; spacing: 8
            Txt { objectName: "problem"; width: parent.width; wrapMode: Text.WordWrap; font.pixelSize: 14; color: win.now.problem ? (Look.dark ? "#ffb4a8" : "#b3261e") : Look.dim; text: win.now.problem ? Look.tr(win.now.problem) : Look.tr("Sign in to your DSnakes account to go live. Recording works without it.") }
            Choice { height: 34; text: Look.tr("Try again"); onClicked: win.backend.load() }
        }
    }

    // --- messages and questions
    Rectangle {
        anchors { horizontalCenter: middle.horizontalCenter; top: top.bottom; topMargin: 26 }
        width: Math.min(note.implicitWidth + 40, middle.width - 40); height: note.height + 24; radius: 18; color: Look.popup; border { width: 1; color: Look.hover } visible: fade.running
        Txt { id: note; objectName: "note"; anchors.centerIn: parent; width: Math.min(implicitWidth, middle.width - 80); wrapMode: Text.WordWrap; horizontalAlignment: Text.AlignHCenter }
        Timer { id: fade; interval: 6000 }
    }
    component Moments: Column {
        spacing: 4
        Repeater { model: win.backend.moments
            delegate: Rectangle { id: mark; required property var modelData; required property int index; width: parent.width; height: 44; radius: 12; color: Look.card
                Txt { anchors { left: parent.left; leftMargin: 14; verticalCenter: parent.verticalCenter } font.pixelSize: 14; text: mark.modelData.time }
                Choice { objectName: "cut-" + mark.index; anchors { right: parent.right; rightMargin: 6; verticalCenter: parent.verticalCenter } height: 32; enabled: mark.modelData.film !== ""; text: Look.tr("Make a clip"); onClicked: win.backend.cut(mark.index) } } }
    }
    component Question: Popup {
        anchors.centerIn: Overlay.overlay; modal: true; padding: 24; width: 440
        background: Rectangle { radius: 20; color: Look.popup }
    }
    Question {
        id: sure
        contentItem: Column { spacing: 18
            Txt { width: parent.width; wrapMode: Text.WordWrap; text: win.off ? Look.tr("You are still recording. Stop and close?") : Look.tr("You are still live. End the stream and close?") }
            Row { anchors.right: parent.right; spacing: 10
                Choice { text: Look.tr("Go on"); onClicked: sure.close() }
                Choice { objectName: "leave"; strong: true; text: Look.tr("End and close"); onClicked: { win.leaving = true; win.backend.end(); win.close() } } } }
    }
    Question {
        id: after
        width: 480
        component Number: Column { id: figure; property string value; property string label; width: 136; spacing: 2
            Txt { text: figure.value; font { pixelSize: 26; weight: Font.DemiBold } } Txt { width: parent.width; wrapMode: Text.WordWrap; text: figure.label; color: Look.dim; font.pixelSize: 13 } }
        contentItem: Column { objectName: "after"; spacing: 18
            Txt { text: Look.tr("Your stream is over. Well done!"); font { pixelSize: 19; weight: Font.DemiBold } }
            Grid { columns: 3; spacing: 12
                Number { value: win.clock(win.backend.report.seconds || 0); label: Look.tr("live") }
                Number { value: win.backend.report.peak || 0; label: Look.tr("most viewers at once") }
                Number { value: win.backend.report.messages || 0; label: Look.tr("messages") }
                Number { value: win.backend.report.people || 0; label: Look.tr("people wrote") }
                Number { value: win.backend.report.clips || 0; label: Look.tr("clips") } }
            Moments { visible: win.backend.moments.length > 0; width: parent.width }
            Txt { visible: win.now.here; width: parent.width; wrapMode: Text.WordWrap; color: Look.dim; font.pixelSize: 14; text: win.backend.report.film ? Look.tr("The whole stream is in your Videos folder, with a list of scenes and moments for YouTube.") : Look.tr("Your video is being finished…") }
            Row { anchors.right: parent.right; spacing: 10
                Choice { visible: (win.backend.report.film || "") !== ""; text: Look.tr("Share a part"); onClicked: win.backend.share(win.backend.report.film) }
                Choice { objectName: "enough"; strong: true; text: Look.tr("Close"); onClicked: after.close() } } }
    }
    Question {
        id: again
        contentItem: Column { spacing: 18
            Txt { width: parent.width; wrapMode: Text.WordWrap; text: Look.tr("This replaces all your scenes. You can undo it until you close the window.") }
            Flow { width: parent.width; spacing: 8
                Repeater { model: [["gaming", Look.tr("Gaming")], ["talk", Look.tr("Chatting")], ["learn", Look.tr("Explaining")], ["music", Look.tr("Music")], ["empty", Look.tr("Empty")]]; delegate: Choice { required property var modelData; text: modelData[1]; onClicked: { win.chosen = ""; win.backend.begin(modelData[0]); again.close() } } }
                Choice { text: Look.tr("Cancel"); onClicked: again.close() } } }
    }
    Question {
        id: renaming
        property string which: ""
        contentItem: Column { spacing: 18
            Field { id: renamed; objectName: "rename"; hint: Look.tr("Name of the scene"); input.maximumLength: 40; onAccepted: { win.backend.nameScene(renaming.which, text); renaming.close() } }
            Row { anchors.right: parent.right; spacing: 10; Choice { text: Look.tr("Cancel"); onClicked: renaming.close() } Choice { strong: true; text: Look.tr("Save"); onClicked: renamed.accepted() } } }
    }
    Question {
        id: mod
        property var message: ({})
        contentItem: Column { spacing: 16
            Txt { width: parent.width; wrapMode: Text.Wrap; text: (mod.message.name || "") + ": " + (mod.message.text || "") }
            Flow { width: parent.width; spacing: 8
                Choice { text: Look.tr("Remove this message"); onClicked: { win.backend.moderate(mod.message.id, mod.message.uuid, 0); mod.close() } }
                Choice { text: Look.tr("No messages for 10 minutes"); onClicked: { win.backend.moderate(mod.message.id, mod.message.uuid, 10); mod.close() } }
                Choice { text: Look.tr("Cancel"); onClicked: mod.close() } } }
    }
    Question {
        id: cameraMenu
        contentItem: Column { spacing: 14
            Txt { text: Look.tr("Which camera?"); font.weight: Font.DemiBold }
            Flow { width: parent.width; spacing: 8; Repeater { model: win.backend.cameras; delegate: Choice { required property var modelData; text: modelData.name; onClicked: { win.pickItem(win.backend.addCamera(modelData.device)); cameraMenu.close() } } } } }
    }
    FileDialog { id: pickSound; title: Look.tr("Choose a sound"); nameFilters: [Look.tr("Sounds") + " (*.wav *.ogg *.oga *.mp3 *.flac)"]; onAccepted: win.backend.addSound(selectedFile) }
    FileDialog { id: pick; title: Look.tr("Choose a picture"); nameFilters: [Look.tr("Pictures") + " (*.png *.jpg *.jpeg *.webp *.gif *.svg)"]; onAccepted: win.backend.addPicture(selectedFile) }
}
