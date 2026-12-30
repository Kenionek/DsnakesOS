import QtQuick

// A month, Monday first, with your alarms and reminders under the chosen day.
Item {
    id: calendar
    required property var view
    property string language: "en"
    property var words
    property var entries: []        // [{ day: "2026-12-30", at: "07:30", title, id }]
    property date today: new Date()
    property int year: today.getFullYear()
    property int month: today.getMonth()
    property string chosen: key(today)
    signal look(int year, int month)
    signal open(string id)
    readonly property var chosenEntries: entries.filter(e => e.day === chosen)
    readonly property int lineHeight: 28
    implicitHeight: 40 + 22 + 6 * 29 + 10 + 24 + Math.max(1, Math.min(3, chosenEntries.length)) * lineHeight

    function key(d) { return Qt.formatDate(d, "yyyy-MM-dd") }
    function dayAt(n) {
        const first = new Date(year, month, 1)
        return new Date(year, month, 1 - (first.getDay() + 6) % 7 + n)
    }
    function capital(s) { return s.charAt(0).toUpperCase() + s.slice(1) }
    function go(by) {
        const d = new Date(year, month + by, 1)
        year = d.getFullYear(); month = d.getMonth()
        chosen = year === today.getFullYear() && month === today.getMonth() ? key(today) : key(d)
        look(year, month)
    }
    function reset() {
        today = new Date()
        year = today.getFullYear(); month = today.getMonth(); chosen = key(today)
        look(year, month)
    }

    component Label: Text { color: calendar.view.ink; font.pixelSize: 13; textFormat: Text.PlainText; elide: Text.ElideRight }
    component Press: Rectangle {
        id: press
        property string label
        signal clicked
        activeFocusOnTab: true
        radius: 10; color: area.containsMouse ? calendar.view.veil(0.15) : "transparent"
        border { width: activeFocus ? 2 : 0; color: calendar.view.accent }
        Accessible.role: Accessible.Button; Accessible.name: label
        Keys.onReturnPressed: clicked()
        Keys.onSpacePressed: clicked()
        MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: press.clicked() }
    }

    Press {
        objectName: "month"
        x: 0; y: 4; width: monthText.implicitWidth + 20; height: 32; label: monthText.text
        onClicked: calendar.reset()
        Label { id: monthText; anchors.centerIn: parent; font { pixelSize: 15; weight: Font.DemiBold } text: calendar.capital(Qt.locale(calendar.language).standaloneMonthName(calendar.month)) + " " + calendar.year }
    }
    Row {
        anchors.right: parent.right; y: 4
        Press { objectName: "before"; width: 36; height: 32; label: calendar.words.before; onClicked: calendar.go(-1); Label { anchors.centerIn: parent; text: "\u2039"; font.pixelSize: 20 } }
        Press { objectName: "after"; width: 36; height: 32; label: calendar.words.after; onClicked: calendar.go(1); Label { anchors.centerIn: parent; text: "\u203a"; font.pixelSize: 20 } }
    }
    Row {
        y: 40
        Repeater {
            model: 7
            Label { required property int index; width: calendar.width / 7; horizontalAlignment: Text.AlignHCenter; color: calendar.view.dim; font.pixelSize: 11; text: Qt.locale(calendar.language).standaloneDayName((index + 1) % 7, Locale.ShortFormat).replace(".", "").slice(0, 3) }
        }
    }
    Grid {
        y: 62; columns: 7
        Repeater {
            model: 42
            Item {
                id: cell
                required property int index
                readonly property date day: calendar.dayAt(index)
                readonly property string name: calendar.key(day)
                readonly property bool isToday: name === calendar.key(calendar.today)
                readonly property bool busy: calendar.entries.some(e => e.day === name)
                width: calendar.width / 7; height: 29
                Press {
                    objectName: "day-" + cell.name
                    readonly property bool busy: cell.busy
                    anchors.centerIn: parent; width: 36; height: 27; radius: 13
                    label: Qt.formatDate(cell.day, "dd/MM/yyyy") + (cell.busy ? ", " + calendar.entries.filter(e => e.day === cell.name).map(e => e.at + " " + e.title).join(", ") : "")
                    color: cell.isToday ? calendar.view.accent : cell.name === calendar.chosen ? calendar.view.veil(0.18) : "transparent"
                    border { width: activeFocus || cell.isToday && cell.name === calendar.chosen ? 2 : 0; color: calendar.view.ink }
                    onClicked: calendar.chosen = cell.name
                    Label { anchors.centerIn: parent; anchors.verticalCenterOffset: cell.busy ? -2 : 0; text: cell.day.getDate(); opacity: cell.day.getMonth() === calendar.month ? 1 : 0.4; color: cell.isToday ? "#08140a" : calendar.view.ink; font { weight: cell.isToday ? Font.Bold : Font.Normal; features: { "tnum": 1 } } }
                    Rectangle { visible: cell.busy; anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: 3 } width: 5; height: 5; radius: 3; color: cell.isToday ? "#08140a" : calendar.view.accent }
                }
            }
        }
    }
    Label { x: 10; y: 62 + 6 * 29 + 10; font.pixelSize: 12; color: calendar.view.dim; text: calendar.capital(Qt.locale(calendar.language).toString(new Date(calendar.chosen + "T12:00"), "dddd d MMMM")) }
    Label { objectName: "free"; visible: !calendar.chosenEntries.length; x: 10; y: 62 + 6 * 29 + 34; text: calendar.words.free }
    ListView {
        objectName: "entries"
        y: 62 + 6 * 29 + 34; width: parent.width; height: Math.min(3, count) * calendar.lineHeight
        clip: true; boundsBehavior: Flickable.StopAtBounds
        model: calendar.chosenEntries
        delegate: Press {
            required property var modelData
            required property int index
            objectName: "entry-" + index
            width: ListView.view.width; height: calendar.lineHeight; label: modelData.at + " " + modelData.title
            onClicked: calendar.open(modelData.id)
            Label { x: 10; anchors.verticalCenter: parent.verticalCenter; width: 44; color: calendar.view.accent; font { weight: Font.DemiBold; features: { "tnum": 1 } } text: parent.modelData.at }
            Label { x: 58; anchors.verticalCenter: parent.verticalCenter; width: parent.width - 68; text: parent.modelData.title }
        }
    }
}
