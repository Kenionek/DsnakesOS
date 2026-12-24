import QtQuick
import QtQuick.Controls.Basic

ApplicationWindow {
    id: win
    required property var backend
    readonly property var state: backend.state
    readonly property bool busy: state.state === "busy"
    readonly property bool over: state.state === "done" || state.state === "failed"
    property string disk: ""
    readonly property var chosen: backend.disks.find(d => d.path === disk) || backend.disks[0] || null
    property bool back: false
    property bool ejected: false
    width: 640; height: 700; minimumWidth: 520; minimumHeight: 560
    visible: true
    title: Look.tr("DSnakes Backup")
    color: Look.window
    Shortcut { sequence: "Esc"; onActivated: win.close() }
    Timer { interval: 3000; repeat: true; running: !win.busy && win.visibility !== Window.Minimized; onTriggered: win.backend.refresh() }
    readonly property var why: ({
        full: Look.tr("There isn't enough room on this disk.") + (state.need ? Look.tr(" Needed: ") + (state.need / 1e9).toFixed(1) + Look.tr(" GB. Free: ") + (state.free / 1e9).toFixed(1) + " GB." : ""),
        gone: Look.tr("The disk can't be reached. Unplug it, plug it in again and try once more."),
        readonly: Look.tr("Nothing can be written on this disk. Try another one."),
        other: Look.tr("Something went wrong while copying. What was copied is safe; try again to do the rest.")
    })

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

            Part {
                visible: win.busy || win.over
                Title { objectName: "state"; text: win.busy ? Look.tr(win.state.name) + "…" : win.state.state === "failed" ? Look.tr("That didn't work") : win.state.kind === "restore" ? Look.tr("Your files are back") : Look.tr("Your files are safe") }
                Rectangle {
                    visible: win.busy; width: parent.width; height: 8; radius: 4; color: Look.track
                    Rectangle { width: parent.width * (win.state.percent || 0) / 100; height: 8; radius: 4; color: Look.accent }
                }
                Note {
                    objectName: "explain"
                    text: win.busy ? Look.tr("You can close this window. Leave the disk plugged in; you get a message when it's done.")
                        : win.state.state === "failed" ? win.why[win.state.why] || win.why.other
                        : win.state.problems ? win.state.problems + Look.tr(" files couldn't be copied, for example because their name isn't allowed on this disk.") : win.ejected ? Look.tr("You can unplug the disk now.") : Look.tr("Remove the disk safely before you unplug it.")
                }
                Row {
                    visible: win.over; spacing: 8
                    Choice { visible: win.state.state === "done" && !win.ejected && win.chosen !== null; text: Look.tr("Remove the disk safely"); strong: true; onClicked: win.ejected = win.backend.eject(win.chosen.path) }
                    Choice { objectName: "ok"; text: "OK"; onClicked: { win.ejected = false; win.backend.clear() } }
                }
            }

            Part {
                visible: !win.busy && !win.over && !win.back
                Title { text: Look.tr("Back up your files") }
                Note { text: (win.backend.last ? Look.tr("Last backup: ") + win.backend.last + ". " : Look.tr("There is no backup yet. ")) + Look.tr("Your files are copied to a USB disk. Older versions of changed files stay there, and nothing is ever removed.") }
                Note { visible: !win.backend.disks.length; text: Look.tr("Plug in a USB disk. It shows up here by itself."); color: Look.text }
                Flow {
                    width: parent.width; spacing: 8
                    Repeater { model: win.backend.disks; Choice { required property var modelData; objectName: "disk"; text: modelData.name + "  ·  " + modelData.text; chosen: win.chosen !== null && win.chosen.path === modelData.path; onClicked: win.disk = modelData.path } }
                }
                Txt { text: Look.tr("What to copy"); topPadding: 6; font.weight: Font.DemiBold }
                Flow {
                    width: parent.width; spacing: 8
                    Repeater { model: win.backend.folders; Choice { required property var modelData; objectName: "folder"; text: (modelData.on ? "✓  " : "") + modelData.name; chosen: modelData.on; onClicked: win.backend.include(modelData.name, !modelData.on) } }
                }
                Item { width: 1; height: 4 }
                Row {
                    spacing: 8
                    Choice { objectName: "copy"; text: Look.tr("Back up now"); strong: true; enabled: win.chosen !== null; onClicked: win.backend.copy(win.chosen.path) }
                    Choice { objectName: "back"; visible: win.chosen !== null && win.chosen.backups.length > 0; text: Look.tr("Put files back"); onClicked: win.back = true }
                    Choice { visible: win.chosen !== null && win.chosen.backups.length > 0; text: Look.tr("Look inside"); onClicked: win.backend.show(win.chosen.path) }
                }
            }

            Part {
                visible: win.back && !win.busy && !win.over
                Title { text: Look.tr("Put files back") }
                Note { text: Look.tr("Only files that are missing on this PC come back. Nothing you have now is overwritten. For an older version of one file, choose Look inside.") }
                Repeater {
                    model: win.chosen ? win.chosen.backups : []
                    Choice { required property string modelData; objectName: "from"; text: modelData; onClicked: { win.back = false; win.backend.restore(win.chosen.path, modelData) } }
                }
                Choice { text: Look.tr("Cancel"); onClicked: win.back = false }
            }

            Part {
                visible: !win.busy
                Title { text: Look.tr("Did an update go wrong?") }
                Note { text: Look.tr("The PC makes a snapshot of the system before and after every update. You can start from the one before it. Your own files stay as they are now.\n\n1.  Save your work and restart.\n2.  In the start menu, press the arrow down, open Snapshots, and choose the one from before the update.\n3.  Does it work again? Then choose Restore in the message that appears.") }
                Row {
                    spacing: 8
                    Choice { objectName: "restart"; text: Look.tr("Restart now"); onClicked: ask.show(Look.tr("Restart now?"), Look.tr("Save your work first. Apps can still ask you to save."), () => win.backend.restart()) }
                    Choice { text: Look.tr("All snapshots"); onClicked: win.backend.snapshots() }
                }
            }
        }
    }
    Ask { id: ask }
}
