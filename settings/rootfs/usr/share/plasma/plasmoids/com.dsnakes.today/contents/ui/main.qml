import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid

PlasmoidItem {
    id: root
    Plasmoid.icon: "dsnakes"
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: Plasmoid.formFactor === PlasmaCore.Types.Planar ? fullRepresentation : compactRepresentation
    toolTipMainText: "DSnakes Today"

    fullRepresentation: Today {
        dark: Kirigami.Theme.backgroundColor.hslLightness < 0.5
        town: Plasmoid.configuration.town || ""
        place: Plasmoid.configuration.place || ""
        accent: Kirigami.Theme.highlightColor
        Layout.minimumWidth: 260
        Layout.minimumHeight: 240
        Layout.preferredWidth: 380
        Layout.preferredHeight: 460
    }
}
