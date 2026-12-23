pragma Singleton
import QtQuick

// Our windows follow the colours chosen for the whole desktop: light or dark,
// and the accent colour.
QtObject {
    id: look
    readonly property SystemPalette system: SystemPalette { }
    readonly property bool dark: system.window.hslLightness < 0.5
    function veil(a) { return dark ? Qt.rgba(1, 1, 1, a) : Qt.rgba(0, 0.08, 0.03, a) }
    readonly property color window: system.window
    readonly property color side: Qt.tint(system.window, veil(0.028))
    readonly property color popup: dark ? Qt.tint(system.window, veil(0.08)) : "#ffffff"
    readonly property color text: system.windowText
    readonly property color dim: Qt.alpha(system.windowText, dark ? 0.64 : 0.68)
    readonly property color card: veil(0.052)
    readonly property color hover: veil(0.115)
    readonly property color press: veil(0.17)
    readonly property color track: veil(0.22)
    readonly property color accent: system.highlight
    readonly property color accentHover: Qt.lighter(system.highlight, 1.12)
    readonly property color accentSoft: Qt.alpha(system.highlight, 0.16)
    readonly property color onAccent: system.highlight.hslLightness > 0.42 ? "#08140a" : "#ffffff"
    readonly property color good: dark ? "#6fd474" : "#2e7d32"
}
