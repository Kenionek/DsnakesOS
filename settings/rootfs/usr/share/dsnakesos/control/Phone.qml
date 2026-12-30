import QtQuick
import QtQuick.Controls.Basic

ApplicationWindow {
    id: win
    required property var backend
    readonly property var paired: backend.devices.filter(d => d.paired)
    readonly property var others: backend.devices.filter(d => !d.paired && d.near)
    property bool adding: false
    width: 600; height: 660; minimumWidth: 520; minimumHeight: 520
    visible: true
    title: Look.tr("DSnakes Phone")
    color: Look.window
    Shortcut { sequence: "Esc"; onActivated: win.close() }

    component Part: Rectangle {
        default property alias inside: column.data
        width: parent.width; height: column.height + 40; radius: 22; color: Look.card
        Column { id: column; x: 20; y: 20; width: parent.width - 40; spacing: 10 }
    }
    component Title: Txt { width: parent.width; wrapMode: Text.WordWrap; font { pixelSize: 18; weight: Font.DemiBold } }
    component Note: Txt { width: parent.width; wrapMode: Text.WordWrap; color: Look.dim; font.pixelSize: 13 }

    Flickable {
        anchors.fill: parent
        contentHeight: all.height + 40
        clip: true; boundsBehavior: Flickable.StopAtBounds
        ScrollBar.vertical: ScrollBar { }
        Column {
            id: all
            x: 20; y: 20; width: parent.width - 40; spacing: 14

            Repeater {
                model: win.paired
                Part {
                    id: phone
                    required property var modelData
                    objectName: "phone"
                    Title { text: phone.modelData.name }
                    Note { text: !phone.modelData.near ? Look.tr("Not nearby. It connects by itself on the same Wi-Fi.") : Look.tr("Connected") + (phone.modelData.battery >= 0 ? Look.tr(", battery ") + phone.modelData.battery + "%" : "") + Look.tr(". Messages from your phone also show up here.") }
                    Flow {
                        width: parent.width; spacing: 8; enabled: phone.modelData.near; opacity: enabled ? 1 : 0.5
                        Choice { objectName: "send"; text: Look.tr("Send files"); strong: true; onClicked: win.backend.send(phone.modelData.id) }
                        Choice { text: Look.tr("Send what I copied"); onClicked: win.backend.clipboard(phone.modelData.id) }
                        Choice { objectName: "ring"; text: Look.tr("Find my phone"); onClicked: win.backend.ring(phone.modelData.id) }
                    }
                }
            }

            Part {
                visible: win.paired.length > 0
                Item {
                    width: parent.width; height: Math.max(27, remind.height)
                    Title { id: remind; width: parent.width - 64; text: Look.tr("Alarms and reminders on my phone") }
                    Toggle { objectName: "reminders"; anchors.right: parent.right; checked: win.backend.reminders; onToggled: win.backend.reminders = checked; Accessible.name: remind.text }
                }
                Note { text: Look.tr("When an alarm, timer or reminder goes off here, your phone shows it too. The PC has to be on, and the phone on the same network. It's a message: it doesn't keep ringing like an alarm.") }
                Choice { objectName: "try"; visible: win.backend.reminders; text: Look.tr("Try it"); onClicked: win.backend.tryReminder() }
            }

            Part {
                visible: !win.paired.length || win.adding
                Title { text: Look.tr("Connect your phone") }
                Note { text: Look.tr("Send photos and files both ways, see your phone's messages on the PC, and copy on one and paste on the other. It stays inside your own network.") }
                Row {
                    width: parent.width; spacing: 18
                    Rectangle { visible: win.backend.code !== ""; width: 130; height: 130; radius: 12; color: "white"; Image { anchors { fill: parent; margins: 6 } source: win.backend.code; sourceSize { width: 236; height: 236 } } }
                    Column {
                        width: parent.width - 148; spacing: 8
                        Note { color: Look.text; text: Look.tr("1.  Point your phone's camera at the code and install KDE Connect. It's free, for Android and iPhone.") }
                        Note { color: Look.text; text: Look.tr("2.  Use the same Wi-Fi as this PC, and open the app on your phone.") }
                        Note { color: Look.text; text: Look.tr("3.  Let your phone reach this PC, then choose it below.") }
                    }
                }
                Choice { objectName: "allow"; visible: !win.backend.open; text: Look.tr("Let my phone in"); strong: true; onClicked: win.backend.allow() }
                Note { visible: !win.backend.open; text: Look.tr("Opens the firewall for phones on your home network only. It asks for your password.") }
                Note { visible: win.backend.open && !win.others.length; text: Look.tr("Looking for your phone…") }
                Repeater {
                    model: win.others
                    Choice { required property var modelData; objectName: "pair"; text: Look.tr("Connect ") + modelData.name; onClicked: win.backend.pair(modelData.id) }
                }
            }
            Row {
                spacing: 8
                Choice { visible: win.paired.length > 0 && !win.adding; text: Look.tr("Add another phone"); onClicked: win.adding = true }
                Choice { visible: win.paired.length > 0; text: Look.tr("Choose what is shared"); onClicked: win.backend.more() }
            }
        }
    }
    Ask { id: ask; objectName: "said" }
    Connections { target: win.backend; function onSaid(text) { ask.show(Look.tr("DSnakes Phone"), Look.tr(text), null) } }
}
