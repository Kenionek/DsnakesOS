import QtQuick
import org.kde.plasma.plasma5support as P5Support
import org.kde.taskmanager as TaskManager

// Says when moving would be a waste: on battery, or behind a window that
// fills the screen, which includes every full-screen game.
Item {
    id: watcher
    readonly property bool onBattery: power.data["AC Adapter"] !== undefined && power.data["AC Adapter"]["Plugged in"] === false
    property bool covered: false
    readonly property bool pause: onBattery || covered
    P5Support.DataSource { id: power; engine: "powermanagement"; connectedSources: ["AC Adapter"] }
    TaskManager.VirtualDesktopInfo { id: desktops }
    TaskManager.TasksModel {
        id: tasks
        groupMode: TaskManager.TasksModel.GroupDisabled
        filterByVirtualDesktop: true
        virtualDesktop: desktops.currentDesktop
        filterMinimized: false
        onDataChanged: later.restart()
        onCountChanged: later.restart()
    }
    Timer {
        id: later
        interval: 300
        onTriggered: {
            for (var i = 0; i < tasks.count; i++) {
                var at = tasks.makeModelIndex(i)
                if (!tasks.data(at, TaskManager.AbstractTasksModel.IsMinimized)
                    && (tasks.data(at, TaskManager.AbstractTasksModel.IsFullScreen) || tasks.data(at, TaskManager.AbstractTasksModel.IsMaximized))) {
                    watcher.covered = true
                    return
                }
            }
            watcher.covered = false
        }
    }
}
