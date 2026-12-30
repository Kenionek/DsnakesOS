import QtQuick

// The widget itself. Plain QtQuick, so tests can show it without Plasma.
Rectangle {
    id: today
    property alias gamesApi: source.gamesApi
    property alias newsApi: source.newsApi
    property alias language: source.language
    readonly property alias game: source.game
    readonly property alias stories: source.stories
    readonly property alias failed: source.failed
    property alias patience: source.patience
    readonly property alias loading: source.loading
    TodayData { id: source }
    property alias town: sky.town
    property alias place: sky.place
    property alias weatherApi: sky.api
    readonly property alias weather: sky.now
    Weather { id: sky }
    signal opened(string url)
    property string note       // the text of the note you put on the desktop
    property string noteColour
    signal noteOpened
    readonly property var paint: ({ green: "#4caf50", yellow: "#e8b93f", red: "#ef5a6f", blue: "#3d9be9", purple: "#b06af0" })

    readonly property var texts: ({
        en: { game: "Game of the day", play: "Play", news: "DSnakes News", all: "All news", wait: "Loading…", off: "Can't reach the DSnakes Network. Trying again soon." },
        nl: { game: "Spel van de dag", play: "Spelen", news: "DSnakes Nieuws", all: "Al het nieuws", wait: "Laden…", off: "DSnakes Network is niet bereikbaar. We proberen het zo opnieuw." },
        de: { game: "Spiel des Tages", play: "Spielen", news: "DSnakes News", all: "Alle News", wait: "Wird geladen…", off: "DSnakes Network ist nicht erreichbar. Neuer Versuch in Kürze." },
        fr: { game: "Jeu du jour", play: "Jouer", news: "DSnakes News", all: "Toutes les infos", wait: "Chargement…", off: "DSnakes Network est injoignable. Nouvel essai bientôt." },
        es: { game: "Juego del día", play: "Jugar", news: "DSnakes News", all: "Todas las noticias", wait: "Cargando…", off: "No se puede conectar con DSnakes Network. Reintentando pronto." },
        pl: { game: "Gra dnia", play: "Graj", news: "DSnakes News", all: "Wszystkie wiadomości", wait: "Ładowanie…", off: "Brak połączenia z DSnakes Network. Wkrótce spróbujemy ponownie." }
    })
    readonly property alias siteLanguage: source.siteLanguage
    readonly property var t: texts[siteLanguage]

    function open(url) { opened(url); Qt.openUrlExternally(url) }


    property bool dark: true
    property color accent: "#4caf50"
    readonly property color ink: dark ? "#ecefed" : "#12160f"
    readonly property color soft: dark ? "#a0a8a3" : "#565f56"
    function veil(a) { return dark ? Qt.rgba(1, 1, 1, a) : Qt.rgba(0, 0.08, 0.03, a) }
    color: dark ? "#c7141a17" : "#d9f6faf7"
    radius: 22
    border { color: today.veil(0.1); width: 1 }
    clip: true

    component Button: Rectangle {
        property alias text: label.text
        signal clicked
        width: label.implicitWidth + 28; height: 34; radius: 17
        color: area.containsMouse ? Qt.lighter(today.accent, 1.12) : today.accent
        Text { id: label; anchors.centerIn: parent; color: "#08140a"; font { pixelSize: 14; bold: true } }
        MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: parent.clicked() }
    }

    Column {
        id: column
        anchors { fill: parent; margins: 18 }
        spacing: 12

        Item {
            objectName: "weather"
            visible: today.weather !== null
            width: parent.width; height: 44
            Text { id: degrees; anchors.verticalCenter: parent.verticalCenter; text: today.weather ? today.weather.now + "°" : ""; color: today.ink; font { pixelSize: 34; weight: Font.DemiBold } }
            Column {
                anchors { left: degrees.right; leftMargin: 12; right: parent.right; verticalCenter: parent.verticalCenter }
                spacing: 2
                Text { width: parent.width; elide: Text.ElideRight; textFormat: Text.PlainText; color: today.ink; font.pixelSize: 14; text: today.weather ? sky.words[today.siteLanguage][today.weather.kind] + " · " + today.town : "" }
                Text { width: parent.width; elide: Text.ElideRight; textFormat: Text.PlainText; color: today.soft; font.pixelSize: 12; text: today.weather ? "↑ " + today.weather.high + "°  ↓ " + today.weather.low + "°  ☂ " + today.weather.rain + "%  ·  Open-Meteo.com" : "" }
            }
        }

        Rectangle {
            visible: today.game !== null
            width: parent.width; height: 72; radius: 16; color: today.veil(0.07)
            Image {
                id: gameLogo
                // A game we don't know yet has no picture of its own
                readonly property bool known: today.game !== null && today.game.name !== today.game.id
                source: known ? "../../../../../icons/hicolor/scalable/apps/dsnakes-game-" + today.game.id + ".svg" : "../images/games.png"
                sourceSize: known ? Qt.size(104, 104) : undefined
                height: 52; width: 52; fillMode: Image.PreserveAspectFit; mipmap: true
                anchors { left: parent.left; leftMargin: 10; verticalCenter: parent.verticalCenter }
            }
            Column {
                anchors { left: gameLogo.right; right: play.left; leftMargin: 10; rightMargin: 10; verticalCenter: parent.verticalCenter }
                spacing: 3
                Text { text: today.t.game; textFormat: Text.PlainText; color: today.soft; font.pixelSize: 13 }
                Text { text: today.game ? today.game.name : ""; textFormat: Text.PlainText; color: today.ink; font { pixelSize: 18; bold: true } width: parent.width; elide: Text.ElideRight }
            }
            Button {
                id: play
                anchors { right: parent.right; rightMargin: 14; verticalCenter: parent.verticalCenter }
                text: today.t.play
                onClicked: today.open("https://games.dsnakes.com/" + today.game.id + ".html")
            }
        }

        Rectangle {
            objectName: "note"
            visible: today.note.trim() !== ""
            width: parent.width; height: Math.min(noteText.implicitHeight, 132) + 24; radius: 16
            color: noteArea.containsMouse ? today.veil(0.11) : today.veil(0.07)
            Rectangle { x: 10; y: 12; width: 4; height: parent.height - 24; radius: 2; color: today.paint[today.noteColour] || today.accent }
            Text {
                id: noteText
                anchors { left: parent.left; right: parent.right; top: parent.top; leftMargin: 26; rightMargin: 14; topMargin: 12 }
                height: 132; textFormat: Text.PlainText; wrapMode: Text.Wrap; maximumLineCount: 7; elide: Text.ElideRight
                color: today.ink; font.pixelSize: 14
                text: today.note.trim().replace(/^\s*- \[ \] /gm, "○  ").replace(/^\s*- \[[xX]\] /gm, "✓  ").replace(/^#+ /gm, "")
            }
            MouseArea { id: noteArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: today.noteOpened() }
        }

        Text { text: today.failed && today.stories.length === 0 ? "DSnakes Network" : today.t.news; textFormat: Text.PlainText; color: today.ink; font { pixelSize: 17; weight: Font.DemiBold } }

        Text {
            visible: today.stories.length === 0
            width: parent.width; wrapMode: Text.WordWrap; color: today.soft; font.pixelSize: 14; textFormat: Text.PlainText
            text: today.failed && today.loading === 0 ? today.t.off : today.t.wait
        }

        // No headlines: still a way in
        Repeater {
            model: today.failed && today.stories.length === 0 ? [["Games", "games"], ["Social", "social"], ["News", "news"], ["Search", "search"]] : []
            Rectangle {
                id: link
                required property var modelData
                objectName: "link"
                width: column.width; height: 60; radius: 16
                color: linkArea.containsMouse ? today.veil(0.11) : today.veil(0.07)
                Image { x: 12; anchors.verticalCenter: parent.verticalCenter; width: 40; height: 40; mipmap: true; source: "../../../../../icons/hicolor/128x128/apps/dsnakes-" + link.modelData[1] + ".png" }
                Text { x: 66; anchors.verticalCenter: parent.verticalCenter; text: "DSnakes " + link.modelData[0]; textFormat: Text.PlainText; color: today.ink; font.pixelSize: 15 }
                MouseArea { id: linkArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: today.open("https://" + link.modelData[1] + ".dsnakes.com/") }
            }
        }

        Repeater {
            model: today.stories
            Rectangle {
                id: row
                required property var modelData
                readonly property bool fits: y + height <= column.height - 30
                opacity: fits ? 1 : 0
                width: column.width; height: headline.height + 14; radius: 12
                color: hover.containsMouse ? today.veil(0.08) : "transparent"
                Text {
                    id: headline
                    anchors { left: parent.left; right: parent.right; margins: 7; verticalCenter: parent.verticalCenter }
                    text: row.modelData.title; textFormat: Text.PlainText
                    color: today.ink; font.pixelSize: 14; wrapMode: Text.WordWrap; maximumLineCount: 2; elide: Text.ElideRight
                }
                MouseArea {
                    id: hover
                    anchors.fill: parent; enabled: row.fits; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                    onClicked: today.open("https://news.dsnakes.com/story.html?id=" + row.modelData.id + "&lang=" + today.siteLanguage)
                }
            }
        }
    }
    Text {
        visible: today.stories.length > 0
        anchors { right: parent.right; bottom: parent.bottom; rightMargin: 18; bottomMargin: 12 }
        text: today.t.all + " →"; textFormat: Text.PlainText; color: today.dark ? Qt.lighter(today.accent, 1.3) : Qt.darker(today.accent, 1.25); font.pixelSize: 13
        MouseArea { anchors { fill: parent; margins: -6 } cursorShape: Qt.PointingHandCursor; onClicked: today.open("https://news.dsnakes.com/?lang=" + today.siteLanguage) }
    }
}
