import QtQuick
import QtQuick.Controls.Basic

// The hidden game: eat the diamonds.
ApplicationWindow {
    id: win
    required property var backend
    readonly property int cols: 24
    readonly property int rows: 16
    readonly property int cell: 34
    property var body: []
    property var food: ({ x: 0, y: 0 })
    property point way: Qt.point(1, 0)
    property var turns: [] // keys pressed faster than the snake moves
    property int score: 0
    property string state: "ready" // ready, play, pause, over
    width: cols * cell + 40; height: rows * cell + 104
    minimumWidth: width; maximumWidth: width; minimumHeight: height; maximumHeight: height
    visible: true
    title: Look.tr("Snake")
    color: Look.window

    function free(x, y) { return !body.some(p => p.x === x && p.y === y) }
    function feed() {
        do { food = { x: Math.floor(Math.random() * cols), y: Math.floor(Math.random() * rows) } } while (!free(food.x, food.y))
    }
    function start() {
        body = [{ x: 7, y: 8 }, { x: 6, y: 8 }, { x: 5, y: 8 }, { x: 4, y: 8 }]
        way = Qt.point(1, 0); turns = []; score = 0; state = "play"; feed()
    }
    function turn(x, y) {
        if (state === "ready" || state === "over") { start(); return }
        if (state === "pause") state = "play"
        var last = turns.length ? turns[turns.length - 1] : way
        if (last.x === -x || last.x === x && last.y === y || last.y === -y && x === 0) return // back into itself, or no change
        if (turns.length < 2) turns = turns.concat([Qt.point(x, y)])
    }
    function step() {
        if (turns.length) { way = turns[0]; turns = turns.slice(1) }
        var head = { x: (body[0].x + way.x + cols) % cols, y: (body[0].y + way.y + rows) % rows }
        var eats = head.x === food.x && head.y === food.y
        var rest = eats ? body : body.slice(0, -1)
        if (rest.some(p => p.x === head.x && p.y === head.y)) {
            state = "over"
            if (score > backend.best) backend.best = score
            return
        }
        body = [head].concat(rest)
        if (eats) { score += 1; if (body.length < cols * rows) feed(); else state = "over" }
    }
    onActiveChanged: if (!active && state === "play") state = "pause"
    Timer { interval: Math.max(62, 135 - win.score * 2); repeat: true; running: win.state === "play"; onTriggered: win.step() }

    Item {
        id: keys
        anchors.fill: parent
        focus: true
        Keys.onPressed: e => {
            var go = { [Qt.Key_Left]: [-1, 0], [Qt.Key_A]: [-1, 0], [Qt.Key_Right]: [1, 0], [Qt.Key_D]: [1, 0],
                       [Qt.Key_Up]: [0, -1], [Qt.Key_W]: [0, -1], [Qt.Key_Down]: [0, 1], [Qt.Key_S]: [0, 1] }[e.key]
            if (go) win.turn(go[0], go[1])
            else if (e.key === Qt.Key_Space || e.key === Qt.Key_Return) { if (win.state === "play") win.state = "pause"; else if (win.state === "pause") win.state = "play"; else win.start() }
            else if (e.key === Qt.Key_Escape) win.close()
            else return
            e.accepted = true
        }
        Row {
            x: 24; y: 18; spacing: 26
            Txt { text: Look.tr("Diamonds  ") + win.score; font { pixelSize: 17; weight: Font.DemiBold } }
            Txt { text: Look.tr("Best  ") + Math.max(win.score, win.backend.best); font.pixelSize: 17; color: Look.dim }
        }
        Txt { anchors { right: parent.right; rightMargin: 24 } y: 20; text: Look.tr("Arrows to steer · Space to pause"); font.pixelSize: 13; color: Look.dim }
        Rectangle {
            id: field
            x: 20; y: 60; width: win.cols * win.cell; height: win.rows * win.cell; radius: 18; color: Look.card
            Image { // the diamond
                x: win.food.x * win.cell + 3; y: win.food.y * win.cell + 3; width: win.cell - 6; height: win.cell - 6; visible: win.body.length > 0
                source: "diamond.png"; mipmap: true
                SequentialAnimation on scale { loops: Animation.Infinite; running: win.state === "play"; NumberAnimation { to: 1.14; duration: 420 } NumberAnimation { to: 1; duration: 420 } }
            }
            Repeater {
                model: win.body.length
                Rectangle {
                    id: part
                    required property int index
                    readonly property var at: win.body[index] || { x: 0, y: 0 }
                    readonly property real slim: index === 0 ? 0 : Math.max(0, index - win.body.length + 5) * 1.7 // thin tail
                    x: at.x * win.cell + slim; y: at.y * win.cell + slim
                    width: win.cell - 2 * slim; height: width; radius: index === 0 ? 11 : 9
                    color: index === 0 ? "#66d46f" : index % 2 ? "#3f9e4a" : "#4caf50"
                    Repeater {
                        model: part.index === 0 ? [-1, 1] : []
                        Rectangle {
                            required property var modelData
                            width: 9; height: 9; radius: 5; color: "#fff3a0"
                            x: part.width / 2 - 4.5 + win.way.x * 5 + win.way.y * 7 * modelData
                            y: part.height / 2 - 4.5 + win.way.y * 5 + win.way.x * 7 * modelData
                            Rectangle { anchors.centerIn: parent; width: 4; height: 4; radius: 2; color: "#0a140c" }
                        }
                    }
                }
            }
            Rectangle {
                visible: win.state !== "play"
                anchors.fill: parent; radius: 18; color: "#a0070c0a"
                Column {
                    anchors.centerIn: parent; spacing: 14
                    Image { anchors.horizontalCenter: parent.horizontalCenter; width: 120; height: 120; mipmap: true; sourceSize: Qt.size(256, 256); source: "image://icon/dsnakes"; visible: win.state === "ready" }
                    Txt { anchors.horizontalCenter: parent.horizontalCenter; color: "#ecefed"; font { pixelSize: 28; weight: Font.Bold } text: ({ ready: Look.tr("You found the hidden snake"), pause: Look.tr("Paused"), over: win.score && win.score >= win.backend.best ? Look.tr("New record: ") + win.score : Look.tr("Ouch! ") + win.score + (win.score === 1 ? Look.tr(" diamond") : Look.tr(" diamonds")) })[win.state] || "" }
                    Choice { anchors.horizontalCenter: parent.horizontalCenter; objectName: "play"; strong: true; text: ({ ready: Look.tr("Play"), pause: Look.tr("Go on"), over: Look.tr("Again") })[win.state] || ""; onClicked: { if (win.state === "pause") win.state = "play"; else win.start(); keys.forceActiveFocus() } }
                }
            }
        }
    }
}
