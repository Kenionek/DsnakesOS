import QtQuick
import QtQuick.Controls.Basic

ApplicationWindow {
    id: win
    required property var backend
    property string page: "home"
    property var picked: ({}) // names of apps ticked for installing
    readonly property var pickedNames: Object.keys(picked).filter(n => picked[n])
    property var checks: null
    property bool checking: false
    readonly property var pages: [
        { id: "home", title: Look.tr("Welcome"), icon: "dsnakes" },
        { id: "look", title: Look.tr("Your look"), icon: "preferences-desktop-theme" },
        { id: "packs", title: Look.tr("App packs"), icon: "package-x-generic" },
        { id: "apps", title: Look.tr("Get apps"), icon: "plasmadiscover" },
        { id: "games", title: Look.tr("Gaming"), icon: "input-gaming" },
        { id: "windows", title: Look.tr("Windows apps"), icon: "dsnakes-windows" },
        { id: "network", title: Look.tr("DSnakes Network"), icon: "dsnakes" },
        { id: "check", title: backend.live ? Look.tr("Will it work here?") : Look.tr("PC check-up"), icon: "security-high" },
        { id: "help", title: Look.tr("Help"), icon: "dsnakes-help" },
        { id: "new", title: Look.tr("What's new"), icon: "dsnakes" },
        { id: "about", title: Look.tr("About"), icon: "help-about" }
    ].filter(p => !backend.live || ["packs", "apps", "games", "windows"].indexOf(p.id) < 0)
    function items(id) { return (backend.pages.find(p => p.id === id) || { items: [] }).items.filter(i => i.title && i.title !== "DSnakes Hello") }
    function go(id) { page = id; flick.contentY = 0; if (id === "check" && !checks) check(); if (basket.wanted) backend.findInstalled(); pack = null }
    property int step: 0 // of the tour
    property var pack: null // the opened pack, and which of its sizes
    property int level: 0
    function pick(names, on) { var p = Object.assign({}, picked); names.forEach(n => p[n] = on && backend.installed.indexOf(n) < 0); picked = p }
    function openPack(p) { pack = p; level = 0; flick.contentY = 0 }
    function check() { checking = true; backend.checkup() }

    width: 1040; height: 740; minimumWidth: 860; minimumHeight: 560
    visible: true
    title: Look.tr("DSnakes Hello")
    color: Look.window
    Component.onCompleted: go(page)
    Shortcut { sequence: "Esc"; onActivated: win.close() }

    component Heading: Txt { width: parent.width; wrapMode: Text.WordWrap; font { pixelSize: 26; weight: Font.DemiBold } }
    component Sub: Txt { width: parent.width; wrapMode: Text.WordWrap; color: Look.dim }
    component Part: Txt { topPadding: 14; bottomPadding: 2; font { pixelSize: 16; weight: Font.DemiBold } }
    component Options: Row {
        id: options
        property string kind
        readonly property string last: win.backend.worn[kind] || ""
        spacing: 10
        Repeater {
            model: win.backend.looks[options.kind]
            Choice { required property var modelData; text: Look.tr(modelData.name); chosen: options.last === modelData.value; onClicked: win.backend.look(options.kind, modelData.value) }
        }
    }
    component Pictures: Grid {
        id: papers
        required property string kind
        readonly property string last: win.backend.worn[kind] || ""
        width: parent.width; columns: 5; spacing: 12
        Repeater {
            model: win.backend.looks[papers.kind]
            Item {
                id: paper
                required property var modelData
                width: (papers.width - 12 * (papers.columns - 1)) / papers.columns; height: width * 0.5625 + 28
                Image { width: parent.width; height: width * 0.5625; asynchronous: true; fillMode: Image.PreserveAspectCrop; source: "file:///usr/share/wallpapers/" + (paper.modelData.picture || paper.modelData.value) + "/contents/screenshot.jpg" }
                // Rounds the corners of the picture
                Rectangle { x: -6; y: -6; width: parent.width + 12; height: parent.width * 0.5625 + 12; radius: 20; color: "transparent"; border { width: 6; color: Look.window } }
                Rectangle { width: parent.width; height: width * 0.5625; radius: 14; color: "transparent"; border { width: papers.last === paper.modelData.value ? 3 : paperArea.containsMouse ? 2 : 1; color: papers.last === paper.modelData.value || paperArea.containsMouse ? Look.accent : Look.press } }
                Txt { anchors { bottom: parent.bottom; horizontalCenter: parent.horizontalCenter } text: Look.tr(paper.modelData.name); font.pixelSize: 13 }
                MouseArea { id: paperArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: win.backend.look(papers.kind, paper.modelData.value) }
            }
        }
    }
    component Settings: Column {
        id: group
        property string of
        width: parent.width; spacing: 6
        Repeater { model: win.items(group.of); Card { required property var modelData; width: group.width; backend: win.backend; ask: confirm; item: modelData } }
    }

    Rectangle {
        id: side
        width: 250; height: parent.height; color: Look.side
        Side {
            anchors { fill: parent; margins: 12; topMargin: 20; bottomMargin: 74 }
            model: win.pages; chosen: win.page
            onPicked: id => win.go(id)
        }
        Row {
            anchors { left: parent.left; bottom: parent.bottom; margins: 22 }
            spacing: 12
            Toggle { objectName: "greet"; checked: win.backend.greets; onToggled: win.backend.greets = checked; Accessible.name: Look.tr("Open when I sign in"); anchors.verticalCenter: parent.verticalCenter }
            Txt { text: Look.tr("Open when I sign in"); color: Look.dim; font.pixelSize: 13; anchors.verticalCenter: parent.verticalCenter }
        }
    }

    Flickable {
        id: flick
        anchors { left: side.right; right: parent.right; top: parent.top; bottom: basket.wanted ? basket.top : parent.bottom }
        contentHeight: body.item ? body.item.height + 56 : 0
        clip: true; boundsBehavior: Flickable.StopAtBounds
        ScrollBar.vertical: ScrollBar { }
        Loader {
            id: body
            x: 32; y: 28; width: flick.width - 64
            sourceComponent: ({ home: home, look: look, packs: win.pack ? onePack : allPacks, apps: apps, games: games, windows: windows, network: network, check: checkup, tour: tour, help: help, about: aboutPage, new: newPage })[win.page]
        }
    }

    Component {
        id: home
        Column {
            spacing: 16
            Rectangle {
                width: parent.width; height: 220; radius: 26
                gradient: Gradient {
                    orientation: Gradient.Horizontal
                    GradientStop { position: 0; color: "#12331d" }
                    GradientStop { position: 0.6; color: "#1c6b38" }
                    GradientStop { position: 1; color: "#3fa95c" }
                }
                Column {
                    anchors { left: parent.left; right: snake.left; leftMargin: 34; verticalCenter: parent.verticalCenter }
                    spacing: 10
                    Txt { width: parent.width; elide: Text.ElideRight; text: win.backend.live ? Look.tr("Welcome to DsnakesOS") : Look.tr("Hi ") + win.backend.about.user; color: "#ecefed"; font { pixelSize: 34; weight: Font.Bold } }
                    Txt { width: parent.width; wrapMode: Text.WordWrap; color: "#d5e8da"; text: win.backend.live ? Look.tr("You're trying it out. Nothing on this PC changes until you install it, and the clock follows your place after that.") : Look.tr("Your PC is ready. Set it up the way you like, in any order. You can always come back from the Start menu.") }
                    Choice {
                        text: win.backend.live ? Look.tr("Install DsnakesOS") : Look.tr("Choose your look"); strong: true
                        onClicked: win.backend.live ? win.backend.run("Install DsnakesOS") : win.go("look")
                    }
                    Choice { objectName: "tour"; visible: !win.backend.live; text: Look.tr("Take the tour"); onClicked: { win.step = 0; win.go("tour") } }
                    Choice { visible: win.backend.live; text: Look.tr("Will it work on this PC?"); onClicked: win.go("check") }
                }
                Image { id: snake; anchors { right: parent.right; rightMargin: 30; verticalCenter: parent.verticalCenter } width: 170; height: 170; mipmap: true; sourceSize: Qt.size(256, 256); source: "image://icon/dsnakes" }
            }
            Grid {
                id: tiles
                width: parent.width; columns: 3; spacing: 12
                Repeater {
                    model: [
                        { id: "look", icon: "preferences-desktop-theme", title: Look.tr("Your look"), text: Look.tr("Wallpaper, colour and taskbar") },
                        { id: "packs", icon: "package-x-generic", title: Look.tr("App packs"), text: Look.tr("For gamers, streamers, students and more") },
                        { id: "games", icon: "input-gaming", title: Look.tr("Gaming"), text: Look.tr("Steam, controllers and performance") },
                        { id: "windows", icon: "dsnakes-windows", title: Look.tr("Windows apps"), text: Look.tr("Use your .exe programs") },
                        { id: "network", icon: "dsnakes", title: Look.tr("DSnakes Network"), text: Look.tr("Social, games, news and your account") },
                        { id: "check", icon: "security-high", title: Look.tr("PC check-up"), text: Look.tr("Updates, space and safety") },
                        { id: "help", icon: "dsnakes-help", title: Look.tr("Help"), text: Look.tr("New here? Start with these") }
                    ].filter(t => win.pages.some(p => p.id === t.id)).slice(0, 6)
                    Rectangle {
                        id: tile
                        required property var modelData
                        width: (tiles.width - 24) / 3; height: 132; radius: 20
                        color: tileArea.containsMouse ? Look.hover : Look.card
                        Image { x: 20; y: 18; sourceSize: Qt.size(34, 34); source: "image://icon/" + tile.modelData.icon }
                        Column {
                            anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 20; bottomMargin: 16 }
                            Txt { text: tile.modelData.title; font.weight: Font.DemiBold }
                            Txt { width: parent.width; wrapMode: Text.WordWrap; text: tile.modelData.text; color: Look.dim; font.pixelSize: 13 }
                        }
                        MouseArea { id: tileArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: win.go(tile.modelData.id) }
                    }
                }
            }
            AboutPc { width: parent.width; about: win.backend.about; onSecret: win.backend.secret() }
        }
    }

    Component {
        id: tour
        Column {
            id: walk
            spacing: 14
            readonly property var stops: [
                { icon: "dsnakes", title: Look.tr("The Start menu"), text: Look.tr("Press the Windows key, or click the snake on the taskbar. Then just type: an app, a file, a setting, or a DSnakes game such as “tetris”. Your most used apps are pinned at the top.") },
                { icon: "system-file-manager", title: Look.tr("Your files"), text: Look.tr("The green folder on the taskbar opens your files. Documents, Pictures and Downloads are on the left, and so are USB sticks and other disks. There is no C: drive: everything of yours is under Home.") },
                { icon: "plasmadiscover", title: Look.tr("New apps"), text: Look.tr("Get apps from App packs, Get apps or the App store. You don't have to look for downloads on websites, and they update by themselves with the rest of the PC."), button: Look.tr("App store"), run: "App store" },
                { icon: "dsnakes-windows", title: Look.tr("Windows programs"), text: Look.tr("Double-click an .exe or .msi file and it opens. Not sure what to use instead of a program you know? Look it up."), button: Look.tr("Look it up"), run: "Find my Windows app" },
                { icon: "system-software-update", title: Look.tr("One button for updates"), text: Look.tr("Open Update in the Start menu now and then. It updates the system and your apps together, and never restarts the PC by itself."), button: Look.tr("Update"), run: "Install updates" },
                { icon: "dsnakes-backup", title: Look.tr("Keep your files safe"), text: Look.tr("Plug in a USB disk once in a while and make a backup. And if you are stuck, Help is always here and in the Start menu."), button: Look.tr("DSnakes Backup"), run: "Back up your files" }
            ]
            readonly property var stop: stops[win.step]
            Heading { text: Look.tr("A short tour") }
            Sub { text: Look.tr("Six things, two minutes. You can stop at any time.") }
            Rectangle {
                width: parent.width; height: stopText.height + 64; radius: 26; color: Look.card
                Image { id: picture; x: 32; y: 32; sourceSize: Qt.size(96, 96); source: "image://icon/" + walk.stop.icon }
                Column {
                    id: stopText
                    x: 160; y: 32; width: parent.width - 192; spacing: 12
                    Txt { objectName: "stop"; width: parent.width; wrapMode: Text.WordWrap; text: walk.stop.title; font { pixelSize: 21; weight: Font.DemiBold } }
                    Txt { width: parent.width; wrapMode: Text.WordWrap; lineHeight: 1.3; text: walk.stop.text }
                    Choice { objectName: "try"; visible: walk.stop.run !== undefined; text: walk.stop.button || ""; onClicked: win.backend.run(walk.stop.run) }
                }
            }
            Row {
                spacing: 10
                Choice { objectName: "tour-back"; enabled: win.step > 0; text: Look.tr("Back"); onClicked: win.step-- }
                Choice { objectName: "tour-next"; strong: true; text: win.step < walk.stops.length - 1 ? Look.tr("Next") : Look.tr("Done"); onClicked: win.step < walk.stops.length - 1 ? win.step++ : win.go("home") }
                Row {
                    anchors.verticalCenter: parent.verticalCenter; leftPadding: 10; spacing: 8
                    Repeater { model: walk.stops.length; Rectangle { required property int index; width: 8; height: 8; radius: 4; color: index === win.step ? Look.accent : Look.track } }
                }
            }
        }
    }

    Component {
        id: look
        Column {
            spacing: 10
            Heading { text: Look.tr("Your look") }
            Sub { text: Look.tr("Changes show right away. Settings > Personalise has everything else.") }
            Part { text: Look.tr("Theme") }
            Pictures { kind: "theme" }
            Part { text: Look.tr("Wallpaper") }
            Pictures { kind: "wallpaper" }
            Part { text: Look.tr("Moving wallpaper") }
            Options { kind: "live" }
            Part { text: Look.tr("Lock screen") }
            Options { kind: "lock" }
            Part { text: Look.tr("Screensaver") }
            Options { kind: "saver" }
            Part { text: Look.tr("Accent colour") }
            Row {
                id: accents
                readonly property string last: win.backend.worn.accent || ""
                spacing: 14
                Repeater {
                    model: win.backend.looks.accent
                    Rectangle {
                        id: dot
                        required property var modelData
                        objectName: "accent"
                        width: 42; height: 42; radius: 21; color: modelData.value
                        border { width: accents.last === modelData.value ? 3 : 0; color: Look.text }
                        Accessible.name: modelData.name; Accessible.role: Accessible.Button
                        MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: win.backend.look("accent", dot.modelData.value) }
                    }
                }
            }
            Part { text: Look.tr("Start button and taskbar icons") }
            Options { kind: "taskbar" }
            Part { text: Look.tr("Taskbar size") }
            Options { kind: "size" }
            Part { text: Look.tr("DSnakes Today on the desktop") }
            Options { kind: "today" }
            Part { text: Look.tr("Quick settings and notifications by the clock") }
            Options { kind: "quick" }
        }
    }

    Component {
        id: newPage
        Column {
            spacing: 10
            Heading { text: Look.tr("What's new") }
            Repeater {
                model: win.backend.whatsNew
                Column {
                    id: month
                    required property var modelData
                    width: parent.width; spacing: 8
                    Part { text: Look.tr(month.modelData.title) }
                    Repeater {
                        model: month.modelData.items
                        Rectangle {
                            id: piece
                            required property var modelData
                            objectName: "news"
                            width: parent.width; height: 72; radius: 16; color: Look.card
                            Image { x: 18; anchors.verticalCenter: parent.verticalCenter; sourceSize: Qt.size(36, 36); source: "image://icon/" + piece.modelData[0] }
                            Column {
                                anchors { left: parent.left; leftMargin: 72; right: parent.right; rightMargin: 16; verticalCenter: parent.verticalCenter }
                                Txt { text: Look.tr(piece.modelData[1]); font.weight: Font.DemiBold }
                                Txt { width: parent.width; elide: Text.ElideRight; text: Look.tr(piece.modelData[2]); color: Look.dim; font.pixelSize: 13 }
                            }
                        }
                    }
                }
            }
        }
    }

    Component {
        id: aboutPage
        Column {
            spacing: 10
            Row {
                spacing: 24; bottomPadding: 6
                Image { width: 200; height: 176; fillMode: Image.PreserveAspectFit; mipmap: true; source: "logo-os.png" }
                Column {
                    anchors.verticalCenter: parent.verticalCenter; spacing: 6
                    Txt { text: Look.tr("DsnakesOS"); font { pixelSize: 30; weight: Font.Bold } }
                    Txt { text: Look.tr("Free for everyone, made by DSnakes"); color: Look.dim }
                }
            }
            Repeater {
                model: [
                    { title: Look.tr("What is DSnakes?"), text: Look.tr("A gaming community that a group of friends started in 2012, with its own TeamSpeak server. Today it is also the DSnakes Network: Social to stay in touch, Games to play in your browser, News that shows every side of a story, and our own Search, Tools and Music. Kenionek runs it today."), links: [["dsnakes.com", "https://dsnakes.com/"], ["DSnakes Social", "https://social.dsnakes.com/"]] },
                    { title: Look.tr("What is DsnakesOS?"), text: Look.tr("A system for people who come from Windows, for gamers, and for people who make things. It works like you're used to, opens many Windows programs, and has the DSnakes Network built in. A DSnakes account is optional, and what you type in Start stays on this PC unless you choose to search with it."), links: [["Give feedback", "https://social.dsnakes.com/?feedback=os"]] },
                    { title: Look.tr("Built on CachyOS"), text: Look.tr("DsnakesOS stands on the work of others. The base is CachyOS, a fast system built on Arch Linux: the kernel, the installer, the hardware support and most updates come from there. The desktop is KDE Plasma, and Windows programs run with Wine. Thank you to everyone who makes these. DsnakesOS is a separate project: please don't ask the CachyOS team for help with it, ask us."), links: [["cachyos.org", "https://cachyos.org/"], ["archlinux.org", "https://archlinux.org/"], ["kde.org", "https://kde.org/"], ["winehq.org", "https://www.winehq.org/"]] }
                ]
                Rectangle {
                    id: story
                    required property var modelData
                    width: parent.width; height: telling.height + 44; radius: 20; color: Look.card
                    Column {
                        id: telling
                        x: 24; y: 22; width: parent.width - 48; spacing: 10
                        Txt { text: Look.tr(story.modelData.title); font { pixelSize: 18; weight: Font.DemiBold } }
                        Txt { width: parent.width; wrapMode: Text.WordWrap; lineHeight: 1.25; text: Look.tr(story.modelData.text || "") }
                        Row {
                            visible: story.modelData.links.length > 0; spacing: 8; topPadding: 4
                            Repeater { model: story.modelData.links
                                Choice { required property var modelData; objectName: "link"; text: modelData[0]; onClicked: Qt.openUrlExternally(modelData[1]) } }
                        }
                    }
                }
            }
        }
    }

    component AppTile: Rectangle {
        id: app
        property var info
        readonly property bool have: win.backend.installed.indexOf(info.name) >= 0
        readonly property bool on: win.picked[info.name] === true
        height: 68; radius: 16
        color: on ? Look.accentSoft : appArea.containsMouse && !have ? Look.hover : Look.card
        border { width: on || activeFocus ? 2 : 0; color: Look.accent }
        activeFocusOnTab: !have
        Accessible.name: info.name; Accessible.role: Accessible.CheckBox; Accessible.checked: on
        Keys.onSpacePressed: win.pick([info.name], !on)
        Image { x: 16; anchors.verticalCenter: parent.verticalCenter; sourceSize: Qt.size(34, 34); source: "image://icon/" + app.info.icon }
        Column {
            anchors { left: parent.left; leftMargin: 64; right: mark.left; rightMargin: 10; verticalCenter: parent.verticalCenter }
            Txt { width: parent.width; elide: Text.ElideRight; text: app.info.name }
            Txt { width: parent.width; wrapMode: Text.WordWrap; maximumLineCount: 2; elide: Text.ElideRight; text: Look.tr(app.info.text || ""); color: Look.dim; font.pixelSize: 12 }
        }
        Txt { id: mark; anchors { right: parent.right; rightMargin: 16; verticalCenter: parent.verticalCenter } text: app.have ? (app.info.web ? Look.tr("In Start") : Look.tr("Installed")) : app.on ? "✓" : ""; color: app.have ? Look.dim : Look.good; font.pixelSize: app.have ? 12 : 18 }
        MouseArea { id: appArea; anchors.fill: parent; hoverEnabled: true; enabled: !app.have; cursorShape: Qt.PointingHandCursor; onClicked: win.pick([app.info.name], !app.on) }
    }

    Component {
        id: allPacks
        Column {
            spacing: 10
            Heading { text: Look.tr("What do you use your PC for?") }
            Sub { text: Look.tr("Open a pack, take all of it or only what you like. You can use more than one."); bottomPadding: 6 }
            Grid {
                id: packs
                width: parent.width; columns: 2; spacing: 10
                Repeater {
                    model: win.backend.packs
                    Rectangle {
                        id: card
                        required property var modelData
                        objectName: "pack-" + modelData.id
                        width: (packs.width - 10) / 2; height: 92; radius: 20
                        color: cardArea.containsMouse ? Look.hover : Look.card
                        border { width: activeFocus ? 2 : 0; color: Look.accent }
                        activeFocusOnTab: true
                        Accessible.name: modelData.title; Accessible.role: Accessible.Button
                        Keys.onReturnPressed: win.openPack(modelData)
                        Image { x: 20; anchors.verticalCenter: parent.verticalCenter; sourceSize: Qt.size(44, 44); source: "image://icon/" + card.modelData.icon }
                        Column {
                            anchors { left: parent.left; leftMargin: 82; right: parent.right; rightMargin: 16; verticalCenter: parent.verticalCenter }
                            Txt { text: Look.tr(card.modelData.title); font { pixelSize: 16; weight: Font.DemiBold } }
                            Txt { width: parent.width; wrapMode: Text.WordWrap; text: Look.tr(card.modelData.text); color: Look.dim; font.pixelSize: 13 }
                        }
                        MouseArea { id: cardArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: win.openPack(card.modelData) }
                    }
                }
            }
        }
    }

    Component {
        id: onePack
        Column {
            id: opened
            readonly property var size: win.pack ? win.pack.levels[win.level] : { parts: [], text: "" }
            function names(which) { return [].concat(...size.parts.map(p => p[which])) }
            spacing: 10
            Item {
                width: parent.width; height: 44
                Choice { id: back; objectName: "back"; anchors.verticalCenter: parent.verticalCenter; text: "‹"; width: 44; Accessible.name: Look.tr("Back"); onClicked: win.openPack(null) }
                Txt { anchors { left: back.right; leftMargin: 16; verticalCenter: parent.verticalCenter } text: win.pack ? Look.tr(win.pack.title) : ""; font { pixelSize: 26; weight: Font.DemiBold } }
                Row {
                    anchors { right: parent.right; verticalCenter: parent.verticalCenter } spacing: 8
                    Choice { objectName: "recommended"; text: Look.tr("Choose recommended"); onClicked: { win.pick(opened.names("apps"), false); win.pick(opened.names("recommended"), true) } }
                    Choice { objectName: "all"; text: Look.tr("Choose all apps"); onClicked: win.pick(opened.names("apps"), true) }
                }
            }
            Row {
                visible: !!win.pack && win.pack.levels.length > 1; spacing: 8
                Repeater { model: win.pack ? win.pack.levels : []; Choice { required property var modelData; required property int index; objectName: "level" + index; text: Look.tr(modelData.title); chosen: win.level === index; onClicked: win.level = index } }
            }
            Sub { visible: text !== ""; text: Look.tr(opened.size.text || "") }
            Repeater {
                model: opened.size.parts
                Column {
                    id: part
                    required property var modelData
                    width: parent.width; spacing: 8
                    Part { text: Look.tr(part.modelData.title) }
                    Txt { visible: text !== ""; width: parent.width; wrapMode: Text.WordWrap; text: Look.tr(part.modelData.text || ""); color: Look.dim; font.pixelSize: 13 }
                    Grid {
                        id: tiles
                        width: parent.width; columns: 2; spacing: 8
                        Repeater { model: part.modelData.apps; AppTile { required property string modelData; objectName: "packed"; width: (tiles.width - 8) / 2; info: win.backend.offered[modelData] } }
                    }
                }
            }
        }
    }

    Component {
        id: apps
        Column {
            spacing: 10
            Heading { text: Look.tr("Get apps") }
            Sub { text: Look.tr("Tick what you want and install it all at once. Thousands more are in the App store.") }
            Repeater {
                model: win.backend.apps
                Column {
                    id: group
                    required property var modelData
                    width: parent.width; spacing: 8
                    Part { text: Look.tr(group.modelData.group) }
                    Grid {
                        id: grid
                        width: parent.width; columns: 2; spacing: 8
                        Repeater {
                            model: group.modelData.apps
                            AppTile { required property var modelData; objectName: "app"; width: (grid.width - 8) / 2; info: modelData }
                        }
                    }
                }
            }
        }
    }
    Rectangle {
        id: basket
        readonly property bool wanted: win.page === "apps" || win.page === "packs"
        visible: wanted
        anchors { left: side.right; right: parent.right; bottom: parent.bottom }
        height: 70; color: Look.side
        Txt { x: 32; anchors.verticalCenter: parent.verticalCenter; text: win.pickedNames.length ? win.pickedNames.length + (win.pickedNames.length === 1 ? Look.tr(" app chosen") : Look.tr(" apps chosen")) : Look.tr("Nothing chosen yet"); color: Look.dim }
        Row {
            anchors { right: parent.right; rightMargin: 32; verticalCenter: parent.verticalCenter } spacing: 10
            Choice { text: Look.tr("App store"); onClicked: win.backend.run("App store") }
            Choice { objectName: "install"; strong: true; enabled: win.pickedNames.length > 0; text: Look.tr("Install"); onClicked: { win.backend.install(win.pickedNames); win.picked = ({}) } }
        }
    }

    Component { id: games; Column { spacing: 10; Heading { text: Look.tr("Gaming") } Sub { text: Look.tr("Most Windows games on Steam run without any setup. Games with strict anti-cheat often don't: check yours first."); bottomPadding: 6 } Settings { of: "games" } } }
    Component { id: windows; Column { spacing: 10; Heading { text: Look.tr("Windows apps") } Sub { text: Look.tr("Most everyday programs work. Those with their own drivers usually don't."); bottomPadding: 6 } Settings { of: "windows" } } }
    Component { id: help; Column { spacing: 10; Heading { text: Look.tr("Help") } Sub { text: Look.tr("Short guides in plain language. They work without internet too."); bottomPadding: 6 } Settings { of: "help" } } }
    Component { id: network; Column { spacing: 10; Heading { text: Look.tr("DSnakes Network") } Sub { text: Look.tr("An account is optional. Everything on this PC works without one."); bottomPadding: 6 } Settings { of: "network" } } }

    Component {
        id: checkup
        Column {
            spacing: 8
            Heading { text: win.backend.live ? Look.tr("Will it work on this PC?") : Look.tr("PC check-up") }
            Sub { text: win.checking ? Look.tr("Looking at your PC…") : win.checks ? (win.checks.every(c => c.good) ? (win.backend.live ? Look.tr("This PC looks ready for DsnakesOS.") : Look.tr("Everything looks good.")) : (win.backend.live ? Look.tr("Look at these before you install.") : Look.tr("Some things could be better."))) : ""; bottomPadding: 8 }
            Repeater {
                model: win.checks || []
                Rectangle {
                    id: result
                    required property var modelData
                    objectName: "check"
                    width: parent.width; height: Math.max(64, resultText.height + 26); radius: 16; color: Look.card; opacity: win.checking ? 0.5 : 1
                    Rectangle {
                        x: 18; width: 30; height: 30; radius: 15; anchors.verticalCenter: parent.verticalCenter; color: result.modelData.good ? Look.accentSoft : "#33f59e0b"
                        Txt { anchors.centerIn: parent; text: result.modelData.good ? "✓" : "!"; color: result.modelData.good ? Look.good : "#fbbf24"; font.weight: Font.Bold }
                    }
                    Column {
                        id: resultText
                        anchors { left: parent.left; leftMargin: 66; right: fix.left; rightMargin: 14; verticalCenter: parent.verticalCenter }
                        Txt { text: Look.tr(result.modelData.title) }
                        Txt { width: parent.width; wrapMode: Text.WordWrap; text: Look.tr(result.modelData.text || ""); color: Look.dim; font.pixelSize: 13 }
                    }
                    Choice { id: fix; objectName: "fix"; visible: result.modelData.fix !== ""; width: visible ? 80 : 0; text: Look.tr("Fix"); anchors { right: parent.right; rightMargin: 16; verticalCenter: parent.verticalCenter } onClicked: win.backend.run(result.modelData.fix) }
                }
            }
            Item { width: 1; height: 6 }
            Choice { text: Look.tr("Check again"); enabled: !win.checking; onClicked: win.check() }
        }
    }

    Ask { id: confirm; objectName: "confirm" }
    Connections {
        target: win.backend
        function onMessage(text) { confirm.show(Look.tr("DSnakes Hello"), text, null) }
        function onChecked(rows) { win.checks = rows; win.checking = false }
    }
}
