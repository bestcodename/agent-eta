# TODO

Open work on agent-eta. Moved from the global TODO of
[bestcodename/ai](https://github.com/bestcodename/ai) on 2026-10-17, where this list was item 6 of the cross-project
priority.

1. (next) Check the widget's *Open thread in Codex* click visually. The desktop handler accepted the current
   thread's `codex://` link on 2026-10-14, but the click itself has not been watched yet
2. (low) Match a Codex task to its process through `CODEX_THREAD_ID` in `/proc/*/environ`. Only worth it if Codex
   entries whose process ended unpolled stay listed until they expire often enough to mislead, see
   [docs/agent-eta.md](docs/agent-eta.md) "Limits"
3. (medium to high, proposal) Add a web server and chat UI for Agent ETA. The original web modal was requested on
   2026-11-20. Re-estimate the expanded scope before implementation.
   - **Server and peers.** Add `agent-eta serve` on each workstation and install it as a `systemd --user` unit
     through `install.sh`. Provide live modal data from `list --json`, with modal parity including the declutter
     rules in #50. Each host owns its sessions. Add HTTP peer pulls alongside the existing SSH transport
     (`agent-eta list --json --local`, 8-second timeout, 60-second cache) so each instance can show all hosts.
     A server-only instance, for example on a VPS, can aggregate peers. Check whether existing dedupe keys
     suffice before synchronizing notification acknowledgements and dismissals.
   - **Session placement.** Support moving running sessions between hosts through the existing Agent ETA
     handoff workflow where supported. Transfer ownership on successful handoff. Allow a default starting
     host or an ordered list of preferred starting hosts for new sessions.
   - **KDE Plasma integration.** Integrate with the existing Plasma UI and optionally expose matching CLI
     entry points. Make the Agent ETA Plasma view available as both a full-screen web page and a side panel
     on the chat page.
   - **Chat workspace.** Use familiar multi-agent harness patterns with a chat page and chat tabs. Group
     related chats, including subagents, in the tab list or present them as a tree. Allow users to create
     folders, move and reorder tabs, and start new chats from controls in the tab list.
   - **Scoped view.** Provide a direct view pinned to one session, or, requested on 2026-12-10, to a
     selected set of sessions or to a filter such as folders, projects or other criteria. A view with more
     than one session shows tabs like the main window, limited to its scope; a single-session view keeps no
     tab list or in-view session switching. Support opening it beside the related Jira ticket in Firefox on a dedicated KDE
     virtual desktop, as with a Konsole window running Codex or Claude. Consider opening both views
     automatically when creating the virtual desktop.
   - **Access.** Serve the UI on localhost and a private network such as WireGuard or Tailscale. Require
     a token or client certificate. Support maximized Firefox on the desktop, access from the other
     workstation, and read-only phone access initially. Keep terminal actions such as attach on desktop.
   - **Phone notifications (low to medium).** Add overdue notifications through browser Web Push as a
     separately prioritized follow-up.
   - **Preferred stack to evaluate.** Check the documented optimized Symfony setup. Evaluate Symfony with
     Twig, Symfony UX Turbo and Stimulus, and FrankenPHP workers for the web layer, using the existing Python
     Agent ETA interfaces for session operations. Confirm the live update transport, authentication scheme,
     and whether the plasmoid should later use the local server as a thin client.
4. (low) Show a turn that ends with a question in plain text as waiting rather than idle. Neither agent marks such a
   turn, so the candidate is a `Stop` hook that reads the last assistant message from `transcript_path` and checks
   whether it ends with a question mark. It is a heuristic and was left out of 0.62.0 on purpose
5. (next) Investigate the reported `/effort effort max` session title appearing as command-name markup.
   Reproduce it and trace the title through the native registry, transcript title, CLI and widget.
   Confirm the source before proposing a fix, then preserve the reproduction as a regression fixture. On 2026-11-13 no
   current registry showed this title and no raw registry fixture was found. On recurrence, capture `name`, `nameSource`
   and `sessionId` from the registry alongside the CLI row before the native title changes; a transcript's `/effort`
   command alone does not establish the displayed title
6. (low) Make *Jump to window* select the PhpStorm terminal tab a Claude Code session runs in. Today it only
   raises the project window, and PhpStorm has no action that selects a terminal tab by name, which
   `search_ide_actions "terminal"` showed on 2026-10-15. Spike the routes without a plugin in this order. First, a
   startup `.kts` script under `extensions/com.intellij/startup/` that watches a jump file and selects the tab whose
   shell process is an ancestor of the session's pid, if PhpStorm 2026.2 still runs startup scripts. Second,
   `run_inspection_kts` through the PhpStorm MCP server calling `contentManager.setSelectedContent`. Third,
   `ActivateTerminalToolWindow` through MCP, which shows the terminal but not the tab. A plugin is the last
   resort
12. (low) Show a privacy-reduced Agent ETA summary on the locked screen if a supported route keeps it simple. Proposed
    content: counts per state, the nearest ETA and usage percentages with reset times, with no session titles,
    labels, paths, prompts or account names. Candidate routes on Plasma 6.3.6, none tested yet, are an MPRIS player,
    which the lock screen's media controls (`lockscreen/MediaControls.qml` in the `org.kde.plasma.desktop` shell)
    already show and which would also appear in the panel's media widget; a wallpaper plugin selected for the lock
    screen that renders the summary; or a user-level override of the shell's lockscreen QML, which Plasma updates can
    break. Drop the item if every route needs patched system files or a privileged helper. Evaluate the routes first.
15. (low) A Claude Code session that a handoff started holds no ExitPlanMode approval, so moving it on to Codex forks
    a summary and plans again. Proposal: count such a session as approved from the completed handoff record that
    started it with an approved plan.
17. (low) Add a toggle for Claude Code's claude.ai push of permission prompts and questions
    (`inputNeededNotifEnabled`, off since 2026-11-04) next to the *Notify when* checkboxes. The key lives in
    `claude/settings.json` of bestcodename/ai, so a flip shows up there as a diff, like a `/config` change.
    Proposal: an `agent-eta claude-push on|off|status` subcommand behind the checkbox
18. (next, bug) The tray icon's notification badge seemed to show a wrong number, reported on 2026-11-05. No
    snapshot of that moment exists. Until 2.14.0 the badge left out every remote host's sessions, measured on
    2026-11-14; remote hosts shipped in 2.3.0 on the day of the report, so this presumably explains it.
    `summary()` in `agent_eta_model.py` sets `badge_count` to the waiting sessions as soon as one waits, otherwise
    to idle plus overdue, and leaves out dormant sessions and those in state `unknown`. So the badge never counts all sessions and switches meaning with the light. Next time it looks
    wrong, save `agent-eta list --json` and a screenshot of the badge and popup, then decide whether the count
    or the expectation is off. The same snapshot settles a Claude Code session shown under Needs you between
    turns while its background task ran (2026-11-12, not reproduced on 2.1.323 on 2026-11-13, where the registry
    reported `shell` and the session stayed in Working). Fix with a regression case in `test_model.py`
20. (low, proposal) Rename sessions from agent-eta, requested on 2026-11-05. Names are only read today, from
    Claude Code's `custom-title` or `ai-title` and Codex's thread name (see [docs/agent-eta.md](docs/agent-eta.md)).
    1. **`agent-eta rename <session> <name>`** plus a row action in the widget. It renames the session in its agent,
       for Claude Code presumably by typing `/rename <name>` into it rather than writing its transcript, and sets
       the Konsole tab title over D-Bus (`/Sessions/<n>`, next to `title` in `agent_eta_konsole.py`), which the
       window caption follows. A PhpStorm terminal tab has no such route, see #6
    2. **`agent-eta rename --all`**, which asks each idle session for the shortest fitting name of its current work,
       checks that the answer differs from every other session's name, and applies it through 1. A working session
       is skipped rather than interrupted, and the answer must not land in the session's own work as a turn of
       substance. Delivering the prompt needs the same input route as 1, through Konsole, tmux or dsh
22. (low, proposal) A desktop Codex thread drops out of the list while the desktop app is closed. Since 2.4.1 a
    `codex exec resume` of a desktop thread keeps it listed through the app's app-server, but with the app closed
    the exec's `SessionEnd` still removes it. On 2026-11-06 a thread, which a Claude
    session drives with `codex exec resume`, vanished after each turn that way. Proposal: keep a thread with
    `source` `vscode` after a client's `SessionEnd` without a holder, idle until `SESSION_IDLE_TTL`, and let its row
    open `codex://threads/<id>`, which starts the app. It contradicts the rule in
    [docs/agent-eta.md](docs/agent-eta.md) that navigation never falls back to a desktop link without a verified
    Codex process, so decide that rule first
23. (low, proposal) Support macOS in this repository rather than in a second one, asked on 2026-11-11. The hooks,
    the state directory, the Claude Code and Codex registry parsers, the usage windows and `list --json` (contract
    schema 1, fixtures in `test_fixtures/contract-v1/`) are standard-library Python without OS calls, and they
    change with every agent release, so a copy would need each fix twice. Linux-bound are 21 `/proc` reads in
    `agent-eta`, `agent_eta_tmux.py`, `agent_eta_handoff.py`, `agent_eta_dsh.py` and `agent_eta_remote.py`, 14
    `systemd-run` and `systemctl --user` calls for the managed scopes and the handoff freeze, the Konsole viewer with
    its D-Bus calls and the Plasma widget. Claude Code 2.1.322 holds the string `lstart=` next to its
    `/proc/<pid>/stat` reader, so its `procStart` on macOS is presumably `ps -o lstart=` output, which `proc_start()`
    has to match; read a session registry on a Mac before building on it.
    1. **Platform module.** `agent_eta_platform.py` holds the process probes (`proc_start`, `parent_of`, `comm_of`,
       the cmdline reads and the fd scan of `find_task_pid`), from `/proc` on Linux and from `ps` and `lsof` on
       macOS; a `macos-latest` job in `.github/workflows/tests.yml` runs the suite
    2. **Menu bar frontend.** A SwiftBar plugin under `macos/` renders `agent-eta list --json --all` and is tested
       against the contract fixtures; a native SwiftUI app follows only if the plugin falls short, and it gets a
       repository of its own only if its signing and release cycle demand one
    3. **Managed sessions and handoff.** tmux runs on macOS, but the owned systemd scopes and `systemctl --user
       freeze` have no launchd equivalent; candidates are a process-group `SIGSTOP`/`SIGCONT` and a Terminal.app or
       iTerm2 viewer through `osascript`. These stay Linux-only until 1 and 2 run
    4. **Distribution beyond this workstation.** agent-eta ships no skill, command or plugin manifest today,
       since `install.sh` links the tool and the hooks are wired by hand in `~/.claude/settings.json` and `~/.codex/hooks.json`.
       Proposal: a Claude Code plugin in this repository whose
       `hooks/hooks.json` replaces the hand wiring and whose `.claude-plugin/marketplace.json` makes it installable
       with `/plugin marketplace add bestcodename/agent-eta`; Codex keeps its hand-wired hooks; a third-party listing
       such as Agensi only once 1 and 2 run, because the tool is Linux- and KDE-bound until then. Before listing,
       survey the other marketplaces for skills and plugins and record for each the share of a sale that goes to the
       author and to the platform, requested on 2026-11-13
24. (low, proposal) Install tmux 3.7c from trixie-backports on the desktop and the notebook and add it to the
    workstation setup of [bestcodename/ai](https://github.com/bestcodename/ai). On 2026-11-11 at 17:41:45
    `tmux detach-client -t /dev/pts/5`, run against a duplicate Konsole viewer, crashed the tmux 3.5a server and all
    four Claude sessions in its panes died. The backtrace (Debian debuginfod) shows the SIGSEGV in
    `server_client_check_modes`, which reads `c->session->curw->window`; the crashing client is `/dev/pts/5` with
    `CLIENT_EXIT_DETACH`, and its session was already destroyed (`curw` NULL, no references).
    In 3.5a `server_client_detach` leaves `c->session` set and `server_check_unattached` destroys the
    `destroy-unattached` session without taking clients off it. tmux 3.7c guards that read; only master also takes the
    clients off first. agent-eta never detaches a client, and its viewers now close through `kill-session`, which takes
    clients off before destroying. The private server keeps 3.5a until it restarts, which ends every agent, so switch
    while none runs and run the test suite against 3.7c first. On 2026-11-13 a viewer on the desktop's
    3.5a server closed twice while its agent ran, right after another window's pane died (16:30:56, 16:32:17); on
    3.7c on 2026-11-17 an isolated server closed only the dead window's viewer. On recurrence capture
    `/proc/<server pid>/exe -V`, `list-clients`, `show-hooks -w -t <dead window>` and `journalctl --user` around it
27. (low) Install Qt 6's `qmltestrunner` on the desktop and add it to the workstation setup of
    [bestcodename/ai](https://github.com/bestcodename/ai). `test_qml.Qml.test_widget_qml` is skipped here on
    2026-11-11 for lack of it, so widget changes are only tested on the notebook
29. (next, proposal) Audit user-facing defaults and make useful behavior configurable through the existing widget
    settings and CLI configuration, requested on 2026-11-11. New widget sessions already have a CLI/desktop default
    and a one-launch menu override. Review session-click behavior, terminal and IDE commands, session visibility,
    notification rules and the model, effort and permission settings in #21. Reuse native client settings and
    existing environment overrides; keep process ownership and live-writer checks mandatory. Propose the remaining
    options and their implementation effort after this audit
32. (next, proposal) Apply the global tooltip rule across Agent ETA, requested on 2026-11-11. The settings pages have
    their tooltips since 2.24.0, with the pattern of `configAppearance.qml` and the test
    `test_settings_controls_explain_themselves`. Open are the account and session context-menu actions in
    `FullRepresentation.qml`, then the remaining controls and unclear icons, status indicators and abbreviations.
    Explain purpose, effect or disabled state instead of repeating labels. Keep essential information visible and
    provide accessible names. Use `QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay` for native timing, with pointer
    hover and keyboard focus. Add focused QML coverage for both context menus, including focus and disabled states,
    and check them in Plasma
33. (low, proposal) Offer Claude the same configurable CLI/desktop launch default and one-launch context-menu
    override as Codex, requested on 2026-11-11. Support both the saved default directory and a chosen directory,
    keep CLI as the initial default, and store each provider's preference independently. First verify the native
    desktop launch route on the target OS and whether it preserves the selected Claude account and project folder.
    If that route is unavailable, explain why instead of silently opening a different account. Reuse the existing
    launch pipeline and configuration; add focused command and QML tests for defaults, overrides, directory choice
    and account isolation, plus tooltips under #32
34. (low, proposal) A flaky Python test. On 2026-11-12 one full run of `python3 -m unittest discover -s .` on
    the notebook ended with `FAILED (failures=1)` and four reruns passed; the failing test was not captured. On the
    next failure, record its name with `python3 -m unittest discover -s . 2>&1 | grep -E '^(FAIL|ERROR):'` and fix
    the race behind it
36. (proposal) Expand the usage progress bar's time span across repeated quota resets, requested on
    2026-11-12. For `n` seven-day usage periods, show a span of `n × 7 days` instead of always showing seven
    days. Anchor the expanded timeline to the actual reset deadlines of all relevant usage limits, including
    different accounts, reset times and window lengths, rather than multiplying nominal durations alone.
    Define how the period count initializes, increments and persists, and keep every reset boundary and the
    current period's usage readable. Cover differing deadlines, the first period, multiple resets and missing
    history with tests. Reuses the reset-boundary helper of #53, which comes first
38. (low, proposal) Rename the project to Agent Desk and the repository slug to `agent-desk`, requested on
    2026-11-13. The name should cover sessions, accounts, usage limits and handoffs. Verify the GitHub repository
    and any GitLab mirror mapping before renaming either service. Introduce `agent-desk` as the primary command
    while retaining `agent-eta` compatibility. Update package and widget display names, repository URLs,
    installation, hooks and external callers without losing saved settings or runtime ownership
39. (proposal) Collapsible subtask bars in active session rows, requested on 2026-11-13. `SessionRow.qml` shows a
    `TaskRow` for every entry of `session.taskItems`. A widget setting chooses what a collapsed row keeps: all subtask
    bars, the longest and the earliest ETA, only the longest, or only the earliest; a click expands the row to all
    bars. Default all, placed on the Appearance settings page; test each mode, equal ETAs and a single entry
40. (proposal) Open sessions on the device the user is using, requested on 2026-11-13. A click opens or raises a
    viewer on the machine whose widget was clicked, and a remote session opens through `ssh -t HOST agent-eta attach`
    (docs/agent-eta.md, Remote hosts).
    1. **Default device setting.** This machine, a host from `remote_hosts` or automatic, for new launches and for
       attach; stored in `config.json` and the widget settings, default this machine
    2. **Automatic detection.** The current device is the one whose graphical session is unlocked and not idle
       (`loginctl show-session <id> -p Type -p LockedHint -p IdleHint`), read locally and over the existing BatchMode
       SSH; an ambiguous result falls back to the default, and `DISPLAY` is never forced on another host
41. (proposal) Close the gaps between the Codex and Claude Code integrations, requested on 2026-11-13. Known
    gaps are filed as #2 (Codex process match), #15 (handoff without ExitPlanMode approval), #22 (desktop Codex thread
    drops out) and #33 (Claude lacks the CLI/desktop launch default), and docs/agent-eta.md names more: Claude Code
    background agents and Monitor tasks are not recorded, a Codex thread shows only after its first hook, the Claude
    desktop app opens no specific session, and Codex has no plan-mode flag or command description. Two more, measured
    on 2026-12-25 with a Codex CLI session in the managed tmux: `list --json` gives its `pid` as `null`, although the
    hook record holds it in `app.pid`, so a script cannot match the row to a process. And the sign-in dialog of a
    Codex app that is not connected leaves the session `working`. No hook ran for 59 minutes there, only the pane
    showed the dialog. Proposal: a parity
    table per feature and provider in docs/agent-eta.md, each gap closed in agent-eta or marked as an upstream limit
    with its evidence, and closable gaps filed or joined to the items above. On 2026-12-29 at 13:38 a Codex CLI
    session resumed in the managed tmux was missing from `list`; cause unknown, a session waits for its first hook
42. (low, proposal) Compact `docs/agent-eta.md`, which passed 1000 lines with 2.14.0 (1005 on 2026-11-14) and grows
    further with the parity table of #41. Delete resolved notes, drop text later measurements superseded and merge
    sections that repeat each other, such as the remote-host facts spread over the contract, CLI and widget parts;
    keep it one file
44. (low, proposal) Show the source host of shared Claude usage in the account tooltip. Version 2.14.1
    selects newer peer readings for the same authenticated identity; source attribution is not displayed yet.
    Preserve the native reading timestamp and local account actions
47. (high, next, bug) An `agent-eta add` reminder stays with a session that moved or was continued under a new ID, as a
    grey `unknown` task-only row under the old name, while the continuation sinks to Dormant without it. On
    2026-11-17 the desktop listed `unknown … claude <session name>` at 18:55 after an account move. At
    22:15 the notebook listed a reminder bound to a session whose process ended at 19:38:31. A `claude bg-spare`
    process of another account started the same second and continued it under a new ID, which
    listed as dormant under its own title. The continuation's transcript holds all 868 entry `uuid`s of the old one but no lineage key, and rewrites
    `sessionId`. Proposal: for a reminder whose session has no live process, look for a live Claude session whose
    transcript contains the old transcript's last `uuid` and re-own the reminder to it. `agent-eta handoff` and
    `account-tabs` re-own directly, and a host move carries reminders in the tabs file.
    Seen twice on 2026-12-01 and raised to next. The second case was a file handover, which no transcript match
    covers. The coordinator wrote a handover file and
    launched a fresh session on account A with `agent-eta account launch`, then ended. Its reminder
    kept a grey `unknown` row under its name (`gate_reason` "it has no running session"), and
    `agent-eta set` has no owner option, so the new session could only `done` and re-`add` it. Fix first, before
    the transcript match: render a reminder whose owner has no live process as its own row under its label, marked
    as orphaned, and add `agent-eta adopt <id>` that moves it to the calling session, documented for handover
    files
    Seen 6 times: twice on 2026-11-17, twice on 2026-12-01, once on 2026-12-25 and once on 2026-12-27. In the last two
    the usage cutoff moved a session to another account and its reminder stayed behind as `unknown`, on 2026-12-27
    as a countdown for a review that had ended 20 minutes before. Raised to high with the fifth
48. (low, proposal) Split `agent-eta`, which is past the 2000-line refactor mark, by moving the Claude and Codex
    collectors into `agent_eta_collect.py`
49. (proposal) Show a plan completion meter with the percentage and completed step count in each applicable
    session row of the Agent ETA modal. Reuse the progress data behind the Claude Code CLI status line so both
    displays agree. Check whether the Codex CLI can show the same meter for Codex sessions, and add it if a
    supported integration is available. See item 28 in the [AI backlog](https://github.com/bestcodename/ai/blob/main/TODO.md)
    for the related plan-progress work.
50. (proposal) Declutter the Agent ETA modal, requested on 2026-11-19 and widened from the usage section. By
    default each session and account row shows only what a decision needs, such as name, state, ETA or reset
    and quota bar. Advanced and additional information and controls, such as time labels, pace, project path,
    handoff and secondary actions, appear on pointer hover or keyboard focus of that row, and permanently once
    the popup is wide or tall enough. Take the breakpoints from the popup's own width and height (`FullRepresentation.qml`)
    instead of a fixed screen size, keep one place per piece of information, and leave nothing reachable only
    by hover, so tooltips (#32) and context menus still expose it. In the usage section, also remove redundant
    labels and repeated values across account rows; a blocked row already shows only the bar that ends its block
    since 2.23.0. Inventory every row element first and sort it into
    essential, hover and wide; cover both layouts and hover or focus states with QML tests
53. (next) Show per account how many resets of each usage window are left, for Codex and Claude, requested on
    2026-11-19 with raised priority. Pure calculation, no history: the resets of a window from
    now up to a horizon are the `k >= 0` with `resets_at + k * minutes * 60 <= horizon`, 0 when `resets_at` lies
    past it, none for a window without a known reset or one whose reset already passed (usage_view() treats it as
    unknown). Calculated on 2026-11-19 at 14:00 with 01.12. 00:00 local as horizon: codex `7d` (24.11. 09:29) 1,
    `5h` (20:11) 54; Claude account B `7d` 2, `5h` 55; account A `7d` 2, `5h` none, its 01:00 reset passed
    - **Linked to #36.** Both rest on the same reset arithmetic: the reset boundaries of a window between now and
      a horizon. Build #53 first with one helper in `agent_eta_model.py` that yields those boundaries; #53 counts
      them, #36 draws them as the extended timeline
    - **Horizon, open.** Proposal: end of the current calendar month in local time. Alternatives are each
      account's subscription renewal, which no reading carries and would need a per-account date in
      `~/.config/agent-eta/config.json`, or one configured date
    - **Where.** `agent_eta_model.usage_view()` adds `resets_left` (int or null) per window, so `list --json`,
      the CLI and the widget agree. Widget: the line above the bar reads e.g. `7d · 1 reset left`; CLI: a
      `LEFT` column in the usage table. The 30-day JetBrains AI window shows its refill instead of a count
    - **Tests.** `test_model.py`: reset exactly at the horizon, reset past it, `resets_at` None, a window
      across the DST change on 2026-10-25, month end in local time; `test_plasmoid.mjs`: the label

54. (next, bug) A local run that Claude Code starts gets an unrecognizable row and a wrong jump target, seen on
    2026-11-19. `run-local.sh` calls `agent-eta add --agent local --pid $$` from the Claude
    session's Bash, and `cmd_add` stores `current_session()`, so the task carries that Claude session's id, pid and
    name. The model then builds a synthetic `local` row named after the Claude session instead of the
    label `qwen3-coder:30b-a3b-q4_K_M on agent-eta`, with the Claude pid rather than goose's. Its
    `project_root` is `~/PhpstormProjects/private`, because `project_root()` takes the first level below
    `PROJECTS_ROOT` before the `.git` probe when the repository is not among PhpStorm's recent projects, so a cwd of
    `agent-eta/.handoff/wt` lands on `private`. Proposal: an `add` with an `--agent` other than the caller's
    records no caller session and names the row after its label; `project_root()` probes `.git` (a worktree's
    `.git` file leads to its main repository) before the first-level fallback; the jump of a pid-only local row
    raises the terminal or PhpStorm window of the session that started it, which needs a `parent` field.
    Jump not clicked yet; the wrong target is read from `list --json`

55. (proposal) Configurable decimal places for the shown usage percent, requested on 2026-11-20.
    Only the JetBrains AI window carries a fraction: `list --json` on 2026-11-20 read `98.96986633093525` for
    `claude/jetbrains-ai`, while Claude (`46.0`, `8.0`, `100.0`) and Codex (`0`, `100`) report whole percents, so
    a decimal there would only print `.0`. Proposal: one `usage_decimals` setting (0 to 2, default 0) in
    `~/.config/agent-eta/config.json`, settable with `agent-eta config set` and on the widget page *Usage limits*,
    applied by the CLI `percent()` and the widget `percent()` to fractional readings only. The block cutoff keeps
    comparing the whole percent, so a shown `98.97%` against a 99 % cutoff still counts as blocked

56. (high, bug) The managed tmux server keeps a dead `SSH_AUTH_SOCK`, measured on 2026-12-01 and again on
    2026-12-31.
    Started from an SSH session, the server holds that session's forwarded agent socket (`/tmp/ssh-*`) in its
    global environment, so every later agent session fails ssh and git push with `Permission denied (publickey)`
    once the connection ends. Both hosts were affected: the notebook's server started 2026-12-01 00:10:12, the
    desktop's 2026-11-30 23:17:51, and both sockets were gone. Proposal: point it at the host's own agent
    (`/run/user/1000/openssh_agent`) when the server starts
    Second occurrence: the server started over SSH on 2026-12-31 at 13:09:56. All panes had the socket of that
    connection, which was gone, while the host's own agent held the keys. `ssh` failed after `Server accepts key`,
    which reads like a server problem. Cause: the launch in `agent_eta_tmux.py` passes every variable of the
    calling shell to `systemd-run` as `--setenv`, except those in `INHERITED` and `SERVICE_CONTEXT`. Fix: take
    `SSH_AUTH_SOCK` from the user manager's environment there. `update-environment` lists it by default, so a client
    that creates a session over SSH can bring its own socket back; drop it from that option in the managed
    configuration. Test: start the server with a forwarded socket, end the connection, compare the socket in a new
    pane

59. (proposal, test) Four tmux tests fail when the suite runs over SSH on the notebook, seen on 2026-12-01.
    `test_tmux.ServerUnit` (three viewer tests) and
    `test_handoff_e2e.ManagedHandoff.test_completed_handoff_survives_controller_exit_and_viewer_detachment` get
    `opened: True` from `attach()` where they expect `False`, with `TERM=dumb`, no tty and tmux 3.7c. The same four fail
    on a clean `a12f956`, while CI passed on that commit. Find the environment dependency and make the tests independent
    of it

60. (proposal) Open a headless `codex exec` row as a read-only live view, requested on 2026-12-01. On the notebook
    six `codex exec` runs from systemd timers and `run-queue.sh` were listed as `working`, but they have no tty and no
    window, so *Open* has no target. Proposal: for such a row, open a terminal that follows the run's rollout under
    `~/.codex/sessions/` read-only (messages and tool calls, not raw JSON), never `codex resume`, which would join the
    thread. Tests: the row's target, and the formatter on a recorded rollout

61. (proposal, bug) `agent-eta handoff --dry-run` accepts an unknown Claude account, seen on 2026-12-01. `--account me`
    passed the dry run, and the real run from a timer at 03:31 was refused with `claude-account: no account me`, because
    the account is named `me@example.org`. Proposal: resolve the account against `claude-account list` in the dry run
    too, and accept a unique prefix or the local part of the e-mail. Tests: an unknown name fails the dry run, `me`
    resolves to `me@example.org`

62. (proposal) `workspace` sync ignores viewers of remote sessions and never prunes desktops, seen on 2026-12-01.
    `host-sync desktops desktop --direction pull` from the notebook skipped all four agent Konsoles of the desktop
    with "No unique destination window", also after `agent-eta attach --host desktop claude:<id>` had opened a notebook
    viewer for each, because `annotate` only maps local tmux clients and an SSH viewer's Konsole gets no `session`. Five
    empty ticket desktops on the notebook also stayed, since destination-only desktops are kept by design. Both were
    finished by hand with `kdotool set_desktop_for_window` and KWin's `removeDesktop`. Proposal:
    - **Identify SSH viewers.** In `annotate`, map a dedicated Konsole whose single tab runs
      `ssh … agent-eta attach --host HOST claude:<id>` to that session, so it matches the source's local viewer
    - **Open missing viewers.** `workspace apply --open-viewers` attaches a viewer for each source session that has
      none on the destination before placing, through the existing `attach --host`
    - **Prune empty desktops.** `workspace apply --prune` removes destination-only desktops without windows; never
      one holding a window. Tests: SSH viewer annotation, open-then-place, prune skips an occupied desktop
63. (proposal) Scale the usage cutoff by the number of running or open sessions, requested on 2026-12-01. An option,
    enabled by default, lowers each account's configurable cutoff by a per-session step, such as 3 % per session, so ten
    open sessions block at 70 % instead of 97 %. Each session then keeps headroom to finish its turn before the window
    runs out. Needs a floor and a setting for the step
64. (next, bug) A session that waits out a usage limit through a shell shows as working, not blocked, reported on
    2026-12-01. Some handoff waits run a background shell (a `sleep` until the reset) and some do
    not; with the shell the session row reads working while the account is at 100 %. Seen on the notebook with
    a session waiting for the Codex 18:01 and Claude 18:30 resets. Fix: a session whose
    only activity is a wait on its own exhausted account counts as blocked
65. (high, proposal) Let `account launch` place the new session on a named KDE virtual desktop, requested on
    2026-12-02. A `--desktop NAME` option creates the desktop or reuses one of that name, and moves the viewer there.
    On 2026-12-02 a viewer opened as a tab in an existing Konsole on desktop 1, so it could not be moved without
    moving other sessions; `attach --json` reported the PIDs but no window id. `attach --host` needs the option as
    well (2026-12-29): the viewer of a remote session opens on the desktop in view and pulls the user there. A viewer
    opened by process number instead of session ID is also not recognized later, so a click opens a second window.
    Asked for again on 2026-12-29: every window opens directly on its virtual desktop, not on the one in view and then
    moved. Tested that day with KWin 6.3.6 under Wayland, three of three times: start `konsole --separate`, take its
    PID, and load a KWin script that waits for `workspace.windowAdded` of that PID, sets `window.desktops` and gives
    `workspace.activeWindow` back to the window that had the focus. The script was loaded within 32 ms, the window was
    placed within 1 ms of being added, the view did not change and the focus came back. Without the last step the
    keyboard focus is lost. A window rule by class does not work, because Konsole kept the class `org.kde.konsole`
    despite `--desktopfile`. It belongs into `open_terminal()`, so that `attach`, a click in the widget and `account
    launch` all use it; the desktop is the one named after the session, and without one the window opens in view as
    today. Third time on 2026-12-30: two viewers of remote sessions opened on the desktop in view, one of them by
    process number
66. (high, proposal) A pace mode that keeps the 5h window at its tick and spreads the rest of the 7d window over the 5h
    windows left until its reset, including a last one, requested on 2026-12-02. Today `pace` blocks
    as soon as 7d is ahead of its tick, which halts all work for days once 7d ran ahead. Budget:
    7d allowed = used at start + (100 − used at start) × elapsed / remaining; option on `pace`, e.g. `--spread-7d`
    Asked for again on 2026-12-28, for several accounts at once: with one account used up for its week, the others have to
    last until it is back, so the horizon is the next weekly reset of a used-up account, not the own one. Needed there:
    a cap below 100 % that stays free for interactive work, a line that rises once a day, `--wait`, and a list or widget
    that shows the line of the day. The line has to be stored, because every caller must see the same start value
    The interim script outside of this repository showed on 2026-12-28 why this belongs into `pace`: its waits stood in red
    as 1h44 and 1h10 over, because it did not postpone its own entry, which `pace --wait` does since 2.29.0
67. (proposal) A pace gate across accounts that follows the next account to unblock, requested on 2026-12-02.
    `agent-eta pace claude --window 5h` checks every Claude account, exits 0 naming the account whose 5h window is on
    pace, and with `--wait` sleeps until the first one catches up or resets. A session or batch then moves there by
    handoff. Global rule "A paced Claude session follows the 5h pace of the next account to unblock" in bestcodename/ai
    `claude/CLAUDE.md`
68. (proposal) `account launch` into a folder the Claude account has not trusted dies silently, found on 2026-12-08.
    Claude stops at its trust dialog with „No, exit“ preselected, the pane exited within a second with status 0 and the
    pane-died hook closed the viewer, so the launch printed nothing and left no record (14:18:12). Before the launch,
    ask `claude_trusted()` of `agent_eta_handoff.py` with the account's `.claude.json` and refuse with "trust <dir>
    first: start claude there and answer the dialog", or keep the pane and report its exit during the first seconds.
    The folder's own `hasTrustDialogAccepted` is not enough: with it `false` and `true` stored for `~`, Claude Code
    2.1.358 started without the dialog, 4 of 4 times on 2026-12-26. On 2026-12-08 a trusted `~` did not cover the
    folder; whether that trust was stored is not known
69. (proposal) Review turn-completion bell configuration for Agent ETA launches and viewers. On
    the notebook, an already-running direct Codex CLI session continued to produce a turn-end
    bell after `[tui] notifications = false` was saved. The local workaround applied
    `konsoleprofile 'BellMode=3'` to that Konsole tab. Compare direct Codex, managed tmux sessions,
    and local or SSH Konsole viewers to determine which layer produces or forwards the bell.
    If Agent ETA needs a setting, make it configurable per launch or viewer and document its
    interaction with client notification settings. Verify turn completion, permission prompts,
    and question alerts separately on existing and new viewers.

70. (next, proposal) Log every ended ETA entry as estimate against actual, requested on 2026-12-09, to calibrate
    future ETAs. The report lives in `estimate` of bestcodename/ai (its item 115). Today `--eta` is a
    free value, `estimate` is never called, and `cmd_set` overwrites `due`, so the first estimate is lost.
    1. **Entry.** `make_entry` stores `eta_initial`; `cmd_set` increments `revisions`.
    2. **Log.** One helper replaces the entry `remove()` calls (`done`, `run`, `turn`, hook ends, dead-holder
       cleanup) and appends a JSONL line with label, source, agent, cwd, `eta_initial`, last ETA, actual seconds,
       revisions and end reason (`done`, `exit`, `holder-gone`) to `$XDG_STATE_HOME/agent-eta/history.jsonl`.
    3. Tests per removal path, docs in [docs/agent-eta.md](docs/agent-eta.md).

71. (proposal) Usage probe without Remote Control, found on 2026-12-11 for `claude_usage_probe`. With shared
    `remoteControlAtStartup: true`, each probe start registers a Remote Control session. The
    override `--settings '{"remoteControlAtStartup": false}'` (2.28.1–2.28.3) suppressed `rate_limits` in the status
    line payload for account B (Claude Code 2.1.340): 4 starts with it gave none in 45–120 s, 2 alternating
    starts without it gave them after 31 and 32 s; B logged 0 bridge sessions either way, account A worked once with
    it. Revisit only on a trigger: the Remote Control entries bother the user, or a new Claude Code version. Then
    re-test the override on account B first; alternatives are an env switch or a `.claude/settings.json` in the probe
    folder (untested).

72. (proposal) Split `test_agent_eta.py` (1883 lines, over 1000) by area, when the file is next changed
    substantially.

73. (proposal) Indent whole sessions below the session that steers them, requested on 2026-12-22. Task bars already
    sit indented under their session (`TaskRow.qml`), but every session is a top-level row, so an orchestrator, its
    deputy and the sessions they steer look unrelated. Wanted: orchestrator, below it the deputy, below that the
    steered sessions, or the steered sessions directly below the orchestrator when there is no deputy.
    1. **Record the relation.** Nothing holds it today: `launcher()` in `agent_eta_tmux.py` clears the caller's
       markers, and the terminal record names no caller. `account launch` and `handoff` store the calling session
       (`current_session()`) as the parent. For sessions started by hand and for a deputy that takes over, a command
       sets it, e.g. `agent-eta steer <session>... [--by <session>]` and `--release`, by default for the calling
       session. A deputy takes over all steered sessions in one call and hands them back the same way
    2. **Contract.** `build_snapshot()` adds `parent` (session key or null) and `depth` to each session, an addition
       within schema 1. #54 needs the same `parent` field for its local rows, so build it once
    3. **Order, configurable.** Sections sort by state, so an orchestrator and its sessions often fall into different
       ones. A setting `session_groups` in `config.json`, set with `agent-eta config set` and on the widget page
       *Sessions*, chooses the placement, so the CLI and the widget agree:
       - `urgent` (proposed default): the group stands together in the section of its most urgent member, sorted by
         that member, with the parent first; a steered session that waits for an answer pulls it up to Needs you
       - `parent`: the group stands together in the section of its parent
       - `section`: every session stays in the section of its own state, indented only when its parent is there too
       - `off`: the flat list of today

       Section counts, tray badge and notifications keep counting single sessions in every mode
    4. **Edge cases.** A parent that ended passes its sessions to its own parent, otherwise they return to the top
       level. The link follows a session that continues under a new ID (#47). A cycle is refused. A dormant or stopped
       session stays in its folded section. A parent on another host is matched after `merge()` in
       `agent_eta_remote.py`; without it the session is top level
    5. **Display.** `SessionRow.qml` gets a left margin of `depth` grid units, like the task bars, and
       `render_sessions()` indents the SESSION column. Collapsing a group reuses the control of #39
    6. **Tests.** `test_model.py`: two levels, ended parent, cycle, dormant member and each `session_groups` mode;
       `test_remote.py`: parent on another host; `test_plasmoid.mjs` and `test_qml`: margin per depth
74. (proposal) `agent-eta wait <session>`, found on 2026-12-22. It blocks until a managed session ends its turn,
    waits for input (a question or a permission dialog), exits or moves its plan progress, and prints which with the
    time, so a session that steers another needs no watch loop of its own. `list --json` already carries `state`,
    `waiting_for` and `progress` per session, so the command reads that and never pane text. A hand-written loop over
    pane text took "ran 15 shell commands" in the transcript for a running background shell and reported a finished
    turn 20 minutes late. Options `--until idle,waiting,exit,progress` and `--timeout`, one exit code per reason
75. (high, next) Know the redeemable usage resets of every account, requested on 2026-12-22. These are the resets a
    user can spend to refill a limit early, unlike the scheduled window resets that #53 counts. Build it before #53
    - **Codex, measured on 2026-12-22.** `account/rateLimits/read`, which `codex_read()` already calls, returns
      `rateLimitResetCredits` with `availableCount` and `credits`. The count read 0, so the fields of a credit are
      not seen yet. The separate method `account/rateLimitResetCredit/consume` spends one and is never called by a
      reading
    - **Claude, source open.** Claude Code 2.1.355 has `/limit-reset`, whose texts name the resets left and a date
      to use them by. `usage-state.json` and the account's `.claude.json` show no such count. Find a read-only
      source first; until then show the count as unknown, never as 0
    - **Show.** Count and earliest expiry per account in `list --json`, the CLI usage table and the widget's account
      row, with a hint when an account is blocked and a reset is left, or when one is about to expire
    - **Pace.** Decide whether `agent-eta pace` counts a reset left as extra quota. Spending one stays the user's
      action
    - **Tests.** Codex count of 0, several credits, the field missing in an older CLI, and an unknown Claude count
76. (proposal) `agent-eta send <session> <file>`, found on 2026-12-23. A session that steers another pastes its
    notes into that session's tmux pane by hand: on 2026-12-23 a coordinating session sent eleven notes this way and
    ended the steered session with `/exit`, through a script of its own. The command takes over that script's guards
    and gives each refusal its own exit code
    - **Refuse** when the pane's process is no longer the session's (the session's `ppid` against `pane_pid`), when a
      turn runs or a question or dialog waits (`state` and `waiting_for` in `list --json`), or when the input line
      holds typed text
    - **Typed text.** A prompt suggestion is not typed text: it is dim (`ESC[2m` in `capture-pane -e`). The prompt is
      `❯` followed by U+00A0, so a check that strips only ASCII spaces takes an empty line for typed text; that
      stopped a send and an `/exit` on 2026-12-23
    - **Send.** Paste the file as a bracketed paste (`paste-buffer -p`), check that the paste shows in the input box,
      then submit it. #74 waits for the answer
    - **Exit.** `--exit` types `/exit`, submits only when the command menu shows it as the selected entry, and waits
      for the process to end
    - **Tests.** Each refusal, a dim suggestion, an input line holding only U+00A0, and a paste that does not show
77. (high, proposal) Wake a session when its background task runs over its ETA, found on 2026-12-24. The overdue signal
    reaches only the user, through the widget and its notification; no hook tells the session. A background watch
    waited for a deployment whose pipeline had already failed. The task showed as overdue, the session stayed idle,
    and the failure came up about 50 minutes late, when the user asked for the ETA. Build the refusals and the send
    of #76 first, its `--exit` can wait
    - **Trigger.** The existing `overdue:task:` signal of a local, managed session, once per due time. A new ETA from
      `agent-eta set` arms it again
    - **Deliver.** An idle session gets a short note through #76, whose refusals stay in force. It names the task, its
      due time and the ask to check it and set a new ETA. A working session gets it as hook context with its next
      tool call, if the agent's hooks support that
    - **Limits.** Off by default, because each note starts a turn and costs quota. No note to a session stopped by a
      usage limit, and none for a task without an ETA
    - **Tests.** One note per due time, a new ETA, a session that waits on a question, a stopped session, a remote
      host's task
78. (proposal) Show model, effort, context and mode of every session row, with a setting for what is visible,
    requested on 2026-12-25. Rows show name, state, ETA, project and account today, so a session on the wrong model
    or effort, or one close to its context limit, stands out only once its window is opened
    - **Fields.** Model (`Opus 5.6`), effort (`max`), context (`147k`, with a percentage once the window size is
      known) and mode (`auto`, `plan`; for Codex approval policy plus sandbox). Model and effort come first, context
      and mode can follow. Every row gets them: working, waiting, idle, dormant and remote ones. An unknown value is
      left out, never guessed
    - **Sources, checked on 2026-12-25.** Claude Code: the last main-thread `assistant` record of the transcript
      holds `message.model`, `effort` and `message.usage`, whose input and both cache counts add up to the context;
      the last `permission-mode` record holds the mode. Codex: the last `turn_context` in the rollout holds `model`,
      `effort`, `approval_policy` and `sandbox_policy`, the last `token_count` holds `model_context_window`. Both files
      are already read from their end (`claude_transcript_paths()`, `tail_records()`), so no request and no new
      hook is needed. A change by `/model` or `/effort` shows with the next answer
    - **Open.** A Claude transcript does not hold the size of the context window. Only the status line input does
      (`context_window.context_window_size`), so check whether a reading from there is worth it or the token count
      is enough
    - **View.** One setting `row_details` in `config.json`: `compact` (none), `detailed` (all) or a list of fields.
      That covers both a view mode and a choice per field. Set it with `agent-eta config set` and on the widget page
      *Sessions*; `agent-eta list --details` shows all once. A hidden field stays in the row's tooltip. Settle the
      default together with #50, which sorts row elements into essential, hover and wide, and with the audit in #29
    - **Where.** `list --json` always carries the fields, so the CLI, the widget and remote hosts share one source.
      The CLI gets one `DETAILS` column in `render_sessions()`, the widget extends `Logic.detailLine()`
    - **Tests.** Model or effort changed within a session, sub-agent records skipped, context after a compaction, a
      transcript without an answer, an older remote host without the fields, each `row_details` value
81. (proposal) A usage reading without an answer time counts as fresh, found on 2026-12-26 while `pace` learned to renew
    one. `statusline.py` of bestcodename/ai records no `windows_read_at` for a session without a transcript, such as one
    that was opened or cleared and then left at the prompt. It repeats the windows of its start on every render, so
    `AccountStore.snapshot()` takes them as answered just now, and so does `pace`. Not seen in practice yet. Proposal:
    accept such a reading only when it moves on from the stored one, by a later reset or by more usage in the same
    window, and count its age from when it was first seen. Tests: a repeated render keeps the age, a new window is taken
82. (next, bug) An older usage reading replaced a newer one, seen on 2026-12-29. At 15:44 `list` showed an account with
    100 % of its 7d window, read 7 minutes before. At 16:40 it showed 21 % for the same window, read 3 days and 13
    hours before, and `(no usage limit reached)`. Its probe was paused all the time. A script that looks for a free
    account would take this one, so a reading must never replace one with a later answer time in the same window. The
    way it came back is not measured. Look first at a second source that is merged in, such as the other host or a
    session registry. Tests: an older reading of the same window is dropped, a new window is taken
83. (next, bug) A focus click opens a second window beside an open one, found on 2026-12-30. `viewer()` in
    `agent_eta_remote.py` compares the arguments of `ssh` one by one, so it misses a viewer whose remote command was
    given as one string: `ssh -t HOST "agent-eta attach claude:ID || { ...; }"`. `ssh` joins its arguments with spaces
    anyway, so both forms run the same command. Measured with one window of each form: the function returned the
    process of the first and `None` for the second. Fix: join everything after the host with spaces on both sides,
    then compare the first word by its basename and the rest exactly, with or without `HOLD`. Tests: both forms are
    found, with and without `HOLD`, and another session, host or command is not
84. (next, bug) The notebook widget showed one task as three rows that do not agree, reported on 2026-12-31 around
    05:20. Two session rows carried the same title, "low or lowest or remove completely (Branch)", on the desktop
    host: one on the default claude account read "7h44 left" with `due 13:04` and a bar, the other on
    a second account read "no ETA" with no bar, and the paced task row nested under the first read
    "(waits until 10:34)" beside "7h44 left · 13:04". Each field has its own source and the three never agree on
    one story:
    - **The due.** `set_eta()` in `agent_eta_model.py` takes the limit reset, else the turn ETA, else the latest
      task due, so the session row's 13:04 is the nested task's own due borrowed by the session. A task whose label
      says it waits until 10:34 counting down to 13:04 reads as a contradiction unless the two fields mean wait-until
      and due-after-wait on purpose; since 2.29.0 `pace --wait` moves a row's deadline behind the wait, so 13:04 may
      be intended. Confirm what `pace --wait` wrote to `due` and `waiting_until` in the stored task entry, and whether
      the row should show the wait, the due, or both
    - **The "no ETA".** `etaText()` in `plasmoid/contents/code/logic.mjs` reads "no ETA" for a working session
      without a due, so the second row means the session had no due source at all: no limit window for the account
      at that moment, no turn ETA, no task. Check whether the second account's window was missing, stale or replaced
      at 05:20 (the family of #82), or whether the session really had nothing to estimate from; a working session
      that can never show an ETA is the same family as #64, where a wait on an exhausted account reads working
    - **The identical titles.** The title comes from the session's own name (registry title or first prompt), not
      from the account, so two sessions on one task look like duplicates and the account only appears in the detail
      line. Decide whether the rows are two real sessions (different pids and accounts) or one session listed twice
      (remote peer and local reader), and whether the account belongs beside the title when two sessions share one
    Capture before fixing: `agent-eta list --json` from the notebook at the moment the rows look wrong, plus the
    task and session entries and the account windows under the state directory for those sessions. Then settle the
    intended semantics of a pace-wait row's due and of "no ETA" on a working session, and fix `set_eta()`,
    `etaText()` and `TaskRow.qml` to match. Tests: a pace-wait row shows its wait and its due consistently, a
    working session with a limit window never reads "no ETA", and two sessions sharing a title stay tellable apart
85. (next, bug) A label keeps half a bracket when text follows the ETA in it, seen on 2026-12-31 in two rows. The
    description `Wait until the host is back (ETA ca. 5 minutes after the password)` shows as `Wait until the host is
    back ( after the password)`. `strip_eta()` in `agent-eta` cuts the span `find_eta()` returns and then removes only
    brackets that are empty. Fix: when the ETA opens a bracket, drop the text up to its closing bracket too, or at least
    the space after the opening one; decide which reads better. Tests: ETA alone in a bracket, ETA first with text
    behind it, text before the ETA, square brackets, and no bracket at all
86. (proposal) A session that another one took over keeps its own row, seen on 2026-12-31. A Claude session took over a
    dsh session of the same title, and the list showed two working rows for one task until the dsh turn was cancelled and
    the session archived by hand. dsh went on because nothing told it about the takeover. Weigh a takeover command that
    cancels the turn of the source, archives it and links both rows, against a hint in the row alone. Related: 84, which
    covers equal titles
