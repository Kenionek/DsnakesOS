import QtQuick

// Today's game and headlines, shared by the desktop widget and the Start menu.
// Only public pages are read; nothing about you or this PC is sent.
// (The weather is separate, and off until you choose a town: Weather.qml)
Item {
    id: data
    visible: false
    property string gamesApi: "https://games.dsnakes.com/api/v1"
    property string newsApi: "https://news.dsnakes.com/api/v1"
    property string language: Qt.locale().name.slice(0, 2)
    property var game: null
    property var stories: []
    property bool failed: false
    property int patience: 20000
    property int loading: 0
    property var open: []  // what we asked for and when: an answer that never comes counts as none
    readonly property string siteLanguage: ["en", "nl", "de", "fr", "es", "pl"].indexOf(language) >= 0 ? language : "en"
    readonly property var gameNames: ({
        snake: "DSnake Classic", pong: "DSnakes Pong", flappy: "Flappy Kenionek", tetris: "DSnakes Tetris",
        invaders: "Snake Invaders", whack: "Whack-a-Snake", "2048": "DSnakes 2048", breakout: "DSnakes Breakout",
        memory: "Memory Match", runner: "Snake Runner", reaction: "Reaction Strike", numberdrop: "Number Drop",
        eggburst: "Egg Burst", crossing: "DSnake Crossing", newsquiz: "News Quiz"
    })

    function get(url, done) {
        loading++
        var x = new XMLHttpRequest()
        x.onreadystatechange = function () {
            if (x.readyState !== XMLHttpRequest.DONE || !open.some(function (o) { return o.x === x })) return
            open = open.filter(function (o) { return o.x !== x })
            loading--
            var answer = null
            if (x.status === 200) { try { answer = JSON.parse(x.responseText) } catch (e) {} }
            if (!answer) console.warn("DSnakes Today: no usable answer from", url, "- status", x.status)
            done(answer)
        }
        x.open("GET", url)
        x.setRequestHeader("User-Agent", "DsnakesOS/0.2")
        open = open.concat([{ x: x, at: Date.now() }])
        x.send()
    }
    function refresh() {
        get(gamesApi + "/daily/today", function (d) {
            var id = d && d.challenge ? String(d.challenge.game_id) : ""
            // Only a plain id may become part of a web address
            if (/^[a-z0-9-]+$/i.test(id)) game = { id: id, name: gameNames[id] || id }
        })
        news("")
    }
    function news(sort) {
        get(newsApi + "/stories?pageSize=5&lang=" + siteLanguage + sort, function (d) {
            // Today's list can still be empty, in the night for example: then the latest ones
            if (d && Array.isArray(d.stories) && !d.stories.length && !sort) return news("&sort=latest")
            failed = !(d && Array.isArray(d.stories) && d.stories.length)
            if (!failed) stories = d.stories.slice(0, 5).map(function (s) {
                return { id: Number(s.id), title: String(s.title || "").replace(/\s+/g, " ").trim(), outlets: Array.isArray(s.outlets) ? s.outlets.length : 0 }
            })
            timer.interval = failed ? 60000 : 1800000
            timer.restart()
        })
    }
    Component.onCompleted: refresh()
    Timer { interval: 2000; repeat: true; running: data.loading > 0; onTriggered: data.open.forEach(function (o) { if (Date.now() - o.at > data.patience) o.x.abort() }) }
    Timer { id: timer; interval: 60000; onTriggered: data.refresh() }
}
