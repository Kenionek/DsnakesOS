import QtQuick
import QtQuick.Controls.Basic

Switch {
    id: toggle
    property bool busy: false
    padding: 0
    width: 48; height: 27
    enabled: !busy
    indicator: Rectangle {
        width: 48; height: 27; radius: 14; opacity: toggle.busy ? 0.5 : 1
        color: toggle.checked ? Look.accent : Look.track
        border { width: toggle.activeFocus ? 2 : 0; color: "white" }
        Rectangle { x: toggle.checked ? 24 : 3; y: 3; width: 21; height: 21; radius: 11; color: "white"; Behavior on x { NumberAnimation { duration: 120 } } }
    }
}
