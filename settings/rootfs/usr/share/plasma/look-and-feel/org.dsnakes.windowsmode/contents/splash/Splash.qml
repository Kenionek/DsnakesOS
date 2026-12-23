import QtQuick

// Between signing in and the desktop: the same snake as at start-up.
Rectangle {
    id: root
    property int stage
    color: "#070c0a"
    onStageChanged: {
        if (stage === 1) enter.start()
        else if (stage === 5) leave.start()
    }
    Item {
        id: content
        anchors.fill: parent
        opacity: 0
        // A window over the sheet of 90 pictures. AnimatedSprite would need
        // shaders, which not every graphics driver has this early.
        Item {
            id: snake
            property int frame: 0
            width: 300; height: 300; clip: true
            x: Math.round((parent.width - width) / 2); y: Math.round((parent.height - height) * 0.46)
            Image { source: "images/snake.png"; x: -(snake.frame % 10) * 300; y: -Math.floor(snake.frame / 10) * 300 }
            Timer { interval: 33; repeat: true; running: true; onTriggered: snake.frame = (snake.frame + 1) % 90 }
        }
    }
    OpacityAnimator { id: enter; target: content; from: 0; to: 1; duration: 350; easing.type: Easing.OutCubic }
    OpacityAnimator { id: leave; target: content; from: 1; to: 0; duration: 300; easing.type: Easing.InCubic }
}
