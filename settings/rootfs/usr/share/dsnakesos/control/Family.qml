import QtQuick
import QtQuick.Controls.Basic

ApplicationWindow {
    id: win
    required property var backend
    readonly property var children_: backend.children
    property string who: children_.length ? children_[0].user : ""
    readonly property var child: children_.find(c => c.user === who) || null
    property var rule: null // what is on the screen, until it's saved
    onWhoChanged: rule = null
    readonly property var shown: rule || (child ? child.rule : null)
    function put(key, value) { const r = Object.assign({}, shown); r[key] = value; rule = r }
    function time(m) { return m < 60 ? m + Look.tr(" min") : Math.floor(m / 60) + Look.tr(" h") + (m % 60 ? " " + m % 60 + Look.tr(" min") : "") }
    width: 640; height: 740; minimumWidth: 560; minimumHeight: 520
    visible: true
    title: Look.tr("DSnakes Family")
    color: Look.window
    Shortcut { sequence: "Esc"; onActivated: win.close() }

    component Part: Rectangle {
        default property alias inside: column.data
        width: parent.width; height: column.height + 40; radius: 22; color: Look.card
        Column { id: column; x: 20; y: 20; width: parent.width - 40; spacing: 12 }
    }
    component Title: Txt { width: parent.width; wrapMode: Text.WordWrap; font { pixelSize: 18; weight: Font.DemiBold } }
    component Note: Txt { width: parent.width; wrapMode: Text.WordWrap; color: Look.dim; font.pixelSize: 13 }
    // A value with - and +
    component Step: Item {
        id: step
        property string label
        property string value
        property bool lower: true
        property bool higher: true
        signal moved(int by)
        width: parent.width; height: 38
        Txt { anchors { left: parent.left; right: less.left; verticalCenter: parent.verticalCenter } elide: Text.ElideRight; text: step.label }
        Choice { id: less; objectName: "less"; width: 44; anchors { right: number.left; verticalCenter: parent.verticalCenter } text: "−"; enabled: step.lower; Accessible.name: step.label + " −"; onClicked: step.moved(-1) }
        Txt { id: number; width: 116; horizontalAlignment: Text.AlignHCenter; anchors { right: extra.left; verticalCenter: parent.verticalCenter } text: step.value; font.weight: Font.DemiBold }
        Choice { id: extra; objectName: "extra"; width: 44; anchors { right: parent.right; verticalCenter: parent.verticalCenter } text: "+"; enabled: step.higher; Accessible.name: step.label + " +"; onClicked: step.moved(1) }
    }
    component Line: Item {
        id: line
        property string label
        property string note
        property alias on: flip.checked
        signal flipped(bool on)
        width: parent.width; height: Math.max(38, words.height)
        Column {
            id: words
            anchors { left: parent.left; right: flip.left; rightMargin: 14; verticalCenter: parent.verticalCenter }
            Txt { width: parent.width; wrapMode: Text.WordWrap; text: line.label }
            Note { visible: text !== ""; text: line.note }
        }
        Toggle { id: flip; objectName: "flip"; anchors { right: parent.right; verticalCenter: parent.verticalCenter } Accessible.name: line.label; onToggled: line.flipped(checked) }
    }

    Flickable {
        anchors { fill: parent; bottomMargin: bar.visible ? bar.height : 0 }
        contentHeight: all.height + 40
        clip: true; boundsBehavior: Flickable.StopAtBounds
        ScrollBar.vertical: ScrollBar { }
        Column {
            id: all
            x: 20; y: 20; width: parent.width - 40; spacing: 14

            Part {
                visible: win.child === null
                Title { text: Look.tr("Give your child their own account") }
                Note { text: Look.tr("Make an account for them with the type Standard, not Administrator. They get their own desktop, and can't change the system or these limits. Then come back here.") }
                Choice { objectName: "accounts"; strong: true; text: Look.tr("Make an account"); onClicked: win.backend.accounts() }
            }
            Flow {
                visible: win.children_.length > 0
                width: parent.width; spacing: 8
                Repeater {
                    model: win.children_
                    Choice { required property var modelData; objectName: "child"; text: modelData.name; chosen: win.who === modelData.user; onClicked: win.who = modelData.user }
                }
                Choice { text: Look.tr("Add a child"); onClicked: win.backend.accounts() }
            }
            Part {
                visible: win.child !== null && win.child.on
                Title { objectName: "today"; text: !win.child ? "" : Look.tr("Today: ") + win.time(win.child.used) }
                Note { text: !win.child || win.child.left < 0 ? Look.tr("No limit right now.") : win.child.left === 0 ? Look.tr("The time is up, or it's outside the hours below.") : Look.tr("Left: ") + win.time(win.child.left) }
                Flow {
                    width: parent.width; spacing: 8
                    Choice { objectName: "more"; text: Look.tr("Half an hour extra"); enabled: !win.backend.busy; onClicked: win.backend.more(win.who) }
                    Choice { objectName: "off"; text: Look.tr("Turn the limits off"); enabled: !win.backend.busy; onClicked: win.backend.off(win.who) }
                }
            }
            Part {
                visible: win.shown !== null
                Title { text: Look.tr("Screen time") }
                Repeater {
                    model: [["school", Look.tr("Monday to Friday")], ["weekend", Look.tr("Saturday and Sunday")]]
                    Step {
                        required property var modelData
                        readonly property int now: win.shown ? win.shown[modelData[0]] : 0
                        objectName: modelData[0]
                        label: modelData[1]; value: now < 0 ? Look.tr("No limit") : win.time(now)
                        lower: now !== 0; higher: now >= 0
                        onMoved: by => win.put(modelData[0], now < 0 ? 480 : now + by * 15 > 480 ? -1 : Math.max(0, now + by * 15))
                    }
                }
                Step { objectName: "from"; readonly property int now: win.shown ? win.shown.from : 0; label: Look.tr("Not before"); value: (now < 10 ? "0" : "") + now + ":00"; lower: now > 0; higher: win.shown !== null && now < win.shown.until - 1; onMoved: by => win.put("from", now + by) }
                Step { objectName: "until"; readonly property int now: win.shown ? win.shown.until : 24; label: Look.tr("Not after"); value: (now < 10 ? "0" : "") + now + ":00"; lower: win.shown !== null && now > win.shown.from + 1; higher: now < 24; onMoved: by => win.put("until", now + by) }
                Note { text: Look.tr("They get a message 10, 5 and 1 minute before the end. Then the screen locks, so nothing they made is lost. Whoever keeps unlocking it is signed out.") }
            }
            Part {
                visible: win.shown !== null
                Title { text: Look.tr("Closed for them") }
                Repeater {
                    model: [["games", Look.tr("Game launchers"), Look.tr("Steam, Lutris, Heroic and more. DSnakes Games is a website and stays open")],
                            ["windows", Look.tr("Windows programs"), Look.tr("Files that end in .exe or .msi")],
                            ["web", Look.tr("Web browsers"), Look.tr("No websites at all, so DSnakes Games and Social don't open either")],
                            ["chat", Look.tr("Chat apps"), Look.tr("TeamSpeak, Telegram and Signal")],
                            ["store", Look.tr("App store and terminal"), Look.tr("So they can't add apps themselves")]]
                    Line {
                        required property var modelData
                        objectName: "block-" + modelData[0]
                        label: modelData[1]; note: modelData[2]
                        on: win.shown !== null && win.shown.block.indexOf(modelData[0]) >= 0
                        onFlipped: on => win.put("block", win.shown.block.filter(b => b !== modelData[0]).concat(on ? [modelData[0]] : []))
                    }
                }
            }
            Part {
                Title { text: Look.tr("For everyone on this PC") }
                Line { objectName: "filter"; label: Look.tr("Block adult websites"); note: Look.tr("Also blocks known dangerous sites. It uses the free family filter of Cloudflare and turns on Encrypted DNS"); on: win.backend.filter; onFlipped: on => win.backend.setFilter(on) }
            }
            Note { text: Look.tr("This helps with good habits. It doesn't stop a handy teenager who starts the PC from a USB stick, so keep talking about it too.") }
        }
    }
    Rectangle {
        id: bar
        visible: win.shown !== null && (win.rule !== null || !win.child.on)
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
        height: 66; color: Look.side
        Txt { anchors { left: parent.left; leftMargin: 20; right: keep.left; rightMargin: 12; verticalCenter: parent.verticalCenter } elide: Text.ElideRight; color: Look.dim; text: win.child && win.child.on ? Look.tr("Not saved yet") : Look.tr("The limits are off") }
        Choice { id: keep; objectName: "save"; strong: true; enabled: !win.backend.busy; anchors { right: parent.right; rightMargin: 20; verticalCenter: parent.verticalCenter } text: win.child && win.child.on ? Look.tr("Save") : Look.tr("Turn on"); onClicked: win.backend.save(win.who, win.shown) }
    }
    Ask { id: ask; objectName: "said" }
    Connections {
        target: win.backend
        function onDone(good, text) { if (good) win.rule = null }
        function onSaid(text) { ask.show(Look.tr("DSnakes Family"), Look.tr(text), null) }
    }
}
