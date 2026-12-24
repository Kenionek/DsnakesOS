import QtQuick
import QtQuick.Controls.Basic

// Messages, friends and TeamSpeak, small enough to keep next to your work
ApplicationWindow {
    id: win
    required property var backend
    property string page: "chats"
    property var chat: null // the open conversation
    readonly property int waiting: backend.chats.reduce((n, c) => n + (c.unread > 0 ? 1 : 0), 0)
    width: 480; height: 680; minimumWidth: 460; minimumHeight: 460
    visible: true
    title: Look.tr("DSnakes Friends")
    color: Look.window
    Component.onCompleted: backend.load(page)
    function go(id) { page = id; chat = null; backend.close(); backend.load(id) }
    function open(c) { chat = c; backend.open(c.id); write.forceActiveFocus() }
    Shortcut { sequence: "Esc"; onActivated: win.chat ? win.go("chats") : win.close() }
    onActiveChanged: backend.watch(active)

    component Face: Rectangle {
        id: face
        property string name
        property string address
        width: 42; height: 42; radius: 21; clip: true
        color: Qt.hsla((name.length * 37 + (name.charCodeAt(0) || 0) * 13) % 360 / 360, 0.42, 0.42, 1)
        Text { anchors.centerIn: parent; text: face.name.charAt(0).toUpperCase(); color: "white"; font { pixelSize: 18; weight: Font.DemiBold } textFormat: Text.PlainText }
        Image { anchors.fill: parent; source: face.address; asynchronous: true; fillMode: Image.PreserveAspectCrop; sourceSize: Qt.size(84, 84) }
        // Makes the picture round
        Rectangle { anchors.centerIn: parent; width: 58; height: 58; radius: 29; color: "transparent"; border { width: 8; color: Look.window } visible: face.address !== "" }
    }
    component Row2: Rectangle {
        id: line
        property var person
        property string sub
        property bool strong: false
        signal clicked
        width: ListView.view ? ListView.view.width : 0; height: 64; radius: 16
        color: lineArea.containsMouse ? Look.hover : "transparent"
        Face { x: 10; anchors.verticalCenter: parent.verticalCenter; name: line.person.name; address: line.person.picture }
        Column {
            anchors { left: parent.left; right: parent.right; leftMargin: 64; rightMargin: 40; verticalCenter: parent.verticalCenter }
            Txt { width: parent.width; elide: Text.ElideRight; text: line.person.name; font.weight: line.strong ? Font.Bold : Font.Normal }
            Txt { width: parent.width; elide: Text.ElideRight; maximumLineCount: 1; visible: text !== ""; text: line.sub.replace(/\s+/g, " "); color: line.strong ? Look.text : Look.dim; font.pixelSize: 13 }
        }
        MouseArea { id: lineArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: line.clicked() }
    }

    // --- signed out
    Column {
        visible: !win.backend.signedIn
        anchors.centerIn: parent; width: parent.width - 60; spacing: 16
        Image { anchors.horizontalCenter: parent.horizontalCenter; width: 110; height: 110; mipmap: true; sourceSize: Qt.size(256, 256); source: "image://icon/dsnakes-social" }
        Txt { width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; text: Look.tr("Sign in to see your friends, messages and who is on TeamSpeak."); color: Look.dim }
        Choice { anchors.horizontalCenter: parent.horizontalCenter; strong: true; text: Look.tr("Sign in"); onClicked: win.backend.signIn() }
    }

    Item {
        anchors.fill: parent
        visible: win.backend.signedIn
        Row {
            id: tabs
            visible: !win.chat
            x: 16; y: 16; spacing: 8
            Repeater {
                model: [["chats", Look.tr("Messages") + (win.waiting ? "  " + win.waiting : "")], ["friends", Look.tr("Friends") + (win.backend.requests.length ? "  " + win.backend.requests.length : "")], ["teamspeak", Look.tr("TeamSpeak")], ["live", Look.tr("Live")]]
                Choice { required property var modelData; objectName: "tab-" + modelData[0]; text: modelData[1]; chosen: win.page === modelData[0]; onClicked: win.go(modelData[0]) }
            }
        }
        Item {
            id: header
            visible: !!win.chat
            width: parent.width; height: 66
            Choice { x: 14; anchors.verticalCenter: parent.verticalCenter; text: "‹"; width: 44; Accessible.name: Look.tr("Back"); onClicked: win.go("chats") }
            Txt { anchors { left: parent.left; leftMargin: 72; right: site.left; rightMargin: 10; verticalCenter: parent.verticalCenter } elide: Text.ElideRight; text: win.chat ? win.chat.name : ""; font { pixelSize: 17; weight: Font.DemiBold } }
            Choice { id: site; anchors { right: parent.right; rightMargin: 14; verticalCenter: parent.verticalCenter } text: Look.tr("Browser"); onClicked: win.backend.site("social") }
        }
        Txt {
            id: problem
            anchors { left: parent.left; right: parent.right; top: parent.top; topMargin: 70; margins: 20 }
            visible: text !== ""; wrapMode: Text.WordWrap; text: win.backend.problem; color: Look.dim; font.pixelSize: 13
        }

        ListView { // messages
            visible: win.page === "chats" && !win.chat
            anchors { fill: parent; topMargin: problem.visible ? problem.y + problem.height + 8 : 72; margins: 8 }
            clip: true; model: win.backend.chats; boundsBehavior: Flickable.StopAtBounds
            delegate: Row2 {
                required property var modelData
                objectName: "chat"
                person: modelData; sub: modelData.request ? Look.tr("Wants to send you a message") : modelData.last; strong: modelData.unread > 0
                onClicked: modelData.request ? win.backend.site("social") : win.open(modelData)
                Rectangle { visible: parent.modelData.unread > 0; anchors { right: parent.right; rightMargin: 14; verticalCenter: parent.verticalCenter } width: Math.max(22, count.implicitWidth + 12); height: 22; radius: 11; color: Look.accent
                    Txt { id: count; anchors.centerIn: parent; text: parent.parent.modelData.unread; font { pixelSize: 12; weight: Font.Bold } color: Look.onAccent } }
            }
            Txt { anchors.centerIn: parent; visible: parent.count === 0 && !win.backend.problem; text: win.backend.busy ? Look.tr("Loading…") : Look.tr("No messages yet"); color: Look.dim }
        }

        ListView { // one conversation, newest at the bottom
            id: talk
            visible: !!win.chat
            anchors { left: parent.left; right: parent.right; top: header.bottom; bottom: writer.top; margins: 12 }
            clip: true; spacing: 6; model: win.backend.messages
            onCountChanged: positionViewAtEnd()
            delegate: Item {
                id: said
                required property var modelData
                width: talk.width; height: bubble.height
                Rectangle {
                    id: bubble
                    anchors.right: said.modelData.mine ? parent.right : undefined
                    width: Math.min(talk.width * 0.8, words.implicitWidth + 28); height: words.height + 18; radius: 17
                    color: said.modelData.mine ? Look.accent : Look.card
                    Txt { id: words; x: 14; y: 9; width: bubble.width - 28; wrapMode: Text.Wrap; text: said.modelData.text; font { pixelSize: 14; italic: !said.modelData.plain } color: said.modelData.mine ? Look.onAccent : Look.text }
                }
            }
        }
        Rectangle {
            id: writer
            visible: !!win.chat
            anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 12 }
            height: 46; radius: 23; color: Look.card; border { width: write.activeFocus ? 2 : 0; color: Look.accent }
            TextInput {
                id: write
                objectName: "write"
                anchors { fill: parent; leftMargin: 20; rightMargin: 20 }
                verticalAlignment: Text.AlignVCenter; color: Look.text; font.pixelSize: 15; clip: true; maximumLength: 2000
                onAccepted: if (text.trim() !== "") { win.backend.send(text.trim()); text = "" }
                Txt { visible: !write.text; anchors.verticalCenter: parent.verticalCenter; text: Look.tr("Write a message"); color: Look.dim }
            }
        }

        ListView { // friends, requests on top
            visible: win.page === "friends"
            anchors { fill: parent; topMargin: 72; margins: 8 }
            clip: true; model: win.backend.friends; boundsBehavior: Flickable.StopAtBounds
            header: Column {
                width: parent ? parent.width : 0
                Repeater {
                    model: win.backend.requests
                    Rectangle {
                        id: ask
                        required property var modelData
                        width: parent.width; height: 104; radius: 16; color: Look.accentSoft
                        Face { x: 10; y: 10; name: ask.modelData.name; address: "" }
                        Txt { anchors { left: parent.left; leftMargin: 64; right: parent.right; rightMargin: 10 } y: 20; elide: Text.ElideRight; text: ask.modelData.name + Look.tr(" wants to be friends") }
                        Row { x: 64; y: 58; spacing: 8
                            Choice { objectName: "accept"; strong: true; text: Look.tr("Accept"); onClicked: win.backend.answer(ask.modelData.id, true) }
                            Choice { text: Look.tr("No thanks"); onClicked: win.backend.answer(ask.modelData.id, false) } }
                    }
                }
            }
            delegate: Row2 { required property var modelData; person: modelData; sub: modelData.status; onClicked: win.backend.profile(modelData.username) }
            Txt { anchors.centerIn: parent; visible: parent.count === 0 && !win.backend.problem; text: win.backend.busy ? Look.tr("Loading…") : Look.tr("No friends yet"); color: Look.dim }
        }

        ListView { // who is streaming
            visible: win.page === "live"
            anchors { fill: parent; topMargin: 72; margins: 8 }
            clip: true; model: win.backend.live; boundsBehavior: Flickable.StopAtBounds
            delegate: Row2 { required property var modelData; objectName: "stream"; person: modelData; sub: (modelData.viewers === 1 ? Look.tr("1 viewer") : modelData.viewers + Look.tr(" viewers")) + (modelData.title ? "  ·  " + modelData.title : ""); onClicked: win.backend.watchLive(modelData.username) }
            Txt { anchors.centerIn: parent; visible: parent.count === 0 && !win.backend.problem; text: win.backend.busy ? Look.tr("Loading…") : Look.tr("Nobody is live right now"); color: Look.dim }
        }

        Column { // TeamSpeak
            id: ts
            readonly property var s: win.backend.teamspeak
            visible: win.page === "teamspeak"
            anchors { fill: parent; margins: 20; topMargin: 78 }
            spacing: 14
            Txt { text: !ts.s ? (win.backend.problem ? "" : Look.tr("Loading…")) : !ts.s.online ? Look.tr("TeamSpeak is offline right now") : ts.s.count === 0 ? Look.tr("Nobody is online. Be the first!") : ts.s.count + (ts.s.count === 1 ? Look.tr(" person online") : Look.tr(" people online")); font { pixelSize: 20; weight: Font.DemiBold } }
            Txt { visible: !!ts.s && ts.s.online; text: ts.s ? ts.s.address + (ts.s.peak ? Look.tr("  ·  today's peak ") + ts.s.peak : "") : ""; color: Look.dim; font.pixelSize: 13 }
            Choice { objectName: "join"; visible: !!ts.s && ts.s.join !== ""; strong: true; text: Look.tr("Join"); onClicked: win.backend.join() }
            ListView {
                width: parent.width; height: ts.height - y; clip: true; spacing: 2; model: ts.s ? ts.s.people : []
                delegate: Item { id: who; required property string modelData; width: ListView.view.width; height: 48
                    Face { width: 32; height: 32; anchors.verticalCenter: parent.verticalCenter; name: who.modelData; address: "" }
                    Txt { anchors { left: parent.left; leftMargin: 46; right: parent.right; verticalCenter: parent.verticalCenter } elide: Text.ElideRight; text: who.modelData } }
            }
        }
    }
    Ask { id: note; objectName: "note" }
    Connections { target: win.backend; function onMessage(text) { note.show(Look.tr("DSnakes Friends"), text, null) } }
}
