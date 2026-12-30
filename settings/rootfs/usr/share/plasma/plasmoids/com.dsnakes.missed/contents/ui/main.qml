import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.notificationmanager as Manager
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
import org.kde.plasma.plasmoid

// Connects MissedView to the list of notifications that the desktop keeps.
PlasmoidItem {
    id: root
    Plasmoid.icon: "preferences-desktop-notification-bell"
    toolTipMainText: texts.t.title
    toolTipSubText: (fresh > 0 ? texts.t.missed.replace("#", fresh) + "\n" : "") + "Win+N"
    hideOnWindowDeactivate: true
    preferredRepresentation: compactRepresentation
    readonly property int fresh: history.unreadNotificationsCount
    property bool quiet: false
    property date since: new Date()

    Manager.Notifications {
        id: history
        showExpired: true
        showDismissed: true
        showJobs: false
        sortMode: Manager.Notifications.SortByDate
        groupMode: Manager.Notifications.GroupApplicationsFlat
        groupLimit: 3
        ignoreBlacklistDuringInhibition: true
        blacklistedDesktopEntries: chosen.historyBlacklistedApplications
        blacklistedNotifyRcNames: chosen.historyBlacklistedServices
        urgencies: Manager.Notifications.CriticalUrgency | Manager.Notifications.NormalUrgency | (chosen.lowPriorityHistory ? Manager.Notifications.LowUrgency : 0)
    }
    Manager.Settings { id: chosen }
    onExpandedChanged: {
        if (expanded) {
            since = history.lastRead
            quiet = chosen.notificationsInhibitedUntil.getTime() > Date.now()  // false when it isn't set
        } else {
            history.lastRead = undefined  // now
            history.collapseAllGroups()
        }
    }

    P5Support.DataSource {
        id: programs
        engine: "executable"
        onNewData: source => disconnectSource(source)
    }
    // Your alarms and reminders, read again each time you open the panel
    property var entries: []
    property string month: ""
    P5Support.DataSource {
        id: agenda
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source)
            if (source !== root.month) return  // an older question
            try { root.entries = JSON.parse(data.stdout) } catch (e) { root.entries = [] }
        }
    }

    compactRepresentation: MouseArea {
        property bool wasExpanded
        hoverEnabled: true
        activeFocusOnTab: true
        Accessible.name: root.toolTipMainText + " " + root.toolTipSubText
        Accessible.role: Accessible.Button
        onPressed: wasExpanded = root.expanded
        onClicked: root.expanded = !wasExpanded
        Kirigami.Icon {
            id: bell
            anchors.centerIn: parent
            width: Kirigami.Units.iconSizes.smallMedium; height: width
            source: "dsnakes-sym-bell"
            isMask: true
            color: Kirigami.Theme.textColor
            active: parent.containsMouse
        }
        Rectangle {
            visible: root.fresh > 0
            anchors { horizontalCenter: bell.right; verticalCenter: bell.top; horizontalCenterOffset: -2; verticalCenterOffset: 3 }
            width: Math.max(height, number.implicitWidth + 7); height: 15; radius: 8; color: Kirigami.Theme.highlightColor
            Text { id: number; anchors.centerIn: parent; text: root.fresh > 9 ? "9+" : root.fresh; color: "#08140a"; font { pixelSize: 10; weight: Font.Bold } }
        }
    }
    fullRepresentation: MissedView {
        focus: true
        dark: Kirigami.Theme.backgroundColor.hslLightness < 0.5
        accent: Kirigami.Theme.highlightColor
        model: history
        quiet: root.quiet
        since: root.since
        entries: root.entries
        onLook: (year, month) => {
            if (root.month) agenda.disconnectSource(root.month)
            root.month = "dsnakesos-agenda " + year + " " + (month + 1)
            agenda.connectSource(root.month)
        }
        onOpenEntry: id => {
            if (!/^(alarms|[0-9a-f]+)$/.test(id)) return
            programs.connectSource("dsnakesos-agenda open " + id)
            root.expanded = false
        }
        Component.onCompleted: today()
        Connections { target: root; function onExpandedChanged() { if (root.expanded) today() } }
        icon: Component { Kirigami.Icon { property var name; source: name; isMask: String(name).startsWith("dsnakes-sym-"); color: Kirigami.Theme.textColor } }
        Layout.minimumWidth: 400
        Layout.maximumWidth: 400
        Layout.preferredWidth: 400
        Layout.minimumHeight: implicitHeight
        Layout.preferredHeight: implicitHeight
        Layout.maximumHeight: implicitHeight
        onUse: (row, alive, app) => {
            if (alive) history.invokeDefaultAction(history.index(row, 0), Manager.Notifications.Close)
            else if (/^[A-Za-z0-9_][A-Za-z0-9._-]*$/.test(app)) programs.connectSource("kstart --application " + app)
            else return
            root.expanded = false
        }
        onRemove: row => history.close(history.index(row, 0))
        onClear: history.clear(Manager.Notifications.ClearExpired)
        onSettings: { programs.connectSource("systemsettings kcm_notifications"); root.expanded = false }
        onDone: root.expanded = false
    }
    Texts { id: texts }
    Component.onCompleted: Plasmoid.activationTogglesExpanded = true
}
