# TODO

Open work on agent-eta. Moved from the global TODO of
[bestcodename/ai](https://github.com/bestcodename/ai) on 2026-10-17, where this list was item 6 of the cross-project
priority.

1. (next) Check the widget's *Open thread in Codex* click visually. The desktop handler accepted the current
   thread's `codex://` link on 2026-10-14, but the click itself has not been watched yet (ca. 5 Minuten)
2. (low) Match a Codex task to its process through `CODEX_THREAD_ID` in `/proc/*/environ`. Only worth it if Codex
   entries whose process ended unpolled stay listed until they expire often enough to mislead, see
   [docs/agent-eta.md](docs/agent-eta.md) "Limits" (ca. 1 Stunde 30 Minuten)
3. (proposal) Offer the Agent ETA modal as a web app, requested on 2026-11-20 (ca. 8 Stunden). It should stay open
   in a maximized Firefox window and also reach the phone browser and the other workstation. Proposal:
   - **Server.** `agent-eta serve` on every workstation renders the same data as the modal from `list --json`,
     with live updates, and installs as a `systemd --user` unit through `install.sh`; feature parity with the
     modal, including the declutter rules of #50
   - **Peers instead of a central server.** Each host stays the source of its own sessions, so instances only
     pull each other and need no replication. Today `remote add` already pulls `agent-eta list --json --local`
     over SSH with an 8 second timeout and a 60 second cache; add HTTP between instances as a second transport
     for the same merge, so every instance shows every host's rows. The only shared state worth syncing is
     notification acknowledgement and dismissal, so check first whether the dedupe keys already suffice
   - **Server-only instance.** An instance on a host without agents that only pulls its peers, for example on a
     VPS, works as an optional aggregator without being required
   - **Phone and access.** Bind to localhost and a private network such as WireGuard or Tailscale only, never a
     public port, and require a token or client certificate. Actions that need a terminal, such as attach, stay
     on the desktop at first; the phone gets read-only rows plus overdue notifications through the browser's
     Web Push (the phone notification part of the former item, ca. 1 Stunde included)
   - **Open.** Framework choice (the repository is Python, so check the standard library's `http.server` plus
     Server-Sent Events against a small maintained framework), the auth scheme, and whether the plasmoid later
     becomes a thin client of the local server
4. (low) Show a turn that ends with a question in plain text as waiting rather than idle. Neither agent marks such a
   turn, so the candidate is a `Stop` hook that reads the last assistant message from `transcript_path` and checks
   whether it ends with a question mark. It is a heuristic and was left out of 0.62.0 on purpose (ca. 1 Stunde)
5. (next) Investigate the reported `/effort effort max` session title appearing as command-name markup.
   Reproduce it and trace the title through the native registry, transcript title, CLI and widget.
   Confirm the source before proposing a fix, then preserve the reproduction as a regression fixture
   (ca. 30 minutes). On 2026-11-13 no current registry showed this title and no raw registry fixture was found.
   On recurrence, capture `name`, `nameSource` and `sessionId` from the registry alongside the CLI row before
   the native title changes; a transcript's `/effort` command alone does not establish the displayed title
6. (low) Make *Jump to window* select the PhpStorm terminal tab a Claude Code session runs in. Today it only
   raises the project window, and PhpStorm has no action that selects a terminal tab by name, which
   `search_ide_actions "terminal"` showed on 2026-10-15. Spike the routes without a plugin in this order. First, a
   startup `.kts` script under `extensions/com.intellij/startup/` that watches a jump file and selects the tab whose
   shell process is an ancestor of the session's pid, if PhpStorm 2026.2 still runs startup scripts. Second,
   `run_inspection_kts` through the PhpStorm MCP server calling `contentManager.setSelectedContent`. Third,
   `ActivateTerminalToolWindow` through MCP, which shows the terminal but not the tab. A plugin is the last
   resort (spike ca. 1 Stunde)
12. (low) Show a privacy-reduced Agent ETA summary on the locked screen if a supported route keeps it simple. Proposed
    content: counts per state, the nearest ETA and usage percentages with reset times, with no session titles,
    labels, paths, prompts or account names. Candidate routes on Plasma 6.3.6, none tested yet, are an MPRIS player,
    which the lock screen's media controls (`lockscreen/MediaControls.qml` in the `org.kde.plasma.desktop` shell)
    already show and which would also appear in the panel's media widget; a wallpaper plugin selected for the lock
    screen that renders the summary; or a user-level override of the shell's lockscreen QML, which Plasma updates can
    break. Drop the item if every route needs patched system files or a privileged helper. Evaluate the routes first
    (ca. 30 minutes).
15. (low) A Claude Code session that a handoff started holds no ExitPlanMode approval, so moving it on to Codex forks
    a summary and plans again. Proposal: count such a session as approved from the completed handoff record that
    started it with an approved plan (ca. 1 hour).
16. (next) Investigate the modal still showing *Log in* after login. The original 2026-11-03 report says
    "shows login even after logging in"; the recorded interpretation was that the button failed while `/login`
    worked. On 2026-11-13 the user confirmed that the account-menu login for `sri@ndcom.de` opened a terminal and
    browser, and the native auth-status classification was authenticated. Browser authorization was not completed
    for this check, so the reported post-login state remains unverified. On recurrence, compare native auth status,
    account identity and the widget's cached state after login before changing the launch path (ca. 30 Minuten)
17. (low) Add a toggle for Claude Code's claude.ai push of permission prompts and questions
    (`inputNeededNotifEnabled`, off since 2026-11-04) next to the *Notify when* checkboxes. The key lives in
    `claude/settings.json` of bestcodename/ai, so a flip shows up there as a diff, like a `/config` change.
    Proposal: an `agent-eta claude-push on|off|status` subcommand behind the checkbox (ca. 1 hour 30 minutes)
18. (next, bug) The tray icon's notification badge seemed to show a wrong number, reported on 2026-11-05. No
    snapshot of that moment exists. Until 2.14.0 the badge left out every remote host's sessions, measured on
    2026-11-14; remote hosts shipped in 2.3.0 on the day of the report, so this presumably explains it.
    `summary()` in `agent_eta_model.py` sets `badge_count` to the waiting sessions as soon as one waits, otherwise
    to idle plus overdue, and leaves out dormant sessions and those in state `unknown`. So the badge never counts all sessions and switches meaning with the light. Next time it looks
    wrong, save `agent-eta list --json` and a screenshot of the badge and popup, then decide whether the count
    or the expectation is off. The same snapshot settles a Claude Code session shown under Needs you between
    turns while its background task ran (2026-11-12, not reproduced on 2.1.323 on 2026-11-13, where the registry
    reported `shell` and the session stayed in Working). Fix with a regression case in `test_model.py`
    (ca. 30 Minuten)
20. (low, proposal) Rename sessions from agent-eta, requested on 2026-11-05. Names are only read today, from
    Claude Code's `custom-title` or `ai-title` and Codex's thread name (see [docs/agent-eta.md](docs/agent-eta.md)).
    1. **`agent-eta rename <session> <name>`** plus a row action in the widget. It renames the session in its agent,
       for Claude Code presumably by typing `/rename <name>` into it rather than writing its transcript, and sets
       the Konsole tab title over D-Bus (`/Sessions/<n>`, next to `title` in `agent_eta_konsole.py`), which the
       window caption follows. A PhpStorm terminal tab has no such route, see #6 (ca. 1 Stunde 30 Minuten)
    2. **`agent-eta rename --all`**, which asks each idle session for the shortest fitting name of its current work,
       checks that the answer differs from every other session's name, and applies it through 1. A working session
       is skipped rather than interrupted, and the answer must not land in the session's own work as a turn of
       substance. Delivering the prompt needs the same input route as 1, through Konsole, tmux or dsh
       (ca. 2 Stunden)
22. (low, proposal) A desktop Codex thread drops out of the list while the desktop app is closed. Since 2.4.1 a
    `codex exec resume` of a desktop thread keeps it listed through the app's app-server, but with the app closed
    the exec's `SessionEnd` still removes it. On 2026-11-06 the thread "Deploy Docmost on Proxmox", which a Claude
    session drives with `codex exec resume`, vanished after each turn that way. Proposal: keep a thread with
    `source` `vscode` after a client's `SessionEnd` without a holder, idle until `SESSION_IDLE_TTL`, and let its row
    open `codex://threads/<id>`, which starts the app. It contradicts the rule in
    [docs/agent-eta.md](docs/agent-eta.md) that navigation never falls back to a desktop link without a verified
    Codex process, so decide that rule first (ca. 1 Stunde)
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
       macOS; a `macos-latest` job in `.github/workflows/tests.yml` runs the suite (ca. 4 hours)
    2. **Menu bar frontend.** A SwiftBar plugin under `macos/` renders `agent-eta list --json --all` and is tested
       against the contract fixtures; a native SwiftUI app follows only if the plugin falls short, and it gets a
       repository of its own only if its signing and release cycle demand one (ca. 2 hours)
    3. **Managed sessions and handoff.** tmux runs on macOS, but the owned systemd scopes and `systemctl --user
       freeze` have no launchd equivalent; candidates are a process-group `SIGSTOP`/`SIGCONT` and a Terminal.app or
       iTerm2 viewer through `osascript`. These stay Linux-only until 1 and 2 run (ca. 8 hours)
    4. **Distribution beyond this workstation.** On 2026-11-12 the skills marketplace Agensi.io offered by mail to
       list agent-eta's skills and commands for Claude Code, Cursor, Copilot and other agents, non-exclusive and free
       to list with 70 % of each sale. agent-eta ships no skill, command or plugin manifest today, since `install.sh`
       links the tool and the hooks are wired by hand in `~/.claude/settings.json` and `~/.codex/hooks.json`, and the
       public repository has no license. Proposal: a license first; then a Claude Code plugin in this repository whose
       `hooks/hooks.json` replaces the hand wiring and whose `.claude-plugin/marketplace.json` makes it installable
       with `/plugin marketplace add bestcodename/agent-eta`; Codex keeps its hand-wired hooks; a third-party listing
       such as Agensi only once 1 and 2 run, because the tool is Linux- and KDE-bound until then. Before listing,
       survey the other marketplaces for skills and plugins and record for each the share of a sale that goes to the
       author and to the platform, requested on 2026-11-13 (ca. 2 hours; the license ca. 10 minutes; the survey
       ca. 30 minutes)
24. (low, proposal) Install tmux 3.7c from trixie-backports on stefan-desktop and stefan-notebook and add it to the
    workstation setup of [bestcodename/ai](https://github.com/bestcodename/ai). On 2026-11-11 at 17:41:45
    `tmux detach-client -t /dev/pts/5`, run against a duplicate Konsole viewer, crashed the tmux 3.5a server and all
    four Claude sessions in its panes died. The backtrace of core 3000632 (Debian debuginfod) shows the SIGSEGV in
    `server_client_check_modes`, which reads `c->session->curw->window`; the crashing client is `/dev/pts/5` with
    `CLIENT_EXIT_DETACH`, and its session `view-80b5f2bfc101` was already destroyed (`curw` NULL, no references).
    In 3.5a `server_client_detach` leaves `c->session` set and `server_check_unattached` destroys the
    `destroy-unattached` session without taking clients off it. tmux 3.7c guards that read; only master also takes the
    clients off first. agent-eta never detaches a client, and its viewers now close through `kill-session`, which takes
    clients off before destroying. The private server keeps 3.5a until it restarts, which ends every agent, so switch
    while none runs and run the test suite against 3.7c first (ca. 15 Minuten). On 2026-11-13 a viewer on the desktop's
    3.5a server closed twice while its agent ran, right after another window's pane died (16:30:56, 16:32:17); on
    3.7c on 2026-11-17 an isolated server closed only the dead window's viewer. On recurrence capture
    `/proc/<server pid>/exe -V`, `list-clients`, `show-hooks -w -t <dead window>` and `journalctl --user` around it
27. (low) Install Qt 6's `qmltestrunner` on stefan-desktop and add it to the workstation setup of
    [bestcodename/ai](https://github.com/bestcodename/ai). `test_qml.Qml.test_widget_qml` is skipped here on
    2026-11-11 for lack of it, so widget changes are only tested on the notebook (ca. 10 Minuten)
29. (next, proposal) Audit user-facing defaults and make useful behavior configurable through the existing widget
    settings and CLI configuration, requested on 2026-11-11. New widget sessions already have a CLI/desktop default
    and a one-launch menu override. Review session-click behavior, terminal and IDE commands, session visibility,
    notification rules and the model, effort and permission settings in #21. Reuse native client settings and
    existing environment overrides; keep process ownership and live-writer checks mandatory. Propose the remaining
    options and their implementation effort after this audit (ca. 1 hour)
32. (next, proposal) Apply the global tooltip rule across Agent ETA, requested on 2026-11-11. The settings pages have
    their tooltips since 2.24.0, with the pattern of `configAppearance.qml` and the test
    `test_settings_controls_explain_themselves`. Open are the account and session context-menu actions in
    `FullRepresentation.qml`, then the remaining controls and unclear icons, status indicators and abbreviations.
    Explain purpose, effect or disabled state instead of repeating labels. Keep essential information visible and
    provide accessible names. Use `QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay` for native timing, with pointer
    hover and keyboard focus. Add focused QML coverage for both context menus, including focus and disabled states,
    and check them in Plasma (ca. 1 hour)
33. (low, proposal) Offer Claude the same configurable CLI/desktop launch default and one-launch context-menu
    override as Codex, requested on 2026-11-11. Support both the saved default directory and a chosen directory,
    keep CLI as the initial default, and store each provider's preference independently. First verify the native
    desktop launch route on the target OS and whether it preserves the selected Claude account and project folder.
    If that route is unavailable, explain why instead of silently opening a different account. Reuse the existing
    launch pipeline and configuration; add focused command and QML tests for defaults, overrides, directory choice
    and account isolation, plus tooltips under #32 (ca. 1 hour 30 minutes)
34. (low, proposal) A flaky Python test. On 2026-11-12 one full run of `python3 -m unittest discover -s .` on
    stefan-notebook ended with `FAILED (failures=1)` and four reruns passed; the failing test was not captured. On the
    next failure, record its name with `python3 -m unittest discover -s . 2>&1 | grep -E '^(FAIL|ERROR):'` and fix
    the race behind it (ca. 30 minutes)
36. (proposal) Expand the usage progress bar's time span across repeated quota resets, requested on
    2026-11-12. For `n` seven-day usage periods, show a span of `n × 7 days` instead of always showing seven
    days. Anchor the expanded timeline to the actual reset deadlines of all relevant usage limits, including
    different accounts, reset times and window lengths, rather than multiplying nominal durations alone.
    Define how the period count initializes, increments and persists, and keep every reset boundary and the
    current period's usage readable. Cover differing deadlines, the first period, multiple resets and missing
    history with tests (ca. 1 hour). Reuses the reset-boundary helper of #53, which comes first
38. (low, proposal) Rename the project to Agent Desk and the repository slug to `agent-desk`, requested on
    2026-11-13. The name should cover sessions, accounts, usage limits and handoffs. Verify the GitHub repository
    and any GitLab mirror mapping before renaming either service. Introduce `agent-desk` as the primary command
    while retaining `agent-eta` compatibility. Update package and widget display names, repository URLs,
    installation, hooks and external callers without losing saved settings or runtime ownership (ca. 2 hours)
39. (proposal) Collapsible subtask bars in active session rows, requested on 2026-11-13. `SessionRow.qml` shows a
    `TaskRow` for every entry of `session.taskItems`. A widget setting chooses what a collapsed row keeps: all subtask
    bars, the longest and the earliest ETA, only the longest, or only the earliest; a click expands the row to all
    bars. Default all, placed on the Appearance settings page; test each mode, equal ETAs and a single entry
    (ca. 30 minutes)
40. (proposal) Open sessions on the device the user is using, requested on 2026-11-13. A click opens or raises a
    viewer on the machine whose widget was clicked, and a remote session opens through `ssh -t HOST agent-eta attach`
    (docs/agent-eta.md, Remote hosts).
    1. **Default device setting.** This machine, a host from `remote_hosts` or automatic, for new launches and for
       attach; stored in `config.json` and the widget settings, default this machine (ca. 30 minutes)
    2. **Automatic detection.** The current device is the one whose graphical session is unlocked and not idle
       (`loginctl show-session <id> -p Type -p LockedHint -p IdleHint`), read locally and over the existing BatchMode
       SSH; an ambiguous result falls back to the default, and `DISPLAY` is never forced on another host
       (ca. 1 hour)
41. (proposal) Close the gaps between the Codex and Claude Code integrations, requested on 2026-11-13. Known
    gaps are filed as #2 (Codex process match), #15 (handoff without ExitPlanMode approval), #22 (desktop Codex thread
    drops out) and #33 (Claude lacks the CLI/desktop launch default), and docs/agent-eta.md names more: Claude Code
    background agents and Monitor tasks are not recorded, a Codex thread shows only after its first hook, the Claude
    desktop app opens no specific session, and Codex has no plan-mode flag or command description. Proposal: a parity
    table per feature and provider in docs/agent-eta.md, each gap closed in agent-eta or marked as an upstream limit
    with its evidence, and closable gaps filed or joined to the items above (ca. 1 hour for the table)
42. (low, proposal) Compact `docs/agent-eta.md`, which passed 1000 lines with 2.14.0 (1005 on 2026-11-14) and grows
    further with the parity table of #41. Delete resolved notes, drop text later measurements superseded and merge
    sections that repeat each other, such as the remote-host facts spread over the contract, CLI and widget parts;
    keep it one file (ca. 25 Minuten)
44. (low, proposal) Show the source host of shared Claude usage in the account tooltip. Version 2.14.1
    selects newer peer readings for the same authenticated identity; source attribution is not displayed yet.
    Preserve the native reading timestamp and local account actions (ca. 30 Minuten)
47. (proposal) An `agent-eta add` reminder stays with a session that moved or was continued under a new ID, as a
    grey `unknown` task-only row under the old name, while the continuation sinks to Dormant without it. On
    2026-11-17 the desktop listed `unknown … claude migrate-sri-servers-proxmox` at 18:55 after an account move. At
    22:15 the notebook listed reminder `add-ff9d1cc5` (vm104 balloon reboot, due 09:45) as `stefanr-98`, bound to
    session `63b1cb88`, whose pid 4095252 ended at 19:38:31. A `claude bg-spare` process (pid 76691, ndcnet) started
    the same second and continued it as `1703c3ed`, which listed as dormant "SRI servers Proxmox migration". The
    continuation's transcript holds all 868 entry `uuid`s of the old one but no lineage key, and rewrites
    `sessionId`. Proposal: for a reminder whose session has no live process, look for a live Claude session whose
    transcript contains the old transcript's last `uuid` and re-own the reminder to it. `agent-eta handoff` and
    `account-tabs` re-own directly, and a host move carries reminders in the tabs file (ca. 1 Stunde 15 Minuten)
48. (low, proposal) Split `agent-eta`, which is past the 2000-line refactor mark, by moving the Claude and Codex
    collectors into `agent_eta_collect.py` (ca. 1 Stunde)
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
    essential, hover and wide; cover both layouts and hover or focus states with QML tests (ca. 1 hour 30 minutes)
51. (low) Cover Codex and Junie chats in PhpStorm, requested on 2026-11-19 (ca. 45 Minuten). Claude chats are
    listed since 2.17.0 and run on the account `jetbrains-ai` since 2.19.0; see `docs/agent-eta.md`, *PhpStorm AI
    chats*. Open:
    - **Codex and Junie.** The four `codex:` chats from 2026-11-05 have no rollout under `~/.codex/sessions`, so check
      where the IDE's Codex keeps them before covering Codex. If it bills the JetBrains AI quota as well, the window
      `claude/jetbrains-ai` needs a provider-neutral name shared by both. Junie (`~/.junie/instances/`, `history.jsonl`) and the
      other ACP registry agents stay out until someone uses them. PhpStorm's own records per chat are
      `~/.config/JetBrains/<IDE>/aia-task-history/<chat uuid>.*`: `.agentsession` holds `<agent>:<session id>`
      (`acp.registry.claude-acp:<claude session>` or `codex:<thread>`), `.events` is `AUI_EVENTS_V1` plus one base64
      JSON event per line, `.usage` holds `{"used", "size", "cost"}` of the context window. The format is internal
      and unversioned; `.unread` stays `true` on dead chats and is no signal
    - **JetBrains AI is not tied to PhpStorm.** Researched on 2026-11-20 from JetBrains docs, not measured here; no
      `junie` binary is installed. Junie CLI signs in with the JetBrains account and bills the AI subscription
      ([quickstart](https://junie.jetbrains.com/docs/junie-cli.html)), with Claude Opus/Sonnet 5.5 among its models
      ([models](https://junie.jetbrains.com/docs/junie-cli-model-selection.html)). The JetBrains Air app's Claude
      Agent chat needs JetBrains AI or an API key ([Air](https://www.jetbrains.com/air/ides/)), and every JetBrains
      IDE shares the quota ([activate agents](https://www.jetbrains.com/help/ai-assistant/activate-agents.html))
    - **Consequences.** agent-eta reads the quota only from PhpStorm's `idea.log`, so use elsewhere shows late or
      never. `ide_client()` and bestcodename/ai's usage guard match only `PhpStorm*`. A Junie CLI session is
      neither listed nor a handoff target
    - **Proposal.** Install Junie CLI and log in, then measure where it keeps the quota and its sessions. Decide on a
      provider-neutral `jetbrains-ai` reading, the ACP rule widened to `JetBrains/[^/]+/acp-agents/`, and Junie CLI
      as a managed CLI and handoff target under the 30-day `handoff` thresholds
52. (proposal, bug) Flag an orphaned PhpStorm ACP agent that still holds a chat's session (ca. 1 Stunde). A second
    variant on 2026-11-19 16:17: a `claude-agent-acp` 0.108.1 pair started 45 s before the chat's 0.109.0 pair and
    stayed idle under `systemd --user` with its own session id, which no `aia-task-history/*.agentsession` and no
    transcript named. The modal showed it as an extra row `docs-7d`; a SIGTERM to the old node removed it.
    Detection should also cover a PhpStorm session id that no `.agentsession` names. On
    2026-11-19 one Claude session id was listed twice, `idle` and `working`. PhpStorm had started a new
    `claude-agent-acp` for the chat at 12:58, and the old pair (node and `claude`, started 2026-11-18 23:50) lived
    on under `systemd --user` with no process holding the other end of its stdin or stdout pipes, still keeping the
    transcript open. A graceful SIGTERM to the old node ended both. Proposal: when two live processes share a
    session id, mark the one whose ACP node is parented by `systemd --user` and whose stdio pipes have no other
    holder as `orphaned` in `list` and the widget, and offer the stop as an action rather than doing it
53. (next) Show per account how many resets of each usage window are left, for Codex and Claude, requested on
    2026-11-19 with raised priority (ca. 45 Minuten). Pure calculation, no history: the resets of a window from
    now up to a horizon are the `k >= 0` with `resets_at + k * minutes * 60 <= horizon`, 0 when `resets_at` lies
    past it, none for a window without a known reset or one whose reset already passed (usage_view() treats it as
    unknown). Calculated on 2026-11-19 at 14:00 with 01.12. 00:00 local as horizon: codex `7d` (24.11. 09:29) 1,
    `5h` (20:11) 54; `claude@ndcnet.de` `7d` 2, `5h` 55; `sri@ndcom.de` `7d` 2, `5h` none, its 01:00 reset passed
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
    2026-11-19 (ca. 1 Stunde). `run-local.sh` calls `agent-eta add --agent local --pid $$` from the Claude
    session's Bash, and `cmd_add` stores `current_session()`, so the task carries that Claude session's id, pid and
    name. The model then builds a synthetic `local` row named `docs-d6` after the Claude session instead of the
    label `qwen3-coder:30b-a3b-q4_K_M on agent-eta`, with the Claude pid 517727 rather than goose's. Its
    `project_root` is `~/PhpstormProjects/private`, because `project_root()` takes the first level below
    `PROJECTS_ROOT` before the `.git` probe when the repository is not among PhpStorm's recent projects, so a cwd of
    `agent-eta/.handoff/wt` lands on `private`. Proposal: an `add` with an `--agent` other than the caller's
    records no caller session and names the row after its label; `project_root()` probes `.git` (a worktree's
    `.git` file leads to its main repository) before the first-level fallback; the jump of a pid-only local row
    raises the terminal or PhpStorm window of the session that started it, which needs a `parent` field.
    Jump not clicked yet; the wrong target is read from `list --json`

55. (proposal) Configurable decimal places for the shown usage percent, requested on 2026-11-20 (ca. 20 Minuten).
    Only the JetBrains AI window carries a fraction: `list --json` on 2026-11-20 read `98.96986633093525` for
    `claude/jetbrains-ai`, while Claude (`46.0`, `8.0`, `100.0`) and Codex (`0`, `100`) report whole percents, so
    a decimal there would only print `.0`. Proposal: one `usage_decimals` setting (0 to 2, default 0) in
    `~/.config/agent-eta/config.json`, settable with `agent-eta config set` and on the widget page *Usage limits*,
    applied by the CLI `percent()` and the widget `percent()` to fractional readings only. The block cutoff keeps
    comparing the whole percent, so a shown `98.97%` against a 99 % cutoff still counts as blocked

56. (proposal) The managed tmux server keeps a dead `SSH_AUTH_SOCK`, measured on 2026-12-01 (ca. 15 Minuten).
    Started from an SSH session, the server holds that session's forwarded agent socket (`/tmp/ssh-*`) in its
    global environment, so every later agent session fails ssh and git push with `Permission denied (publickey)`
    once the connection ends. Both hosts were affected: the notebook's server started 2026-12-01 00:10:12, the
    desktop's 2026-11-30 23:17:51, and both sockets were gone. Proposal: point it at the host's own agent
    (`/run/user/1000/openssh_agent`) when the server starts
57. (proposal, bug) The JetBrains AI window ignores the binding limit, measured on 2026-12-01 (ca. 25 Minuten).
    The share is `current / maximum` of `tariffQuota`, but `available` can be lower than `maximum - current`.
    In `idea.log` on stefan-notebook both always summed to the maximum until 2026-11-20 (27,513,623 used plus
    286,377 available of 27,800,000). After the reset of 2026-12-01 `current` is 0 while `available` is
    5,696,722, so the window shows 0% where only 20.5% remains, and the 97% warning comes far too late. The
    second limit is presumably a budget shared on the company license (`userId=null`); the license admin's AI
    usage page settles it. Proposal: take the share as `1 - available / maximum`, with a test from both lines
