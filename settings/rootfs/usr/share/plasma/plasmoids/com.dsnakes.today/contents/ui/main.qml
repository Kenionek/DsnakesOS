import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
import org.kde.plasma.plasmoid

PlasmoidItem {
    id: root
    Plasmoid.icon: "dsnakes"
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: Plasmoid.formFactor === PlasmaCore.Types.Planar ? fullRepresentation : compactRepresentation
    toolTipMainText: "DSnakes Today"

    P5Support.DataSource {
        id: programs
        engine: "executable"
        onNewData: source => disconnectSource(source)
    }

    fullRepresentation: Today {
        dark: Kirigami.Theme.backgroundColor.hslLightness < 0.5
        town: Plasmoid.configuration.town || ""
        place: Plasmoid.configuration.place || ""
        note: Plasmoid.configuration.noteText || ""
        noteColour: Plasmoid.configuration.noteColour || ""
        // Only the name of the program: which note it is, the program knows itself
        onNoteOpened: programs.connectSource("dsnakesos-notes open-desktop")
        accent: Kirigami.Theme.highlightColor
        Layout.minimumWidth: 260
        Layout.minimumHeight: 240
        Layout.preferredWidth: 380
        Layout.preferredHeight: 460
    }
}
