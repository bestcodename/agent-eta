import QtQuick

import org.kde.taskmanager as TaskManager

import "../code/logic.mjs" as Logic

// Raises the window a session runs in. A desktop Codex thread opens through its link in the Codex
// app, a Codex CLI uses its terminal's window and tab, and dsh focuses the browser window that shows the session.
// Any other session is matched by the pids agent-eta lists for it, its own and its ancestors',
// against the pid of every window, since a terminal or an IDE owns the window. Konsole owns all its
// windows in one process, so `agent-eta tab` first makes the session's tab current over D-Bus and
// reports the caption titles that pick its window. PhpStorm owns all its project windows in one
// process, so the project name picks among them. A tab in PhpStorm's terminal cannot be chosen from
// outside. A managed tmux session of another host carries that host, and `agent-eta attach --host`
// focuses or opens the terminal that runs its viewer over SSH.
Item {
    id: jumper

    // The Runner and the agent-eta command line, from main.qml.
    property var launcher
    property string command
    property var openUrl: url => Qt.openUrlExternally(url)

    // A tmux attach that failed, with the error agent-eta printed, for the footer.
    signal failed(string message)

    TaskManager.TasksModel {
        id: tasks
        groupMode: TaskManager.TasksModel.GroupDisabled
    }

    TaskManager.VirtualDesktopInfo {
        id: desktops
    }

    function windows() {
        const found = [];
        for (let i = 0; i < tasks.count; i++) {
            const index = tasks.makeModelIndex(i);
            if (!tasks.data(index, TaskManager.AbstractTasksModel.IsWindow)) {
                continue;
            }
            found.push({
                index: i,
                pid: tasks.data(index, TaskManager.AbstractTasksModel.AppPid),
                title: tasks.data(index, Qt.DisplayRole) || "",
                current: !!tasks.data(index, TaskManager.AbstractTasksModel.IsOnAllVirtualDesktops)
                    || Array.from(tasks.data(index, TaskManager.AbstractTasksModel.VirtualDesktops) || [])
                        .some(desktop => String(desktop) === String(desktops.currentDesktop)),
            });
        }
        return found;
    }

    function find(session, titles) {
        return Logic.pickWindow(windows(), session.pids || [], session.project_name || "", titles || []);
    }

    function raise(session, titles) {
        const index = find(session, titles);
        if (index >= 0) {
            tasks.requestActivate(tasks.makeModelIndex(index));
        }
    }

    // The window manager sees only the tab in front of a browser window, so a dsh page behind another tab stays
    // out of reach.
    function dshWindow(session) {
        if (!session.web_url || (session.key || "").startsWith("remote:")) return -1;
        return Logic.pickDshWindow(windows(), session.name || "");
    }

    function unavailableReason(session) {
        const target = Logic.codexNavigation(session);
        if (target && target.kind === "unavailable") return target.reason;
        if (target && target.kind === "url") return "";
        if (target && target.kind === "tmux") return launcher && command ? "" : qsTr("The session launcher is unavailable.");
        if (session.agent === "dsh") return dshWindow(session) >= 0 ? "" : qsTr("Bring the dsh tab to the front of its Firefox window.");
        return find(session) >= 0 ? "" : qsTr("The session's window is no longer available.");
    }

    function canJump(session) {
        return unavailableReason(session) === "";
    }

    function jump(session) {
        if (session.agent === "dsh") {
            const index = dshWindow(session);
            if (index < 0) return false;
            tasks.requestActivate(tasks.makeModelIndex(index));
            return true;
        }
        if (!canJump(session)) return false;
        const target = Logic.codexNavigation(session);
        if (target && target.kind === "url") {
            return openUrl(target.url);
        }
        if (target && target.kind === "tmux") {
            const attach = command + " attach " + Logic.shellQuote(Logic.attachSource(session)) + " --json"
                + (target.host ? " --host " + Logic.shellQuote(target.host) : "");
            launcher.run(attach, (code, stdout, stderr) => {
                if (code !== 0) {
                    jumper.failed((stderr || "").trim());
                    return;
                }
                try {
                    const result = JSON.parse(stdout);
                    if (Array.isArray(result.pids)) raise({pids: result.pids, project_name: target.host ? "" : session.project_name}, []);
                } catch (_) {}
            });
            return true;
        }
        // Outside Konsole the tab call fails fast and the jump runs on pids and the project name.
        const tab = launcher && command ? Logic.tabCommand(command, session.pids) : "";
        if (!tab) {
            raise(session, []);
            return true;
        }
        launcher.run(tab, (code, stdout) => raise(session, Logic.tabTitles(code, stdout)));
        return true;
    }
}
