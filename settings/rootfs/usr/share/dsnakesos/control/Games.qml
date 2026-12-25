import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Dialogs

// Every game on this PC, whatever it came from
ApplicationWindow {
    id: win
    required property var backend
    property string group: "all"
    readonly property var all: backend.list
    readonly property var seen: all.filter(g => !g.hidden)
    readonly property var shops: [...new Set(seen.map(g => g.from))].sort((a, b) => (a === "DSnakes") - (b === "DSnakes") || a.localeCompare(b))
    readonly property var latest: seen.filter(g => g.last > 0).sort((a, b) => b.last - a.last).slice(0, 12)
    readonly property bool bare: !seen.some(g => g.from !== "DSnakes" && g.from !== "This PC")
    readonly property var showing: {
        const words = search.text.trim().toLowerCase()
        const from = group === "hidden" ? all.filter(g => g.hidden) : group === "liked" ? seen.filter(g => g.liked) : group === "latest" ? latest : group === "all" ? [...seen.filter(g => g.liked), ...seen.filter(g => !g.liked && g.from !== "DSnakes"), ...seen.filter(g => !g.liked && g.from === "DSnakes")] : seen.filter(g => g.from === group)
        return words ? (group === "hidden" ? from : seen).filter(g => g.name.toLowerCase().includes(words)) : from
    }
    function tint(name) { let n = 0; for (const c of name) n = (n * 31 + c.charCodeAt(0)) % 360; return Qt.hsla(n / 360, 0.45, 0.3, 1) }
    function when(g) {
        const time = g.minutes >= 60 ? Look.tr(Math.round(g.minutes / 60) + " hours played") : g.minutes > 0 ? Look.tr(g.minutes + " minutes played") : ""
        return time || (g.days < 0 ? Look.tr(g.from) : g.days === 0 ? Look.tr("Played today") : g.days === 1 ? Look.tr("Played yesterday") : Look.tr("Played " + g.days + " days ago"))
    }
    width: 1120; height: 760; minimumWidth: 680; minimumHeight: 480
    visible: true
    title: Look.tr("My Games")
    color: Look.window
    Shortcut { sequences: [StandardKey.Find]; onActivated: search.forceActiveFocus() }
    Shortcut { sequences: [StandardKey.Refresh]; onActivated: win.backend.load() }
    Shortcut { sequence: "Esc"; onActivated: search.text ? search.text = "" : win.close() }
    Connections { target: win.backend; function onMessage(text) { note.text = Look.tr(text); fade.restart() } }

    Item {
        id: top
        anchors { left: parent.left; right: parent.right; top: parent.top; margins: 24 } height: 44
        Rectangle {
            width: Math.min(420, parent.width - buttons.width - 16); height: 44; radius: 22; color: Look.card; border { width: search.activeFocus ? 2 : 0; color: Look.accent }
            TextInput { id: search; objectName: "search"; anchors { fill: parent; leftMargin: 20; rightMargin: 20 } focus: true; clip: true; verticalAlignment: Text.AlignVCenter; color: Look.text; font.pixelSize: 16; selectByMouse: true; selectionColor: Look.accent
                onAccepted: if (win.showing.length) win.backend.play(win.showing[0].id)
                Keys.onDownPressed: { grid.currentIndex = 0; grid.forceActiveFocus() }
                Txt { visible: !search.text; anchors.verticalCenter: parent.verticalCenter; color: Look.dim; font.pixelSize: 16; text: Look.tr("Search your games") } } }
        Row { id: buttons; anchors { right: parent.right; verticalCenter: parent.verticalCenter } spacing: 8
            Choice { objectName: "mode"; text: Look.tr("Game Mode"); chosen: win.backend.mode; onClicked: win.backend.gameMode() }
            Choice { text: Look.tr("Go live"); onClicked: win.backend.open("live") }
            Choice { text: Look.tr("Add a game"); onClicked: pick.open() } }
    }
    Flow {
        id: groups
        anchors { left: parent.left; right: parent.right; top: top.bottom; margins: 24; topMargin: 16 } spacing: 8
        Repeater {
            model: [["all", Look.tr("All")], ...(win.latest.length ? [["latest", Look.tr("Played last")]] : []), ...(win.seen.some(g => g.liked) ? [["liked", Look.tr("Favourites")]] : []), ...win.shops.map(s => [s, Look.tr(s)]), ...(win.all.some(g => g.hidden) ? [["hidden", Look.tr("Hidden")]] : [])]
            delegate: Choice { required property var modelData; objectName: "group-" + modelData[0]; height: 34; text: modelData[1]; chosen: win.group === modelData[0]; onClicked: { win.group = modelData[0]; search.text = "" } }
        }
    }
    Rectangle {
        id: hint
        visible: win.bare && !win.backend.busy && win.group === "all" && !search.text
        anchors { left: parent.left; right: parent.right; top: groups.bottom; margins: 24; topMargin: 16 } height: visible ? 76 : 0; radius: 18; color: Look.accentSoft
        Txt { anchors { left: parent.left; leftMargin: 20; right: get.left; rightMargin: 16; verticalCenter: parent.verticalCenter } wrapMode: Text.WordWrap; text: Look.tr("Games from Steam, Epic, GOG and Lutris come here by themselves once you install them.") }
        Choice { id: get; anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter } strong: true; text: Look.tr("Get Steam or Heroic"); onClicked: win.backend.open("apps") }
    }
    GridView {
        id: grid
        objectName: "grid"
        anchors { left: parent.left; right: parent.right; top: hint.bottom; bottom: parent.bottom; leftMargin: 24; rightMargin: 12; topMargin: 16 }
        readonly property int across: Math.max(3, Math.floor(width / 172))
        cellWidth: Math.floor(width / across); cellHeight: Math.floor((cellWidth - 14) * 1.5) + 62
        clip: true; boundsBehavior: Flickable.StopAtBounds; model: win.showing; ScrollBar.vertical: ScrollBar { }
        keyNavigationEnabled: true; highlightFollowsCurrentItem: true
        delegate: Item {
            id: game
            required property var modelData
            required property int index
            readonly property bool on: area.containsMouse || (grid.activeFocus && GridView.isCurrentItem)
            objectName: "game-" + modelData.id
            width: grid.cellWidth - 14; height: grid.cellHeight - 10
            Accessible.name: modelData.name; Accessible.role: Accessible.Button
            Keys.onReturnPressed: win.backend.play(modelData.id)
            Rectangle {
                id: cover
                width: parent.width; height: width * 1.5; radius: 16; clip: true
                gradient: Gradient { GradientStop { position: 0; color: Qt.lighter(win.tint(game.modelData.name), 1.45) } GradientStop { position: 1; color: Qt.darker(win.tint(game.modelData.name), 1.5) } }
                Image { id: icon; anchors { horizontalCenter: parent.horizontalCenter; top: parent.top; topMargin: parent.height * 0.2 } visible: art.status !== Image.Ready && game.modelData.icon !== ""; width: 76; height: 76; sourceSize: Qt.size(152, 152); mipmap: true; source: game.modelData.icon === "" ? "" : game.modelData.icon[0] === "/" ? "file://" + game.modelData.icon : "image://icon/" + game.modelData.icon }
                Txt { visible: art.status !== Image.Ready; anchors { left: parent.left; right: parent.right; top: icon.visible ? icon.bottom : parent.top; topMargin: icon.visible ? 16 : parent.height * 0.36; margins: 12 } horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap; maximumLineCount: 4; elide: Text.ElideRight; color: "white"; font { pixelSize: 17; weight: Font.DemiBold } text: game.modelData.name }
                Image { id: art; anchors.fill: parent; source: game.modelData.picture; fillMode: Image.PreserveAspectCrop; asynchronous: true; sourceSize.width: 400 }
                Rectangle { anchors.fill: parent; color: "black"; opacity: game.on ? 0.35 : 0; Behavior on opacity { NumberAnimation { duration: 120 } } }
                Rectangle { visible: game.on; anchors.centerIn: parent; width: 62; height: 62; radius: 31; color: Look.accent; Text { anchors { centerIn: parent; horizontalCenterOffset: 2 } text: "▶\uFE0E"; color: Look.onAccent; font.pixelSize: 24 } }
                Rectangle { anchors.fill: parent; radius: 16; color: "transparent"; border { width: game.on ? 3 : 0; color: Look.accent } }
            }
            Txt { id: label; anchors { top: cover.bottom; topMargin: 8 } width: parent.width; elide: Text.ElideRight; maximumLineCount: 1; font { pixelSize: 14; weight: Font.DemiBold } text: (game.modelData.liked ? "★ " : "") + game.modelData.name }
            Txt { anchors.top: label.bottom; width: parent.width; elide: Text.ElideRight; maximumLineCount: 1; font.pixelSize: 12; color: Look.dim; text: win.when(game.modelData) }
            MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; acceptedButtons: Qt.LeftButton | Qt.RightButton
                onClicked: mouse => { if (mouse.button === Qt.RightButton) { menu.game = game.modelData; menu.popup() } else win.backend.play(game.modelData.id) } }
        }
        Txt { anchors.centerIn: parent; visible: grid.count === 0; color: Look.dim; text: win.backend.busy ? Look.tr("Looking for your games…") : Look.tr("No games here.") }
    }
    Menu {
        id: menu
        property var game: ({})
        width: 240; padding: 8
        background: Rectangle { radius: 14; color: Look.popup; border { width: 1; color: Look.hover } }
        component Line: MenuItem { id: one; height: visible ? implicitHeight : 0; contentItem: Txt { text: one.text } background: Rectangle { radius: 9; color: one.highlighted ? Look.hover : "transparent" } }
        Line { text: Look.tr("Start the game"); onTriggered: win.backend.play(menu.game.id) }
        Line { text: menu.game.liked ? Look.tr("Not a favourite any more") : Look.tr("Favourite"); onTriggered: win.backend.like(menu.game.id) }
        Line { text: menu.game.hidden ? Look.tr("Show again") : Look.tr("Hide"); onTriggered: win.backend.hide(menu.game.id) }
        Line { visible: menu.game.own === true; text: Look.tr("Remove from this list"); onTriggered: win.backend.forget(menu.game.id) }
    }
    Rectangle { anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: 26 } visible: fade.running; width: note.implicitWidth + 40; height: 46; radius: 23; color: Look.popup; border { width: 1; color: Look.hover } Txt { id: note; objectName: "note"; anchors.centerIn: parent } Timer { id: fade; interval: 3500 } }
    FileDialog { id: pick; title: Look.tr("Choose a Windows game"); currentFolder: win.backend.home; nameFilters: [Look.tr("Windows programs") + " (*.exe *.lnk *.bat)"]; onAccepted: win.backend.add(selectedFile) }
}
