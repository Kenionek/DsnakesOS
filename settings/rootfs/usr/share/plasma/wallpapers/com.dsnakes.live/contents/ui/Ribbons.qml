import QtQuick

// The picture itself, in plain QtQuick so tests can show it. Five still images
// that slide past each other: hardly any work for the graphics card.
Rectangle {
    id: ribbons
    property string colours: "green"
    property real speed: 1
    property bool moving: true
    property real time: 0 // seconds of movement so far
    readonly property var grounds: ({ green: "#0a130f", neon: "#0e081a", ocean: "#071114", ice: "#0a0f18", light: "#ecf3ee" })
    readonly property string kind: grounds[colours] ? colours : "green"
    color: grounds[kind]
    clip: true
    // 25 steps a second is plenty for something this slow, and saves power
    Timer { interval: 40; repeat: true; running: ribbons.moving && ribbons.visible; onTriggered: ribbons.time += 0.04 * ribbons.speed }
    Repeater {
        model: 5
        Item {
            id: ribbon
            required property int index
            readonly property real lap: ribbons.width * 2
            // Each at its own pace, every other one the other way
            readonly property real shift: ribbons.time * ribbons.width * (0.006 + 0.0028 * index)
            x: index % 2 ? -(shift % lap) : (shift % lap) - lap
            y: ribbons.height * (0.27 + 0.018 * Math.sin(ribbons.time * (0.11 + 0.03 * index) + index * 1.7))
            width: lap * 2; height: ribbons.height * 0.78
            Repeater {
                model: 2
                Image { required property int index; x: index * ribbon.lap; width: ribbon.lap; height: ribbon.height; smooth: true; source: "../images/" + ribbons.kind + "/ribbon" + ribbon.index + ".png" }
            }
        }
    }
}
