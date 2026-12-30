import QtQuick

// What you see: plain Qt Quick, so it can be tested without a desktop. The
// model has the names of KDE's list of notifications: a row for each app with
// more than one, and its notifications under it.
FocusScope {
    id: view
    property bool dark: true
    property color accent: "#4caf50"
    property var model
    property Component icon
    property bool quiet: false
    property date since: new Date()  // newer than this is new
    property string language: Qt.locale().name.slice(0, 2)
    signal use(int row, bool alive, string app)
    signal remove(int row)
    signal clear
    signal settings
    signal done
    property alias entries: calendar.entries
    signal look(int year, int month)
    signal openEntry(string id)
    function today() { calendar.reset() }
    readonly property color ink: dark ? "#eeeff3" : "#12160f"
    readonly property color dim: Qt.alpha(ink, 0.66)
    function veil(a) { return dark ? Qt.rgba(1, 1, 1, a) : Qt.rgba(0, 0.08, 0.03, a) }
    implicitWidth: 400
    implicitHeight: calendar.implicitHeight + 24 + Math.max(170, Math.min(330, list.contentHeight + 80))
    Texts { id: words; language: view.language }
    Keys.onEscapePressed: done()

    // Apps may put simple formatting in a message. Shown as plain text, so
    // nothing in it can load a picture or a page.
    function plain(text) {
        const signs = { lt: "<", gt: ">", quot: "\"", apos: "'", "#39": "'", nbsp: " ", amp: "&" }
        return String(text || "").replace(/<\?[^>]*>/g, "").replace(/<br\s*\/?>|<\/p>/gi, "\n").replace(/<\/?[a-z][^>]*>/gi, "").replace(/&(lt|gt|quot|apos|#39|nbsp|amp);/g, (all, name) => signs[name]).trim()
    }
    function when(date) {
        const d = new Date(date)
        return isNaN(d) ? "" : Qt.formatDateTime(d, d.toDateString() === new Date().toDateString() ? "HH:mm" : "dd/MM HH:mm")
    }

    component Label: Text { color: view.ink; font.pixelSize: 14; textFormat: Text.PlainText; elide: Text.ElideRight }
    component Picture: Loader {
        property string name
        width: 22; height: 22; sourceComponent: view.icon
        onLoaded: item.name = Qt.binding(() => name)
    }
    component Press: Rectangle {
        id: press
        property string label
        signal clicked
        activeFocusOnTab: true
        radius: 12; color: area.containsMouse ? view.veil(0.15) : "transparent"
        border { width: activeFocus ? 2 : 0; color: view.accent }
        Accessible.role: Accessible.Button; Accessible.name: label
        Keys.onReturnPressed: clicked()
        Keys.onSpacePressed: clicked()
        MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: press.clicked() }
    }

    Label { id: head; x: 20; y: 20; text: words.t.title; font { pixelSize: 17; weight: Font.DemiBold } }
    Press {
        id: gear
        objectName: "settings"
        anchors { right: parent.right; rightMargin: 14; verticalCenter: head.verticalCenter } width: 34; height: 34; label: words.t.settings
        onClicked: view.settings()
        Picture { anchors.centerIn: parent; name: "dsnakes-sym-settings" }
    }
    Press {
        objectName: "clear"
        visible: list.count > 0
        anchors { right: gear.left; rightMargin: 4; verticalCenter: head.verticalCenter } width: clearText.implicitWidth + 24; height: 34; label: words.t.clear
        onClicked: view.clear()
        Label { id: clearText; anchors.centerIn: parent; text: words.t.clear; color: view.dim }
    }
    Row {
        id: calm
        visible: view.quiet; x: 20; anchors.top: head.bottom; anchors.topMargin: 10; spacing: 8
        Picture { width: 16; height: 16; name: "dsnakes-sym-quiet" }
        Label { font.pixelSize: 12; color: view.dim; text: words.t.quiet }
    }

    ListView {
        id: list
        objectName: "list"
        anchors { fill: parent; topMargin: view.quiet ? 82 : 60; leftMargin: 14; rightMargin: 14; bottomMargin: calendar.height + 30 }
        clip: true; spacing: 6; boundsBehavior: Flickable.StopAtBounds
        model: view.model
        activeFocusOnTab: false
        delegate: Item {
            id: row
            required property int index
            required property var model
            readonly property bool group: !!model.isGroup
            readonly property string text: view.plain(model.body)
            // Never changed means a date that isn't one
            readonly property date at: model.updated && !isNaN(new Date(model.updated)) ? model.updated : model.created || new Date(0)
            readonly property bool fresh: !group && !model.read && at > view.since
            width: list.width; height: group ? 38 : card.height
            // More than one from the same app: its name once
            Item {
                visible: row.group; anchors.fill: parent
                Picture { x: 6; anchors.verticalCenter: parent.verticalCenter; name: row.group ? row.model.applicationIconName || "dsnakes-sym-bell" : "" }
                Label { x: 38; anchors.verticalCenter: parent.verticalCenter; width: parent.width - 170; font.weight: Font.Medium; text: row.group ? (row.model.applicationName || "") + "  " + row.model.groupChildrenCount : "" }
                Press {
                    objectName: "more-" + row.index
                    visible: row.group && row.model.groupChildrenCount > row.model.expandedGroupChildrenCount || !!row.model.isGroupExpanded
                    anchors { right: parent.right; verticalCenter: parent.verticalCenter } width: moreText.implicitWidth + 20; height: 30; label: moreText.text
                    onClicked: row.model.isGroupExpanded = !row.model.isGroupExpanded
                    Label { id: moreText; anchors.centerIn: parent; font.pixelSize: 12; color: view.dim; text: row.model.isGroupExpanded ? words.t.less : words.t.all }
                }
            }
            Press {
                id: card
                objectName: "row-" + row.index
                readonly property bool fresh: row.fresh
                visible: !row.group
                label: (row.model.summary || "") + ". " + row.text
                width: parent.width; height: lines.height + 22; radius: 16
                color: hover.hovered ? view.veil(0.13) : row.fresh ? Qt.alpha(view.accent, 0.2) : view.veil(0.065)
                HoverHandler { id: hover }
                onClicked: view.use(row.index, !!row.model.hasDefaultAction && !row.model.expired, row.model.desktopEntry || "")
                Picture { id: sign; visible: !row.model.isInGroup; x: 12; y: 13; name: row.group ? "" : row.model.applicationIconName || row.model.iconName || "dsnakes-sym-bell" }
                Column {
                    id: lines
                    x: row.model.isInGroup ? 16 : 46; y: 11; width: parent.width - x - 14; spacing: 2
                    Label { visible: !row.model.isInGroup; width: parent.width - 70; font.pixelSize: 12; color: view.dim; text: row.model.applicationName || "" }
                    Label { width: parent.width - (row.model.isInGroup ? 70 : 0); font.weight: Font.Medium; wrapMode: Text.Wrap; maximumLineCount: 2; text: view.plain(row.model.summary) }
                    Label { visible: text !== ""; width: parent.width; font.pixelSize: 13; color: view.dim; wrapMode: Text.Wrap; maximumLineCount: 4; text: row.text }
                }
                Label { anchors { right: parent.right; rightMargin: 14; top: parent.top; topMargin: 12 } visible: !drop.visible; font { pixelSize: 12; features: { "tnum": 1 } } color: view.dim; text: row.group ? "" : view.when(row.at) }
                Press {
                    id: drop
                    objectName: "remove-" + row.index
                    visible: hover.hovered || activeFocus || card.activeFocus
                    anchors { right: parent.right; rightMargin: 6; top: parent.top; topMargin: 5 } width: 30; height: 30; label: words.t.remove
                    onClicked: view.remove(row.index)
                    Picture { anchors.centerIn: parent; width: 16; height: 16; name: "dsnakes-sym-close" }
                }
            }
        }
    }
    Column {
        objectName: "none"
        visible: list.count === 0; anchors { centerIn: list } spacing: 10
        Picture { anchors.horizontalCenter: parent.horizontalCenter; width: 34; height: 34; opacity: 0.6; name: "dsnakes-sym-bell" }
        Label { color: view.dim; text: words.t.none }
    }
    Rectangle { anchors { left: parent.left; right: parent.right; margins: 14; bottom: calendar.top; bottomMargin: 6 } height: 1; color: view.veil(0.12) }
    Calendar {
        id: calendar
        objectName: "calendar"
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom; leftMargin: 14; rightMargin: 14; bottomMargin: 12 }
        height: implicitHeight
        view: view; words: words.t; language: view.language
        onLook: (year, month) => view.look(year, month)
        onOpen: id => view.openEntry(id)
    }
}
