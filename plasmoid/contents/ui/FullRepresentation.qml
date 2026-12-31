import QtQuick
import QtQuick.Layouts
import QtQuick.Dialogs

import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PlasmaComponents3
import org.kde.plasma.extras as PlasmaExtras
import org.kde.kirigami as Kirigami

import "../code/logic.mjs" as Logic

// The popup. Sessions come in agent-eta's own order and sections, the ones that need you first and
// stopped and dormant ones independently folded away, followed by every monitored account, split
// into those with room left and blocked ones. The usage block and both parts fold by their headers.
PlasmaExtras.Representation {
    id: full

    readonly property var groups: Logic.groupSessions(root.listing, root.showDormant, root.showStopped)
    readonly property var usage: Logic.usageGroups(root.listing)
    readonly property string dormantAfter: Logic.formatDuration(root.listing ? root.listing.labels.dormant_after : 0)
    readonly property real now: root.listing ? root.listing.now : Date.now() / 1000

    Layout.minimumWidth: Kirigami.Units.gridUnit * 24
    Layout.minimumHeight: Kirigami.Units.gridUnit * 14
    Layout.preferredWidth: Kirigami.Units.gridUnit * 30
    Layout.preferredHeight: Kirigami.Units.gridUnit * 32
    Layout.maximumWidth: Kirigami.Units.gridUnit * 60
    Layout.maximumHeight: Kirigami.Units.gridUnit * 60

    header: PlasmaExtras.PlasmoidHeading {
        RowLayout {
            anchors.fill: parent

            PlasmaExtras.Heading {
                Layout.fillWidth: true
                level: 4
                text: root.failure ? i18n("agent-eta failed") : root.summary.headline
                elide: Text.ElideRight
                textFormat: Text.PlainText
            }
            PlasmaComponents3.ToolButton {
                icon.name: "view-refresh"
                display: PlasmaComponents3.AbstractButton.IconOnly
                text: i18n("Refresh")
                visible: !root.inPanel
                onClicked: root.refresh()
                PlasmaComponents3.ToolTip.text: text
                PlasmaComponents3.ToolTip.visible: hovered
            }
            PlasmaComponents3.ToolButton {
                icon.name: "configure"
                display: PlasmaComponents3.AbstractButton.IconOnly
                text: i18n("Configure…")
                visible: !root.inPanel
                onClicked: Plasmoid.internalAction("configure").trigger()
                PlasmaComponents3.ToolTip.text: text
                PlasmaComponents3.ToolTip.visible: hovered
            }
        }
    }

    footer: PlasmaExtras.PlasmoidHeading {
        position: PlasmaComponents3.ToolBar.Footer

        PlasmaComponents3.Label {
            anchors.fill: parent
            text: root.actionFailure ? root.actionFailure
                : root.failure && root.updatedAt ? i18n("%1 · showing %2", root.failure, Qt.formatTime(new Date(root.updatedAt), "HH:mm:ss"))
                : root.failure ? root.failure
                : root.updatedAt ? i18n("Updated %1", Qt.formatTime(new Date(root.updatedAt), "HH:mm:ss"))
                : i18n("Loading…")
            elide: Text.ElideRight
            textFormat: Text.PlainText
            font: Kirigami.Theme.smallFont
            opacity: 0.7
        }
    }

    PlasmaComponents3.ScrollView {
        id: scroll
        anchors.fill: parent
        // Rows only ever wrap or elide, so nothing needs a horizontal bar. It showed anyway with the
        // content as wide as the view, which is QTBUG-83890, and Plasma's own Bluetooth applet works
        // around it the same way.
        PlasmaComponents3.ScrollBar.horizontal.policy: PlasmaComponents3.ScrollBar.AlwaysOff
        contentWidth: availableWidth - contentItem.leftMargin - contentItem.rightMargin

        ColumnLayout {
            width: scroll.availableWidth
            spacing: 0

            Repeater {
                model: full.groups

                delegate: ColumnLayout {
                    required property var modelData
                    Layout.fillWidth: true
                    spacing: 0

                    PlasmaExtras.ListSectionHeader {
                        Layout.fillWidth: true
                        text: modelData.title + " (" + modelData.count + ")"
                    }
                    PlasmaComponents3.ToolButton {
                        visible: modelData.section === Logic.DORMANT_SECTION
                        Layout.leftMargin: Kirigami.Units.largeSpacing
                        text: root.showDormant ? i18n("Hide dormant sessions") : i18n("Show sessions idle for more than %1", full.dormantAfter)
                        icon.name: root.showDormant ? "go-up" : "go-down"
                        onClicked: root.showDormant = !root.showDormant
                    }
                    PlasmaComponents3.ToolButton {
                        visible: modelData.section === Logic.STOPPED_SECTION
                        Layout.leftMargin: Kirigami.Units.largeSpacing
                        text: root.showStopped ? i18n("Hide stopped sessions") : i18n("Show sessions stopped until a limit resets")
                        icon.name: root.showStopped ? "go-up" : "go-down"
                        onClicked: root.showStopped = !root.showStopped
                    }
                    Repeater {
                        model: modelData.sessions

                        delegate: SessionRow {
                            required property var modelData
                            session: modelData
                            now: full.now
                            onMenuRequested: (session, task, item, x, y) => actions.show(session, task, item, x, y)
                        }
                    }
                }
            }

            // The usage block and its two sub-sections fold on a click on their header.
            FoldHeader {
                Layout.fillWidth: true
                visible: Plasmoid.configuration.showUsage && full.usage.length > 0
                text: i18n("Usage") + " (" + full.usage.length + ")"
                collapsed: Plasmoid.configuration.usageCollapsed
                onFoldRequested: Plasmoid.configuration.usageCollapsed = !Plasmoid.configuration.usageCollapsed
            }
            Repeater {
                model: Plasmoid.configuration.showUsage && !Plasmoid.configuration.usageCollapsed
                    ? Logic.usageSections(full.usage) : []

                delegate: ColumnLayout {
                    id: usageSection
                    required property var modelData
                    readonly property bool blocked: modelData.key === "blocked"
                    readonly property bool collapsed: blocked ? Plasmoid.configuration.usageBlockedCollapsed
                        : Plasmoid.configuration.usageOpenCollapsed
                    Layout.fillWidth: true
                    spacing: 0

                    FoldHeader {
                        Layout.fillWidth: true
                        Layout.leftMargin: Kirigami.Units.largeSpacing
                        text: (usageSection.blocked ? i18n("Blocked") : i18n("Room left"))
                            + " (" + usageSection.modelData.groups.length + ")"
                        collapsed: usageSection.collapsed
                        onFoldRequested: {
                            if (usageSection.blocked) {
                                Plasmoid.configuration.usageBlockedCollapsed = !Plasmoid.configuration.usageBlockedCollapsed;
                            } else {
                                Plasmoid.configuration.usageOpenCollapsed = !Plasmoid.configuration.usageOpenCollapsed;
                            }
                        }
                    }
                    Repeater {
                        model: usageSection.collapsed ? [] : usageSection.modelData.groups

                        delegate: UsageRow {
                            required property var modelData
                            Layout.fillWidth: true
                            Layout.leftMargin: Kirigami.Units.largeSpacing
                            Layout.rightMargin: Kirigami.Units.largeSpacing
                            Layout.bottomMargin: Kirigami.Units.largeSpacing
                            group: modelData
                            now: full.now
                            fade: Plasmoid.configuration.blendYellow ? Plasmoid.configuration.blendWidth / 100 : 0
                            yellow: Plasmoid.configuration.yellowWidth / 100
                            timeLabels: Plasmoid.configuration.showUsageTimeLabels
                            onAccountActionRequested: (action, account) => root.accountAction(action, account)
                            onMenuRequested: (account, item, x, y) => accountMenu.show(account, item, x, y)
                        }
                    }
                }
            }
        }
    }

    FolderDialog {
        id: folderDialog
        property var account: null
        property string action: "launch"
        property bool launchInCli: true
        function show(account, action, launchInCli) {
            this.account = account;
            this.action = action;
            this.launchInCli = launchInCli === undefined ? Plasmoid.configuration.launchInCli : launchInCli;
            open();
        }
        title: action === "launch" ? i18n("New session in…") : i18n("Default session directory")
        onAccepted: {
            const path = Logic.folderPath(selectedFolder);
            if (path !== null) root.accountAction(action, account, path, null, launchInCli);
            else root.actionFailure = i18n("Choose a local directory");
        }
    }

    PlasmaExtras.Menu {
        id: accountMenu
        property var account: null
        readonly property bool alternateCli: !Plasmoid.configuration.launchInCli
        onStatusChanged: root.menuOpen = status !== PlasmaExtras.Menu.Closed
        function show(account, item, x, y) {
            if (!account) return;
            this.account = account;
            visualParent = item;
            root.menuOpen = true;
            open(x, y);
        }
        PlasmaExtras.MenuItem {
            text: i18n("New session in the default directory")
            onClicked: root.accountAction("launch", accountMenu.account)
        }
        PlasmaExtras.MenuItem {
            text: i18n("New session in…")
            onClicked: folderDialog.show(accountMenu.account, "launch")
        }
        PlasmaExtras.MenuItem {
            text: accountMenu.alternateCli ? i18n("New CLI session in the default directory")
                : i18n("New desktop session in the default directory")
            visible: !!accountMenu.account && accountMenu.account.provider === "codex"
            onClicked: root.accountAction("launch", accountMenu.account, null, null, accountMenu.alternateCli)
        }
        PlasmaExtras.MenuItem {
            text: accountMenu.alternateCli ? i18n("New CLI session in…") : i18n("New desktop session in…")
            visible: !!accountMenu.account && accountMenu.account.provider === "codex"
            onClicked: folderDialog.show(accountMenu.account, "launch", accountMenu.alternateCli)
        }
        PlasmaExtras.MenuItem {
            text: i18n("Set default directory…")
            onClicked: folderDialog.show(accountMenu.account, "default-directory")
        }
        PlasmaExtras.MenuItem {
            text: i18n("Log in")
            onClicked: root.accountAction("login", accountMenu.account)
        }
        PlasmaExtras.MenuItem {
            text: i18n("Move all sessions here")
            visible: !!accountMenu.account && accountMenu.account.provider === "claude" && accountMenu.account.can_remove
            onClicked: root.accountAction("handoff", accountMenu.account)
        }
        PlasmaExtras.MenuItem {
            text: i18n("Move all Codex sessions here")
            visible: !!accountMenu.account && accountMenu.account.provider === "claude"
            onClicked: root.accountAction("handoff", accountMenu.account, null, "codex")
        }
        PlasmaExtras.MenuItem {
            text: i18n("Move all Claude sessions here")
            visible: !!accountMenu.account && accountMenu.account.provider === "codex"
            onClicked: root.accountAction("handoff", accountMenu.account, null, "claude")
        }
    }

    PlasmaExtras.PlaceholderMessage {
        anchors.centerIn: parent
        width: parent.width - Kirigami.Units.gridUnit * 4
        visible: root.listing !== null && full.groups.length === 0 && !root.failure
        iconName: "chronometer"
        text: i18n("No agent sessions")
        explanation: i18n("Claude Code, Codex and local runs show up here while they run.")
    }

    PlasmaExtras.PlaceholderMessage {
        anchors.centerIn: parent
        width: parent.width - Kirigami.Units.gridUnit * 4
        visible: root.failure !== "" && root.listing === null
        iconName: "dialog-error"
        text: i18n("agent-eta failed")
        explanation: root.failure
    }

    PlasmaExtras.Menu {
        id: actions

        property var session: null
        property var task: null
        property bool jumpable: false

        onStatusChanged: root.menuOpen = status !== PlasmaExtras.Menu.Closed

        function show(session, task, item, x, y) {
            this.session = session;
            this.task = task;
            jumpable = jumper.canJump(session);
            visualParent = item;
            root.menuOpen = true;
            open(x, y);
        }

        PlasmaExtras.MenuItem {
            readonly property var navigation: Logic.codexNavigation(actions.session)
            text: navigation && navigation.kind === "unavailable" ? i18n("Jump unavailable: %1", navigation.reason)
                : navigation && navigation.kind === "url" ? i18n("Open thread in Codex")
                : actions.session && actions.session.agent === "dsh" ? i18n("Focus existing dsh window")
                : i18n("Jump to window")
            icon: "window"
            enabled: actions.jumpable
            onClicked: root.act("jump", actions.session, actions.task)
        }
        PlasmaExtras.MenuItem {
            text: i18n("Open in PhpStorm")
            icon: "document-open"
            visible: !!(actions.session && actions.session.project_root)
            onClicked: root.act("ide", actions.session, actions.task)
        }
        PlasmaExtras.MenuItem {
            text: i18n("Open folder")
            icon: "folder-open"
            visible: !!(actions.session && actions.session.cwd)
            onClicked: root.act("folder", actions.session, actions.task)
        }
        PlasmaExtras.MenuItem {
            text: actions.session && actions.session.agent === "codex" ? i18n("Copy thread link")
                : i18n("Copy resume command")
            icon: "edit-copy"
            visible: !!(actions.session && Logic.resumeCommand(actions.session))
            onClicked: root.act("copy", actions.session, actions.task)
        }
        PlasmaExtras.MenuItem {
            readonly property var handoff: Logic.handoffAction(actions.session, root.command)
            text: handoff ? handoff.text : ""
            icon: "go-next"
            visible: !!handoff
            enabled: !!handoff && handoff.enabled
            onClicked: root.act("handoff", actions.session, actions.task)
        }
        PlasmaExtras.MenuItem {
            text: i18n("Mark done")
            icon: "checkmark"
            visible: !!(actions.task && actions.task.source === "add")
            onClicked: root.act("done", actions.session, actions.task)
        }
    }
}
