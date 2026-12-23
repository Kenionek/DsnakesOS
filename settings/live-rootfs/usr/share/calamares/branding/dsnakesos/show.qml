import QtQuick 2.15

// Shown while DsnakesOS is being installed.
Rectangle {
    id: show
    color: "#141a17"
    property int current: 0
    property var slides: [
        ["Right where you expect it", "Start button and apps at the bottom, clock on the right. Double-click opens things, just like you're used to."],
        ["The DSnakes Network, built in", "Social, Games, News and Search are ready on the taskbar and in the Start menu."],
        ["Search from the Start menu", "Press the Windows key and type. Apps and files come first, DSnakes Search is one step below."],
        ["Many Windows apps work", "Double-click an .exe or .msi file to try it. Not every program runs, and games with strict anti-cheat often don't."],
        ["Your account is optional", "Everything works without one. Sign in later from the Start menu if you want your DSnakes notifications here."]
    ]
    function onActivate() { current = 0; timer.running = true }
    function onLeave() { timer.running = false }
    Timer { id: timer; interval: 12000; repeat: true; onTriggered: show.current = (show.current + 1) % show.slides.length }

    Column {
        anchors.centerIn: parent
        width: Math.min(parent.width - 96, 620)
        spacing: 18
        Image { source: "logo.png"; height: 170; fillMode: Image.PreserveAspectFit; anchors.horizontalCenter: parent.horizontalCenter }
        Text { text: show.slides[show.current][0]; color: "#81C784"; font.pixelSize: 28; font.bold: true; width: parent.width; wrapMode: Text.WordWrap; horizontalAlignment: Text.AlignHCenter }
        Text { text: show.slides[show.current][1]; color: "#E7ECE6"; font.pixelSize: 17; lineHeight: 1.3; width: parent.width; height: 74; wrapMode: Text.WordWrap; horizontalAlignment: Text.AlignHCenter }
        Row {
            spacing: 10; anchors.horizontalCenter: parent.horizontalCenter
            Repeater { model: show.slides.length; Rectangle { width: 9; height: 9; radius: 5; color: index === show.current ? "#4CAF50" : "#364339" } }
        }
    }
}
