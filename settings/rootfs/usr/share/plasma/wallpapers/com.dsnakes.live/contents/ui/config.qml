import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    property string cfg_Colours
    property int cfg_Speed
    QQC2.ComboBox {
        Kirigami.FormData.label: "Colours:"
        textRole: "name"; valueRole: "value"
        model: [{ name: "DSnakes green", value: "green" }, { name: "Neon", value: "neon" }, { name: "Ocean", value: "ocean" }, { name: "Diamond", value: "ice" }, { name: "Light", value: "light" }]
        Component.onCompleted: currentIndex = indexOfValue(cfg_Colours)
        onActivated: cfg_Colours = currentValue
    }
    QQC2.Slider { Kirigami.FormData.label: "Speed:"; from: 25; to: 300; value: cfg_Speed; onMoved: cfg_Speed = value }
}
