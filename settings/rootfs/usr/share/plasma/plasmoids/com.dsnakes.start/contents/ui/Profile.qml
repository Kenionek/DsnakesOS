import QtQuick
import org.kde.plasma.workspace.dbus as DBus

// Asks our small helper for the saved DSnakes profile. Loaded separately, so
// the Start menu works without it.
QtObject {
    id: root
    property var profile: ({})
    function refresh() {
        DBus.SessionBus.asyncCall({ service: "com.dsnakes.os.Search", path: "/profile", iface: "com.dsnakes.os.Profile", member: "Get", arguments: [], signature: "" },
            reply => { try { root.profile = JSON.parse(reply.value !== undefined ? reply.value : reply) } catch (e) { root.profile = {} } },
            () => { root.profile = {} })
    }
    Component.onCompleted: refresh()
}
