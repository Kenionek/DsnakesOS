import QtQuick
import QtQuick.Layouts
import org.kde.coreaddons as KCoreAddons
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid
import org.kde.plasma.private.kicker as Kicker
import "../../../com.dsnakes.today/contents/ui" as Dsnakes

// Connects StartView to the real apps, search and power actions.
PlasmoidItem {
    id: root
    Plasmoid.icon: "dsnakes"
    toolTipMainText: "Start"
    toolTipSubText: ""
    hideOnWindowDeactivate: true
    preferredRepresentation: compactRepresentation

    property string query: ""
    property Kicker.RootModel apps: Kicker.RootModel {
        autoPopulate: false
        appletInterface: root
        flat: true
        sorted: true
        showSeparators: false
        showTopLevelItems: true
        showAllApps: true
        showAllAppsCategorized: false
        showRecentApps: false
        showRecentDocs: false
        showPowerSession: false
        showFavoritesPlaceholder: false
        Component.onCompleted: {
            favoritesModel.initForClient("com.dsnakes.start.favorites.instance-" + Plasmoid.id)
            if (!Plasmoid.configuration.favoritesReady) {
                // The list itself is in /usr/share/dsnakesos/xdg/kicker-extra-favoritesrc
                if (favoritesModel.count < 1) favoritesModel.portOldFavorites([])
                Plasmoid.configuration.favoritesReady = true
            }
            refresh()
        }
        onRefreshed: root.findAllApps()
        onCountChanged: root.findAllApps()
    }
    property var allApps: null
    function findAllApps() {
        for (var i = 0; i < apps.count; i++) {
            var m = apps.modelForRow(i)
            if (m && m.description === "KICKER_ALL_MODEL") { allApps = m; return }
        }
    }
    property Kicker.RunnerModel search: Kicker.RunnerModel {
        appletInterface: root
        mergeResults: true
        favoritesModel: root.apps.favoritesModel
        query: root.query
    }
    property Kicker.SystemModel power: Kicker.SystemModel { favoritesModel: root.apps.systemFavoritesModel }
    KCoreAddons.KUser { id: user }
    Loader { id: account; source: "Profile.qml" } // your DSnakes level, when signed in

    // Start an installed app by its desktop file name, through the same list
    // the menu shows, so it behaves exactly like clicking it there.
    function launch(desktopId) {
        if (!allApps) return
        for (var i = 0; i < allApps.count; i++) {
            var id = String(allApps.data(allApps.index(i, 0), Qt.UserRole + 3) || "") // FavoriteIdRole
            if (id.endsWith(desktopId)) { allApps.trigger(i, "", null); expanded = false; return }
        }
    }

    compactRepresentation: MouseArea {
        property bool wasExpanded
        hoverEnabled: true
        activeFocusOnTab: true
        Accessible.name: "Start"
        Accessible.role: Accessible.Button
        onPressed: wasExpanded = root.expanded
        onClicked: root.expanded = !wasExpanded
        Kirigami.Icon {
            anchors.fill: parent
            anchors.margins: 1
            source: "dsnakes"
            active: parent.containsMouse
        }
    }

    fullRepresentation: StartView {
        id: view
        focus: true
        dark: Kirigami.Theme.backgroundColor.hslLightness < 0.5
        accent: Kirigami.Theme.highlightColor
        Layout.minimumWidth: 660
        Layout.minimumHeight: 700
        Layout.preferredWidth: 660
        Layout.preferredHeight: 740
        Layout.maximumWidth: 660
        Layout.maximumHeight: 740
        pinned: root.apps.favoritesModel
        allApps: root.allApps
        results: root.search.count > 0 ? root.search.modelForRow(0) : null
        power: root.power
        userName: user.fullName || user.loginName
        userPicture: user.faceIconUrl
        profile: account.item ? account.item.profile : ({})
        icon: Component { Kirigami.Icon { property var name; source: name } }
        today: Dsnakes.TodayData {}
        onQueryChanged: root.query = query
        onDone: root.expanded = false
        onLaunch: id => root.launch(id)
        Connections {
            target: root
            function onExpandedChanged() { if (root.expanded) { view.reset(); if (account.item) account.item.refresh() } }
        }
    }

    // Right-click on Start, like Windows key + X
    Plasmoid.contextualActions: [
        PlasmaCore.Action { text: texts.t.settings; icon.name: "configure"; onTriggered: root.launch("dsnakesos-control.desktop") },
        PlasmaCore.Action { text: texts.t.tasks; icon.name: "utilities-system-monitor"; onTriggered: root.launch("org.kde.plasma-systemmonitor.desktop") },
        PlasmaCore.Action { text: texts.t.terminal; icon.name: "utilities-terminal"; onTriggered: root.launch("org.kde.konsole.desktop") },
        PlasmaCore.Action { text: texts.t.disks; icon.name: "partitionmanager"; onTriggered: root.launch("org.kde.partitionmanager.desktop") },
        PlasmaCore.Action { text: texts.t.commands; icon.name: "help-contents"; onTriggered: root.launch("dsnakesos-commands.desktop") }
    ]
    Texts { id: texts }

    Component.onCompleted: Plasmoid.activationTogglesExpanded = true
}
