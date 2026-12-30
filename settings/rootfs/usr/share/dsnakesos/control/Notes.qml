import QtQuick
import QtQuick.Controls.Basic

ApplicationWindow {
    id: win
    required property var backend
    property string first: ""
    property string chosen: ""       // the file of the note on the right; empty for a new one
    property bool ticking: false     // a list to tick off, instead of text to write
    property string wanted: ""
    readonly property var note: backend.notes.find(n => n.name === chosen) || null
    readonly property var shown: { const w = wanted.toLowerCase().split(/\s+/).filter(x => x); return backend.notes.filter(n => w.every(x => n.text.toLowerCase().includes(x))) }
    readonly property var paint: ({ "": "transparent", green: "#4caf50", yellow: "#e8b93f", red: "#ef5a6f", blue: "#3d9be9", purple: "#b06af0" })
    readonly property var called: ({ "": "No colour", green: "Green", yellow: "Yellow", red: "Red", blue: "Blue", purple: "Purple" })
    readonly property var lines: ticking ? pad.text.split("\n") : []
    width: 900; height: 620; minimumWidth: 720; minimumHeight: 440
    visible: true
    title: Look.tr("DSnakes Notes")
    color: Look.window

    function two(n) { return String(n).padStart(2, "0") }
    function when(ms) {
        const d = new Date(ms), now = new Date(), day = x => new Date(x.getFullYear(), x.getMonth(), x.getDate()).getTime()
        const away = Math.round((day(d) - day(now)) / 86400000), clock = two(d.getHours()) + ":" + two(d.getMinutes())
        return away === 0 ? clock : away === 1 ? Look.tr("Tomorrow") + " " + clock : two(d.getDate()) + "/" + two(d.getMonth() + 1) + (d.getFullYear() === now.getFullYear() ? "" : "/" + d.getFullYear()) + (away > 0 ? " " + clock : "")
    }
    function keep() { saver.stop(); if (chosen || pad.text.trim()) chosen = backend.save(chosen, pad.text) }
    function show(name) { keep(); load(name) }
    function load(name) {
        const n = backend.notes.find(x => x.name === name)
        chosen = n ? name : ""
        pad.quiet = true; pad.text = n ? n.text : ""; pad.quiet = false
        ticking = n ? n.boxes > 0 : false
        if (!ticking) pad.forceActiveFocus()
    }
    function setLine(i, line) { const all = pad.text.split("\n"); if (line === null) all.splice(i, 1); else all[i] = line; pad.text = all.join("\n") }
    function tick(i) { const l = lines[i]; setLine(i, /^\s*- \[[xX]\] /.test(l) ? l.replace(/\[[xX]\]/, "[ ]") : l.replace("[ ]", "[x]")) }
    function makeList() {
        // The first line stays the title; every other line gets a box
        const all = pad.text.split("\n")
        const from = all.length > 1 ? 1 : 0
        pad.text = all.map((l, i) => i < from || !l.trim() || /^\s*- \[[ xX]\] /.test(l) ? l : "- [ ] " + l.replace(/^\s*[-*]\s+/, "").trim()).join("\n")
        ticking = true
    }
    Component.onCompleted: { if (first === "new") show(""); else if (first && backend.notes.some(n => n.name === first)) show(first); else if (backend.notes.length) show(backend.notes[0].name); else pad.forceActiveFocus() }
    onClosing: keep()
    onActiveChanged: if (active) { backend.refresh(); if (note && !saver.running && pad.text !== note.text) load(chosen) } else keep()
    Shortcut { sequence: "Esc"; onActivated: win.close() }
    Shortcut { sequences: ["Ctrl+N"]; onActivated: win.show("") }
    Shortcut { sequences: ["Ctrl+F"]; onActivated: find.forceActiveFocus() }
    Timer { id: saver; interval: 700; onTriggered: win.keep() }
    Connections {
        target: win.backend
        function onMessage(text) { ask.show(Look.tr("DSnakes Notes"), Look.tr(text), null) }
        function onAsked(what) { if (what === "new") win.show(""); else if (what) win.show(what); win.front() }
    }
    function front() { visible = true; raise(); requestActivate() }

    component Small: Rectangle {
        id: small
        property string icon
        property string tip
        property bool on: false
        signal clicked
        width: 38; height: 38; radius: 12
        opacity: enabled ? 1 : 0.4
        color: on ? Look.accentSoft : area.containsMouse ? Look.hover : "transparent"
        activeFocusOnTab: true
        border { width: activeFocus ? 2 : 0; color: Look.accent }
        Accessible.role: Accessible.Button; Accessible.name: tip
        Keys.onReturnPressed: clicked()
        Keys.onSpacePressed: clicked()
        Sym { anchors.centerIn: parent; name: small.icon; ink: small.on ? Look.accent : Look.text }
        MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: small.clicked() }
        ToolTip.visible: area.containsMouse; ToolTip.delay: 500; ToolTip.text: tip
    }

    // --- All notes
    Rectangle {
        width: 290; height: parent.height; color: Look.side
        Rectangle {
            x: 14; y: 16; width: 214; height: 38; radius: 19; color: Look.card; border { width: find.activeFocus ? 2 : 0; color: Look.accent }
            Sym { x: 13; anchors.verticalCenter: parent.verticalCenter; size: 16; name: "search"; ink: Look.dim }
            TextInput {
                id: find
                objectName: "find"
                anchors { fill: parent; leftMargin: 38; rightMargin: 14 }
                verticalAlignment: TextInput.AlignVCenter; clip: true; color: Look.text; font.pixelSize: 14; selectByMouse: true; selectionColor: Look.accent
                onTextChanged: win.wanted = text
                Txt { anchors.verticalCenter: parent.verticalCenter; visible: !find.text; text: Look.tr("Search your notes"); color: Look.dim; font.pixelSize: 14 }
            }
        }
        Small { objectName: "new"; x: 238; y: 16; icon: "plus"; tip: Look.tr("New note"); onClicked: win.show("") }
        ListView {
            id: list
            objectName: "list"
            anchors { fill: parent; margins: 12; topMargin: 68; bottomMargin: 54 }
            clip: true; spacing: 6; boundsBehavior: Flickable.StopAtBounds
            ScrollBar.vertical: ScrollBar { }
            model: win.shown
            delegate: Rectangle {
                id: row
                required property var modelData
                readonly property bool on: modelData.name === win.chosen
                signal clicked
                onClicked: win.show(modelData.name)
                objectName: "note-" + modelData.title
                width: ListView.view.width; height: 68; radius: 14
                color: on ? Look.hover : over.containsMouse ? Look.card : "transparent"
                activeFocusOnTab: true
                border { width: activeFocus ? 2 : 0; color: Look.accent }
                Accessible.role: Accessible.Button; Accessible.name: modelData.title
                Keys.onReturnPressed: clicked()
                Rectangle { x: 8; width: 4; height: 40; radius: 2; anchors.verticalCenter: parent.verticalCenter; color: win.paint[row.modelData.colour] }
                Column {
                    anchors { left: parent.left; right: parent.right; leftMargin: 22; rightMargin: 14; verticalCenter: parent.verticalCenter }
                    spacing: 4
                    Item {
                        width: parent.width; height: name.height
                        Txt { id: name; width: parent.width - signs.width - 8; elide: Text.ElideRight; text: row.modelData.title || Look.tr("Empty note"); font.weight: Font.DemiBold }
                        Row {
                            id: signs
                            anchors { right: parent.right; verticalCenter: parent.verticalCenter } spacing: 6
                            Sym { visible: row.modelData.remind > 0; size: 14; name: "bell"; ink: Look.dim }
                            Sym { visible: row.modelData.pinned; size: 14; name: "pin"; ink: Look.dim }
                        }
                    }
                    Txt { width: parent.width; elide: Text.ElideRight; color: Look.dim; font.pixelSize: 13; text: win.when(row.modelData.changed) + "  ·  " + (row.modelData.boxes ? Look.tr(row.modelData.done + " of " + row.modelData.boxes + " done") : row.modelData.rest || Look.tr("Nothing more")) }
                }
                MouseArea { id: over; anchors.fill: parent; hoverEnabled: true; onClicked: row.clicked() }
            }
            Txt { anchors.centerIn: parent; width: parent.width - 40; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; visible: list.count === 0; color: Look.dim; text: win.wanted ? Look.tr("No note has these words.") : Look.tr("Your notes come here.") }
        }
        Small { objectName: "folder"; anchors { left: parent.left; bottom: parent.bottom; margins: 12 } icon: "folder"; tip: Look.tr("Open the folder with your notes"); onClicked: win.backend.openFolder() }
        Txt { anchors { left: parent.left; leftMargin: 58; bottom: parent.bottom; bottomMargin: 23 } color: Look.dim; font.pixelSize: 12; text: Look.tr("Quick note: Win+Shift+N") }
    }

    // --- The note
    Item {
        anchors { fill: parent; leftMargin: 290 }
        Rectangle { width: parent.width; height: 4; visible: win.note !== null; color: win.note ? win.paint[win.note.colour] : "transparent" }
        Row {
            id: tools
            x: 18; y: 16; spacing: 4
            enabled: win.chosen !== ""
            Small { objectName: "pin"; icon: "pin"; on: win.note !== null && win.note.pinned; tip: Look.tr("Keep at the top"); onClicked: win.backend.pin(win.chosen, !on) }
            Small { objectName: "desktop"; icon: "pc"; on: win.note !== null && win.note.desktop; tip: Look.tr("Show on the desktop, in the DSnakes widget"); onClicked: win.backend.desktop(win.chosen, !on) }
            Small { objectName: "bell"; icon: "bell"; on: win.note !== null && win.note.remind > 0; tip: Look.tr("Remind me"); onClicked: { win.keep(); bells.open() } }
            Small { objectName: "tick"; icon: "list"; on: win.ticking; tip: win.ticking ? Look.tr("Write") : Look.tr("Make it a list to tick off"); onClicked: if (win.ticking) { win.ticking = false; pad.forceActiveFocus() } else win.makeList() }
            Item { width: 10; height: 1 }
            Repeater {
                model: ["", "green", "yellow", "red", "blue", "purple"]
                Rectangle {
                    id: dot
                    required property string modelData
                    signal clicked
                    onClicked: win.backend.colour(win.chosen, modelData)
                    objectName: "colour-" + modelData
                    width: 24; height: 24; radius: 12; anchors.verticalCenter: parent.verticalCenter
                    color: modelData ? win.paint[modelData] : Look.track
                    border { width: (win.note && win.note.colour === modelData) || activeFocus ? 3 : 0; color: Look.text }
                    activeFocusOnTab: true
                    Accessible.role: Accessible.Button; Accessible.name: Look.tr(win.called[modelData])
                    Keys.onReturnPressed: clicked()
                    MouseArea { anchors { fill: parent; margins: -4 } cursorShape: Qt.PointingHandCursor; onClicked: dot.clicked() }
                }
            }
        }
        Small {
            objectName: "trash"
            anchors { right: parent.right; rightMargin: 18; top: tools.top }
            enabled: win.chosen !== ""; icon: "trash"; tip: Look.tr("Move to the trash")
            onClicked: { const gone = win.chosen; win.keep(); win.chosen = ""; pad.quiet = true; pad.text = ""; pad.quiet = false; win.ticking = false; win.backend.trash(gone); if (win.backend.notes.length) win.show(win.backend.notes[0].name) }
        }
        ScrollView {
            anchors { fill: parent; leftMargin: 14; rightMargin: 8; topMargin: 64; bottomMargin: 40 }
            visible: !win.ticking
            TextArea {
                id: pad
                objectName: "pad"
                property bool quiet: false
                wrapMode: TextArea.Wrap; textFormat: TextEdit.PlainText; color: Look.text; selectionColor: Look.accent; selectByMouse: true
                font.pixelSize: 16; background: null; placeholderText: Look.tr("Write something…"); placeholderTextColor: Look.dim
                onTextChanged: if (!quiet) saver.restart()
            }
        }
        ListView {
            id: boxes
            objectName: "boxes"
            visible: win.ticking
            anchors { fill: parent; leftMargin: 20; rightMargin: 14; topMargin: 64; bottomMargin: 96 }
            clip: true; spacing: 2; boundsBehavior: Flickable.StopAtBounds
            ScrollBar.vertical: ScrollBar { }
            model: win.lines.length
            delegate: Item {
                id: entry
                required property int index
                readonly property string line: win.lines[index] || ""
                readonly property bool box: /^\s*- \[[ xX]\] /.test(line)
                readonly property bool ticked: /^\s*- \[[xX]\] /.test(line)
                signal clicked
                onClicked: if (box) win.tick(index)
                objectName: "line-" + index
                width: ListView.view.width; height: line.trim() ? Math.max(40, words.height + 16) : 14
                activeFocusOnTab: box
                Accessible.role: box ? Accessible.CheckBox : Accessible.StaticText; Accessible.name: words.text; Accessible.checked: ticked
                Keys.onSpacePressed: clicked()
                Rectangle { anchors.fill: parent; radius: 12; color: touch.containsMouse ? Look.card : "transparent"; border { width: entry.activeFocus ? 2 : 0; color: Look.accent } visible: entry.box }
                MouseArea { id: touch; anchors.fill: parent; enabled: entry.box; hoverEnabled: true; onClicked: entry.clicked() }
                Rectangle {
                    visible: entry.box
                    x: 8; width: 22; height: 22; radius: 7; anchors.verticalCenter: parent.verticalCenter
                    color: entry.ticked ? Look.accent : "transparent"; border { width: entry.ticked ? 0 : 2; color: Look.dim }
                    Txt { anchors.centerIn: parent; visible: entry.ticked; text: "✓"; color: Look.onAccent; font { pixelSize: 14; weight: Font.Bold } }
                }
                Txt {
                    id: words
                    x: entry.box ? 42 : 6; width: parent.width - x - 48; anchors.verticalCenter: parent.verticalCenter; wrapMode: Text.Wrap
                    text: entry.line.replace(/^\s*(- \[[ xX]\]|#+)\s+/, "")
                    color: entry.ticked ? Look.dim : Look.text
                    font { pixelSize: entry.index === 0 && !entry.box ? 20 : 16; weight: entry.index === 0 && !entry.box ? Font.DemiBold : Font.Normal; strikeout: entry.ticked }
                }
                Small { visible: entry.box && (touch.containsMouse || entry.activeFocus); width: 32; height: 32; anchors { right: parent.right; rightMargin: 8; verticalCenter: parent.verticalCenter } icon: "trash"; tip: Look.tr("Remove"); onClicked: win.setLine(entry.index, null) }
            }
        }
        Rectangle {
            visible: win.ticking
            anchors { left: parent.left; right: parent.right; bottom: parent.bottom; leftMargin: 20; rightMargin: 20; bottomMargin: 46 }
            height: 42; radius: 14; color: Look.card; border { width: extra.activeFocus ? 2 : 0; color: Look.accent }
            TextInput {
                id: extra
                objectName: "extra"
                anchors { fill: parent; leftMargin: 16; rightMargin: 16 }
                verticalAlignment: TextInput.AlignVCenter; clip: true; color: Look.text; font.pixelSize: 15; selectByMouse: true; selectionColor: Look.accent
                onAccepted: if (text.trim()) { pad.text = pad.text.replace(/\n+$/, "") + (pad.text.trim() ? "\n" : "") + "- [ ] " + text.trim(); text = ""; boxes.positionViewAtEnd() }
                Txt { anchors.verticalCenter: parent.verticalCenter; visible: !extra.text; text: Look.tr("Add something and press Enter"); color: Look.dim }
            }
        }
        Txt {
            objectName: "state"
            anchors { left: parent.left; leftMargin: 24; bottom: parent.bottom; bottomMargin: 14 }
            color: Look.dim; font.pixelSize: 13
            text: !win.note ? "" : win.note.remind > 0 ? Look.tr("Reminder:") + " " + win.when(win.note.remind) : win.note.boxes ? Look.tr(win.note.done + " of " + win.note.boxes + " done") : Look.tr("Saved")
        }
    }

    Popup {
        id: bells
        objectName: "bells"
        property int day: 0
        property bool wrong: false
        readonly property var days: [["Today", 0], ["Tomorrow", 1], ["In a week", 7]]
        anchors.centerIn: Overlay.overlay; width: 440; padding: 26; modal: true; focus: true
        onAboutToShow: { const d = new Date(Date.now() + 3600000); wrong = false; day = d.getDate() === new Date().getDate() ? 0 : 1; clock.text = win.two(d.getHours()) + ":" + win.two(d.getMinutes()) }
        background: Rectangle { radius: 22; color: Look.popup; border { color: Look.hover; width: 1 } }
        Overlay.modal: Rectangle { color: "#99000000" }
        function set() { if (win.backend.remind(win.chosen, day, clock.text)) close(); else wrong = true }
        contentItem: Column {
            spacing: 16
            Txt { text: Look.tr("Remind me"); font { pixelSize: 19; weight: Font.DemiBold } }
            Row { spacing: 8; Repeater { model: bells.days; Choice { required property var modelData; objectName: "day-" + modelData[1]; text: Look.tr(modelData[0]); chosen: bells.day === modelData[1]; onClicked: bells.day = modelData[1] } } }
            Row {
                spacing: 12
                Txt { anchors.verticalCenter: parent.verticalCenter; text: Look.tr("At") }
                Rectangle {
                    width: 96; height: 42; radius: 14; color: Look.card; border { width: clock.activeFocus ? 2 : 0; color: Look.accent }
                    TextInput { id: clock; objectName: "clock"; anchors.fill: parent; horizontalAlignment: TextInput.AlignHCenter; verticalAlignment: TextInput.AlignVCenter; color: Look.text; font { pixelSize: 20; features: { "tnum": 1 } } maximumLength: 5; selectByMouse: true; selectionColor: Look.accent; onAccepted: bells.set(); onTextEdited: bells.wrong = false }
                }
                Txt { anchors.verticalCenter: parent.verticalCenter; visible: bells.wrong; color: "#ef8a3d"; font.pixelSize: 13; text: Look.tr("Choose a later time, like 18:30") }
            }
            Txt { width: parent.width; wrapMode: Text.WordWrap; color: Look.dim; font.pixelSize: 13; text: Look.tr("If the PC is off then, you get the reminder when you sign in.") }
            Row {
                anchors.right: parent.right; spacing: 10
                Choice { objectName: "forget"; visible: win.note !== null && win.note.remind > 0; text: Look.tr("No reminder"); onClicked: { win.backend.forget(win.chosen); bells.close() } }
                Choice { objectName: "set"; strong: true; text: Look.tr("Remind me"); onClicked: bells.set() }
            }
        }
    }
    Ask { id: ask; objectName: "ask" }
}
