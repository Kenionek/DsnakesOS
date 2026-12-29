import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasma5support as P5Support
import org.kde.plasma.plasmoid
import org.kde.plasma.workspace.dbus as DBus

// Connects QuickView to this PC, through the small helper dsnakesos-quick.
PlasmoidItem {
    id: root
    Plasmoid.icon: "dsnakes-sym-settings"
    toolTipMainText: texts.t.title
    toolTipSubText: "Win+A"
    hideOnWindowDeactivate: true
    preferredRepresentation: compactRepresentation
    property var now: ({})

    function ask(member, args, signature, done) {
        DBus.SessionBus.asyncCall({ service: "com.dsnakes.os.Quick", path: "/quick", iface: "com.dsnakes.os.Quick", member: member, arguments: args, signature: signature }, done, done)
    }
    function refresh() {
        ask("State", [], "", reply => { try { root.now = JSON.parse(reply.value !== undefined ? reply.value : reply) } catch (e) { } })
    }
    onExpandedChanged: if (expanded) refresh()
    Timer { interval: 3000; repeat: true; running: root.expanded; onTriggered: root.refresh() }

    P5Support.DataSource {
        id: programs
        engine: "executable"
        onNewData: source => disconnectSource(source)
    }

    compactRepresentation: MouseArea {
        property bool wasExpanded
        hoverEnabled: true
        activeFocusOnTab: true
        Accessible.name: texts.t.title
        Accessible.role: Accessible.Button
        onPressed: wasExpanded = root.expanded
        onClicked: root.expanded = !wasExpanded
        Kirigami.Icon {
            anchors.centerIn: parent
            width: Kirigami.Units.iconSizes.smallMedium; height: width
            source: "dsnakes-sym-settings"
            isMask: true
            color: Kirigami.Theme.textColor
            active: parent.containsMouse
        }
    }
    fullRepresentation: QuickView {
        focus: true
        dark: Kirigami.Theme.backgroundColor.hslLightness < 0.5
        accent: Kirigami.Theme.highlightColor
        now: root.now
        icon: Component { Kirigami.Icon { property var name; source: name; isMask: true; color: Kirigami.Theme.textColor } }
        Layout.minimumWidth: 380
        Layout.maximumWidth: 380
        Layout.preferredWidth: 380
        Layout.minimumHeight: implicitHeight
        Layout.preferredHeight: implicitHeight
        Layout.maximumHeight: implicitHeight
        onChange: (name, value) => root.ask("Set", [name, value], "ss", () => root.refresh())
        onOpen: command => { programs.connectSource(command); root.expanded = false }
        onDone: root.expanded = false
    }
    Texts { id: texts }
    Component.onCompleted: Plasmoid.activationTogglesExpanded = true
}
