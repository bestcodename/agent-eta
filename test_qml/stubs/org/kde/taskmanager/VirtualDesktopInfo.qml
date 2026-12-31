import QtQuick

// Stands in for libtaskmanager's VirtualDesktopInfo. TaskFixture says which desktop is in view.
QtObject {
    readonly property var currentDesktop: TaskFixture.currentDesktop
}
