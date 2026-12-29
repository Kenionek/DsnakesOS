import QtQuick

// The Start menu itself. Laid out like Windows 11's, so people find their way.
// Plain QtQuick: everything from Plasma comes in through properties, which
// also lets tests show it without Plasma.
FocusScope {
    id: start
    property var pinned: null
    property var allApps: null
    property var results: null
    property var power: null
    property var today: null
    property Component icon: null
    property string userName: ""
    property url userPicture
    property var profile: ({}) // name, level, xp and picture of the DSnakes account
    readonly property bool member: profile.name !== undefined && profile.name !== ""
    function number(n) { return String(n).replace(/\B(?=(\d{3})+$)/g, "\u202f") }
    property alias language: texts.language
    readonly property var t: texts.t
    readonly property alias query: input.text
    property string page: "home" // home, apps; typing always shows results
    readonly property string shown: input.text.trim() !== "" ? "search" : page
    signal done
    signal launch(string id)

    property bool dark: true
    function veil(a) { return dark ? Qt.rgba(1, 1, 1, a) : Qt.rgba(0, 0.08, 0.03, a) }
    readonly property color ink: dark ? "#ecefed" : "#12160f"
    readonly property color soft: dark ? "#a0a8a3" : "#565f56"
    property color accent: "#4caf50"
    readonly property color hover: veil(0.08)

    function reset() { input.text = ""; page = "home"; powerMenu.visible = false; itemMenu.visible = false; list.currentIndex = 0; list.positionViewAtBeginning(); input.forceActiveFocus() }
    function run(model, row) { if (model && row >= 0 && model.trigger(row, "", null) !== false) done() }
    function openWeb(url) { Qt.openUrlExternally(url); done() }
    function closeMenus() { powerMenu.visible = false; itemMenu.visible = false }

    Texts { id: texts }
    implicitWidth: 660
    implicitHeight: 740
    Keys.onEscapePressed: {
        if (powerMenu.visible || itemMenu.visible) closeMenus()
        else if (input.text !== "") input.text = ""
        else if (page !== "home") page = "home"
        else done()
    }

    component Glyph: Loader {
        property var name
        sourceComponent: start.icon
        onLoaded: item.name = Qt.binding(() => name)
    }
    component Label: Text { color: start.ink; font.pixelSize: 14; textFormat: Text.PlainText; elide: Text.ElideRight }
    component Pill: Rectangle {
        property alias text: pillText.text
        signal clicked
        width: pillText.implicitWidth + 26; height: 30; radius: 15
        color: pillArea.containsMouse ? start.veil(0.14) : start.veil(0.08)
        Label { id: pillText; anchors.centerIn: parent; font.pixelSize: 13 }
        MouseArea { id: pillArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: parent.clicked() }
    }
    component BarButton: Rectangle {
        property string glyph
        property string label
        signal clicked
        width: 40; height: 40; radius: 12
        color: barArea.containsMouse ? start.hover : "transparent"
        Accessible.name: label; Accessible.role: Accessible.Button
        Glyph { anchors.centerIn: parent; width: 22; height: 22; name: parent.glyph }
        Rectangle {
            visible: barArea.containsMouse && !powerMenu.visible
            anchors { bottom: parent.top; bottomMargin: 6; horizontalCenter: parent.horizontalCenter }
            width: tip.implicitWidth + 18; height: 26; radius: 8; color: (start.dark ? "#2a312d" : "#ffffff")
            Label { id: tip; anchors.centerIn: parent; font.pixelSize: 12; text: parent.parent.label }
        }
        MouseArea { id: barArea; anchors.fill: parent; hoverEnabled: true; onClicked: parent.clicked() }
    }

    // --- search box
    Rectangle {
        id: searchBox
        anchors { top: parent.top; left: parent.left; right: parent.right; margins: 20 }
        height: 44; radius: 22; color: start.veil(0.07)
        border { width: input.activeFocus ? 2 : 1; color: input.activeFocus ? start.accent : start.veil(0.12) }
        Glyph { id: glass; x: 15; anchors.verticalCenter: parent.verticalCenter; width: 18; height: 18; name: "search" }
        TextInput {
            id: input
            objectName: "searchInput"
            anchors { left: glass.right; right: parent.right; leftMargin: 11; rightMargin: 18; verticalCenter: parent.verticalCenter }
            focus: true; color: start.ink; font.pixelSize: 15; clip: true
            selectByMouse: true; selectionColor: start.accent
            Label { visible: input.text === ""; text: start.t.search; color: start.soft; font.pixelSize: 15 }
            onTextChanged: { list.currentIndex = 0; start.closeMenus() }
            Keys.onDownPressed: {
                if (start.shown === "home") { grid.forceActiveFocus(); grid.currentIndex = 0 }
                else if (start.shown === "search") list.incrementCurrentIndex()
                else list.forceActiveFocus()
            }
            Keys.onUpPressed: if (start.shown === "search") list.decrementCurrentIndex()
            Keys.onReturnPressed: if (start.shown !== "home") start.run(list.model, Math.max(0, list.currentIndex))
            Keys.onEnterPressed: if (start.shown !== "home") start.run(list.model, Math.max(0, list.currentIndex))
        }
    }

    // --- pinned apps and DSnakes
    Item {
        id: home
        visible: start.shown === "home"
        anchors { top: searchBox.bottom; bottom: bar.top; left: parent.left; right: parent.right; topMargin: 18 }
        Label { x: 32; height: 30; verticalAlignment: Text.AlignVCenter; text: start.t.pinned; font { pixelSize: 15; weight: Font.DemiBold } }
        Pill { anchors { right: parent.right; rightMargin: 28 } text: start.t.apps + "  ›"; onClicked: { start.page = "apps"; list.positionViewAtBeginning(); input.forceActiveFocus() } }
        GridView {
            id: grid
            objectName: "pinnedGrid"
            anchors { top: parent.top; topMargin: 40; left: parent.left; right: parent.right; leftMargin: 20; rightMargin: 20 }
            height: cellHeight * 3
            cellWidth: width / 6; cellHeight: 98
            clip: true; model: start.pinned; currentIndex: -1; boundsBehavior: Flickable.StopAtBounds
            keyNavigationEnabled: true
            Keys.onReturnPressed: start.run(model, currentIndex)
            Keys.onUpPressed: event => { if (currentIndex < 6) { currentIndex = -1; input.forceActiveFocus() } else event.accepted = false }
            delegate: Rectangle {
                id: tile
                required property int index
                required property var model
                width: grid.cellWidth; height: grid.cellHeight - 2; radius: 14
                color: tileArea.containsMouse || (grid.activeFocus && grid.currentIndex === index) ? start.hover : "transparent"
                Glyph { id: tileIcon; anchors { top: parent.top; topMargin: 12; horizontalCenter: parent.horizontalCenter } width: 42; height: 42; name: tile.model.decoration }
                Label {
                    anchors { top: tileIcon.bottom; topMargin: 6; left: parent.left; right: parent.right; leftMargin: 4; rightMargin: 4 }
                    text: tile.model.display || ""; font.pixelSize: 12; horizontalAlignment: Text.AlignHCenter
                    wrapMode: Text.Wrap; maximumLineCount: 2; lineHeight: 0.95
                }
                MouseArea {
                    id: tileArea; anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.LeftButton | Qt.RightButton
                    onClicked: mouse => {
                        if (mouse.button === Qt.RightButton) itemMenu.show(tile, mouse, grid.model, tile.index, tile.model)
                        else start.run(grid.model, tile.index)
                    }
                }
            }
        }
        Label { id: todayTitle; visible: cards.visible; anchors { top: grid.bottom; topMargin: 12 } x: 32; text: start.t.today; font { pixelSize: 15; weight: Font.DemiBold } }
        Column {
            id: cards
            visible: start.today !== null
            anchors { top: todayTitle.bottom; topMargin: 10; left: parent.left; right: parent.right; leftMargin: 24; rightMargin: 24 }
            spacing: 2
            Repeater {
                model: {
                    var out = []
                    if (!start.today) return out
                    var g = start.today.game
                    if (g) out.push({ icon: "dsnakes-game-" + g.id, title: g.name, sub: start.t.game, url: "https://games.dsnakes.com/" + g.id + ".html" })
                    start.today.stories.slice(0, 3 - out.length).forEach(function (s) {
                        out.push({ icon: "dsnakes-news", title: s.title, sub: "DSnakes News", url: "https://news.dsnakes.com/story.html?id=" + s.id + "&lang=" + start.today.siteLanguage })
                    })
                    // Offline, or nothing new: still a way in
                    if (!out.length) out = [
                        { icon: "dsnakes-games", title: "DSnakes Games", sub: "games.dsnakes.com", url: "https://games.dsnakes.com/" },
                        { icon: "dsnakes-social", title: "DSnakes Social", sub: "social.dsnakes.com", url: "https://social.dsnakes.com/" },
                        { icon: "dsnakes-news", title: "DSnakes News", sub: "news.dsnakes.com", url: "https://news.dsnakes.com/" }]
                    return out
                }
                Rectangle {
                    id: card
                    required property var modelData
                    width: cards.width; height: 54; radius: 14
                    color: cardArea.containsMouse ? start.hover : "transparent"
                    Glyph { id: cardIcon; x: 10; anchors.verticalCenter: parent.verticalCenter; width: 34; height: 34; name: card.modelData.icon }
                    Column {
                        anchors { left: cardIcon.right; right: parent.right; leftMargin: 12; rightMargin: 12; verticalCenter: parent.verticalCenter }
                        spacing: 1
                        Label { width: parent.width; text: card.modelData.title }
                        Label { width: parent.width; text: card.modelData.sub; color: start.soft; font.pixelSize: 12 }
                    }
                    MouseArea { id: cardArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: start.openWeb(card.modelData.url) }
                }
            }
        }
    }

    // --- all apps, and search results
    Item {
        visible: start.shown !== "home"
        anchors { top: searchBox.bottom; bottom: bar.top; left: parent.left; right: parent.right; topMargin: 18 }
        Label { visible: start.shown === "apps"; x: 32; height: 30; verticalAlignment: Text.AlignVCenter; text: start.t.apps; font { pixelSize: 15; weight: Font.DemiBold } }
        Pill { visible: start.shown === "apps"; anchors { right: parent.right; rightMargin: 28 } text: "‹  " + start.t.back; onClicked: { start.page = "home"; input.forceActiveFocus() } }
        Label { visible: start.shown === "search" && list.count === 0; anchors.horizontalCenter: parent.horizontalCenter; y: 60; text: start.t.none; color: start.soft }
        ListView {
            id: list
            objectName: "appList"
            anchors { fill: parent; topMargin: start.shown === "apps" ? 40 : 0; leftMargin: 20; rightMargin: 20 }
            clip: true; spacing: 1; boundsBehavior: Flickable.StopAtBounds
            model: start.shown === "search" ? start.results : start.shown === "apps" ? start.allApps : null
            highlightMoveDuration: 0
            Keys.onReturnPressed: start.run(model, currentIndex)
            // Letters keep going to the search box
            Keys.onPressed: event => { if (event.text.trim() !== "") { input.forceActiveFocus(); input.text += event.text; event.accepted = true } }
            section.property: start.shown === "search" ? "group" : ""
            section.delegate: Label { required property string section; text: section; color: start.soft; font { pixelSize: 12; weight: Font.DemiBold } height: 30; leftPadding: 12; verticalAlignment: Text.AlignVCenter }
            delegate: Rectangle {
                id: row
                required property int index
                required property var model
                readonly property string note: start.shown === "search" ? (model.description || "") : ""
                width: list.width; height: 48; radius: 12
                color: rowArea.containsMouse || (list.currentIndex === index && (start.shown === "search" || list.activeFocus)) ? start.hover : "transparent"
                Glyph { id: rowIcon; x: 12; anchors.verticalCenter: parent.verticalCenter; width: 30; height: 30; name: row.model.decoration }
                Column {
                    anchors { left: rowIcon.right; right: parent.right; leftMargin: 14; rightMargin: 12; verticalCenter: parent.verticalCenter }
                    Label { width: parent.width; text: row.model.display || "" }
                    Label { visible: row.note !== ""; width: parent.width; text: row.note; color: start.soft; font.pixelSize: 12 }
                }
                MouseArea {
                    id: rowArea; anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.LeftButton | Qt.RightButton
                    onClicked: mouse => {
                        if (mouse.button === Qt.RightButton) itemMenu.show(row, mouse, list.model, row.index, row.model)
                        else start.run(list.model, row.index)
                    }
                }
            }
        }
    }

    // --- bottom bar: you on the left, files, settings and power on the right
    Item {
        id: bar
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
        height: 64
        Rectangle { width: parent.width; height: 1; color: start.veil(0.08) }
        Rectangle {
            x: 20; anchors.verticalCenter: parent.verticalCenter
            width: Math.min(300, Math.max(name.implicitWidth, level.visible ? level.implicitWidth : 0) + 68); height: 48; radius: 14
            color: userArea.containsMouse ? start.hover : "transparent"
            Item {
                x: 8; width: 34; height: 34; anchors.verticalCenter: parent.verticalCenter
                Glyph { anchors.fill: parent; visible: face.status !== Image.Ready; name: start.userPicture.toString() !== "" ? start.userPicture : "user-identity" }
                Image { id: face; anchors.fill: parent; source: start.member ? start.profile.picture : ""; asynchronous: true; fillMode: Image.PreserveAspectCrop; sourceSize: Qt.size(68, 68) }
            }
            Column {
                anchors { left: parent.left; right: parent.right; leftMargin: 52; rightMargin: 8; verticalCenter: parent.verticalCenter }
                Label { id: name; width: parent.width; text: start.member ? start.profile.name : start.userName }
                Label { id: level; objectName: "level"; width: parent.width; visible: start.member; font.pixelSize: 12; color: start.soft; text: start.t.level + " " + (start.profile.level || 1) + "  ·  " + start.number(start.profile.xp || 0) + " XP" + (start.profile.streak > 1 ? "  ·  🔥 " + start.profile.streak : "") }
            }
            MouseArea { id: userArea; anchors.fill: parent; hoverEnabled: true; onClicked: start.launch(start.member ? "dsnakesos-friends.desktop" : "dsnakesos-account.desktop") }
        }
        Row {
            anchors { right: parent.right; rightMargin: 20; verticalCenter: parent.verticalCenter }
            spacing: 4
            BarButton { glyph: "folder"; label: start.t.files; onClicked: start.launch("org.kde.dolphin.desktop") }
            BarButton { glyph: "configure"; label: start.t.settings; onClicked: start.launch("dsnakesos-control.desktop") }
            BarButton { glyph: "system-shutdown"; label: start.t.power; onClicked: { itemMenu.visible = false; powerMenu.visible = !powerMenu.visible } }
        }
    }

    MouseArea { visible: powerMenu.visible || itemMenu.visible; anchors.fill: parent; acceptedButtons: Qt.AllButtons; onClicked: start.closeMenus() }

    Rectangle {
        id: powerMenu
        objectName: "powerMenu"
        visible: false
        anchors { right: parent.right; bottom: bar.top; rightMargin: 20; bottomMargin: 4 }
        width: 210; height: powerColumn.height + 12; radius: 16; color: (start.dark ? "#272e2a" : "#ffffff"); border { color: start.veil(0.12); width: 1 }
        Column {
            id: powerColumn
            x: 6; y: 6; width: parent.width - 12
            Repeater {
                model: start.power
                Rectangle {
                    id: action
                    required property int index
                    required property var model
                    visible: ["lock-screen", "logout", "suspend", "reboot", "shutdown"].indexOf(model.favoriteId) >= 0 && !model.disabled
                    width: powerColumn.width; height: visible ? 40 : 0; radius: 11
                    color: actionArea.containsMouse ? start.hover : "transparent"
                    Glyph { x: 10; anchors.verticalCenter: parent.verticalCenter; width: 20; height: 20; name: action.model.decoration }
                    Label { x: 42; anchors.verticalCenter: parent.verticalCenter; text: action.model.display || "" }
                    MouseArea { id: actionArea; anchors.fill: parent; hoverEnabled: true; onClicked: { powerMenu.visible = false; start.run(start.power, action.index) } }
                }
            }
        }
    }

    Rectangle {
        id: itemMenu
        objectName: "itemMenu"
        property var actions: []
        visible: false
        width: 250; height: itemColumn.height + 12; radius: 16; color: (start.dark ? "#272e2a" : "#ffffff"); border { color: start.veil(0.12); width: 1 }
        function show(item, mouse, model, row, data) {
            var out = [], id = data.favoriteId || ""
            if (id && start.pinned) {
                var isPinned = start.pinned.isFavorite(id)
                out.push({ text: isPinned ? start.t.unpin : start.t.pin, icon: isPinned ? "window-unpin" : "window-pin",
                           run: function () { isPinned ? start.pinned.removeFavorite(id) : start.pinned.addFavorite(id) } })
            }
            // Pin to taskbar, add to desktop, uninstall and the app's own extras
            var extra = data.hasActionList ? data.actionList : []
            for (var i = 0; extra && i < extra.length && out.length < 9; i++) {
                (function (a) {
                    if (!a || !a.text || a.type === "separator" || a.type === "title" || a.subActions) return
                    out.push({ text: a.text, icon: a.icon || "", run: function () { if (model.trigger(row, a.actionId, a.actionArgument) !== false) start.done() } })
                })(extra[i])
            }
            if (!out.length) return
            actions = out
            var p = item.mapToItem(start, mouse.x, mouse.y)
            x = Math.min(p.x, start.width - width - 12)
            y = Math.min(p.y, start.height - (out.length * 38 + 12) - 12)
            powerMenu.visible = false
            visible = true
        }
        Column {
            id: itemColumn
            x: 6; y: 6; width: parent.width - 12
            Repeater {
                model: itemMenu.actions
                Rectangle {
                    id: entry
                    required property var modelData
                    width: itemColumn.width; height: 38; radius: 11
                    color: entryArea.containsMouse ? start.hover : "transparent"
                    Glyph { x: 10; anchors.verticalCenter: parent.verticalCenter; width: 18; height: 18; name: entry.modelData.icon }
                    Label { x: 40; width: parent.width - 48; anchors.verticalCenter: parent.verticalCenter; text: entry.modelData.text }
                    MouseArea { id: entryArea; anchors.fill: parent; hoverEnabled: true; onClicked: { itemMenu.visible = false; entry.modelData.run() } }
                }
            }
        }
    }
}
