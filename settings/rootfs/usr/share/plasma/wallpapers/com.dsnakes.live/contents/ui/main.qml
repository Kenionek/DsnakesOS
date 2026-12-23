import QtQuick
import org.kde.plasma.plasmoid

WallpaperItem {
    id: root
    Ribbons {
        anchors.fill: parent
        colours: root.configuration.Colours
        speed: root.configuration.Speed / 100
        // Without the watcher (a module that is missing) it just keeps moving
        moving: !(watcher.item && watcher.item.pause)
    }
    Loader { id: watcher; source: "Watcher.qml" }
}
