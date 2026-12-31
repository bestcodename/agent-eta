# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- TODO 56, second occurrence, cause and fix of the dead agent socket, high priority
- TODO 84, one task shown as three rows that do not agree
- TODO 65, every window opens directly on its virtual desktop, tested way with a KWin script, high priority
- TODO 83, a focus click misses an SSH viewer whose remote command is one string
- TODO 82, an older usage reading replaced a newer one
- TODO 81, usage readings without an answer time
- TODO 64, waiting for the pace shows as overdue
- TODO 66, a daily share of the 7d window across accounts, high priority
- TODO 67, pace gate across accounts
- TODO 68, launch into an untrusted folder
- TODO 71, usage probe without Remote Control
- TODO 72, split test_agent_eta.py
- TODO 73, sessions indented below the session that steers them, with a configurable group placement
- TODO 74, `agent-eta wait` for a steered session
- TODO 75, redeemable usage resets per account
- TODO 76, guarded note to a managed session
- TODO 77, wake a session whose background task is overdue, high priority
- TODO 78, model, effort, context and mode per session row, with a view setting

### Changed

- TODO 65, viewers on the wrong virtual desktop a third time
- TODO 47, a sixth reminder left behind by an account move
- TODO 68, stored trust of a parent folder covers a launch folder
- tests: invented accounts and paths
- `TODO.md`, `docs/`: descriptions shortened
- TODO 47, high priority after the fifth occurrence
- TODO 41, two more gaps of the Codex integration
- `composer.json`: author address

### Removed

- TODO: inline effort estimates and account addresses (public repo)

## [2.29.8] - 2026-12-31

### Fixed

- A command that outlives its closed Claude Code session no longer keeps the row working. The row stands grey under
  Needs you as "session ended, task runs on"

## [2.29.7] - 2026-12-31

### Fixed

- Sessions of dsh 0.4 are listed, whose logs carry a new version number in their name
- A dsh that node starts behind a preloaded module (`node --import …`) is recognised

## [2.29.6] - 2026-12-31

### Fixed

- The jump to a dsh session works again when the page title names a session, and it takes the window that shows it,
  on the desktop in view first

## [2.29.5] - 2026-12-31

### Fixed

- A dsh session opened with "New session" and never used no longer stands at the top of the list

## [2.29.4] - 2026-12-31

### Changed

- The dsh action focuses a single existing DeepSeek Harness window.

## [2.29.3] - 2026-12-30

### Fixed

- An account shows as logged in right after its login instead of up to five minutes later

## [2.29.2] - 2026-12-27

### Fixed

- The estimate on a usage bar counts to the account's cutoff instead of 100 %, and a blocked window reads
  "cutoff reached" instead of a run-out time

## [2.29.1] - 2026-12-26

### Fixed

- ticket placement waits for Konsole and KWin to identify newly opened viewers
- Claude branch rows show the source title or assigned desktop when Claude supplies a generic branch name

## [2.29.0] - 2026-12-26

### Added

- `agent-eta set self`: new ETA for the background command a script runs in
- `pace`: renews an old, incomplete or ended Claude reading first
- account field `read_at`, time of the answer behind a usage reading

### Changed

- `pace --wait`: row of its background command reads „waits until HH:MM“, deadline moves behind the wait
- `pace`: exit 1 or 2, never 0, on a Claude reading that could not be renewed

### Fixed

- opening a session no longer recreates virtual desktops closed since its capture
- the old usage an idle session repeats no longer replaces a newer reading, also between hosts

### Removed

- TODO 79 and 80, the pace waits of TODO 64 and the missing 5h reading of TODO 67, done

## [2.28.4] - 2026-12-11

### Fixed

- Usage probe renews readings again; Remote Control override removed

## [2.28.3] - 2026-12-11

### Fixed

- Claude readings count as current for 20 minutes only for authenticated accounts

## [2.28.2] - 2026-12-11

### Fixed

- Usage probe waits up to 60 seconds
- `Probe paused, no 5h window` only for authenticated accounts

## [2.28.1] - 2026-12-11

### Fixed

- Usage probe starts without a Remote Control session
- Claude readings stay current until the probe is due
- Account note `Probe paused, no 5h window` instead of `Stale reading` while no 5-hour window is open

## [2.28.0] - 2026-12-11

### Added

- Hidden Claude CLI start renews usage readings older than 15 minutes while the 5-hour window is open
- `AGENT_ETA_NO_USAGE_PROBE=1` turns it off

## [2.27.1] - 2026-12-10

### Fixed

- Claude identity comes from the CLI token's owner, not the desktop app's `oauthAccount`
- Desktop app sessions are labelled with the account the app signed in with

## [2.27.0] - 2026-12-10

### Added

- `account list` reports private Claude accounts (`claude-account add --private`)

### Changed

- Bulk handoffs never move work Claude or Codex sessions to a private account
- An automatic Claude account choice skips private accounts

## [2.26.0] - 2026-12-02

### Added

- `agent-eta pace --window NAME` checks only the named usage windows
- TODO 63, cutoff scaled by open session count, and TODO 64, handoff shell sessions shown working
- TODO 65, launch onto a named virtual desktop, and TODO 66, 7d budget spread over the 5h windows left

## [2.25.0] - 2026-12-01

### Added

- `agent-eta pace ACCOUNT [--wait]`: exit 0 while no usage window of the account runs ahead of its tick

### Changed

- TODO #60 filed (proposal): open a headless `codex exec` row as a read-only live view
- TODO #61 filed (proposal, bug): `agent-eta handoff --dry-run` accepts an unknown Claude account
- TODO #62 filed (proposal): `workspace` sync ignores viewers of remote sessions and never prunes desktops
- TODO #47 raised to next, bug: a second case on 2026-12-01 after a file handover, with an orphan row and `adopt` as the first fix

## [2.24.1] - 2026-12-01

### Fixed

- The JetBrains AI window counts the quota's `available`, which can bind before `maximum - current`

### Changed

- TODO #51 and #52 dropped with the JetBrains AI rule of bestcodename/ai
- TODO #59 filed (proposal, test): four tmux tests fail over SSH on stefan-notebook
- TODO #57 filed (proposal, bug): the JetBrains AI window ignores the binding `available` limit
- TODO #56 filed (proposal): the managed tmux server keeps a dead `SSH_AUTH_SOCK`

## [2.24.0] - 2026-11-21

### Added

- Tooltips and accessible descriptions on the settings pages *General*, *Sessions and Launching*, *Appearance* and
  *Notifications*
- QML test that every settings control explains itself, enabled and disabled

### Changed

- Settings tooltips, including those of *Usage limits*, wait for Plasma's tooltip delay
- TODO #32 narrowed to the context menus and the remaining controls

### Fixed

- `test_handoff.py` commits unsigned, so a signing setup no longer stalls it locally

## [2.23.0] - 2026-11-20

### Added

- Usage limits per agent: `usage_block` and `handoff` take overrides for `claude`, `codex` and `jetbrains` and an
  `enabled` switch each, beside the section's own
- `agent-eta config get [--json]` and `agent-eta config set KEY=VALUE…`
- Widget settings page *Usage limits*
- `handoff.monthly_percent` for the JetBrains AI window, read by bestcodename/ai's usage guard

### Changed

- Block cutoff default 99 % for every window
- A blocked row shows only the bar of the window whose reset ends the block
- The cutoff compares the whole percent shown
- Codex 5-hour handoff default 100 %
- TODO: 32 notes that its settings-page part suits a local run
- TODO #3 becomes the web app proposal with peer sync, an optional server-only instance and phone access
- TODO #51 widened with JetBrains AI outside PhpStorm; #50 and #32 note the new page; #55 filed for decimal places

### Removed

- `codex_handoff`, replaced by `handoff.agents.codex`

### Fixed

- The CLI rounds percents half up like the widget

## [2.22.0] - 2026-11-19

### Changed

- Widget settings split into four pages, General, Sessions and Launching, Appearance and Notifications; setting keys,
  defaults and saved values stay; **Restore Codex monitoring** moves to Sessions and Launching
- TODO #30 done and removed; #32 and #39 point at the new pages
- TODO #52 covers an orphaned PhpStorm ACP agent with its own session id; #54 filed for a local run's row name and
  jump target
- TODO #53 resets left per account and usage window, priority next
- TODO #53 and #36 linked through one reset-boundary helper; #53 example recalculated

## [2.21.0] - 2026-11-19

### Changed

- Widget: the exhaustion estimate moves to the line above the usage bar, beside the reset, in short form with the full
  sentence on hover

### Fixed

- The JetBrains AI window carries `usage_status`, current for an hour after PhpStorm logged it, so it gets an
  exhaustion estimate instead of "No estimate. No current reading."

## [2.20.0] - 2026-11-19

### Added

- Widget: the usage block splits into *Room left* and *Blocked*; the block and both parts fold by a click, Space or
  Enter on their headings, kept across plasmashell restarts

### Changed

- TODO: flag orphaned PhpStorm ACP agents that share a session id.

## [2.19.0] - 2026-11-19

### Added

- The JetBrains AI quota as usage window `claude/jetbrains-ai` of 30 days, read from PhpStorm's `idea.log`
- `usage_block.monthly_percent` for that window

### Fixed

- PhpStorm AI chats run on the account `jetbrains-ai` instead of the Claude account of `~/.claude`, so that account's
  reached limit no longer files them as stopped, which hid them in the widget
- PhpStorm's recent projects and log are found below `$XDG_CONFIG_HOME` and `$XDG_CACHE_HOME`

## [2.18.0] - 2026-11-19

### Added

- `usage_block` in `~/.config/agent-eta/config.json` sets per window the usage at which it counts as blocked, such as
  99 % weekly; usage windows carry `block_at` and `blocked_by`, the CLI names the cutoff at the reset time, and the
  widget reads `blocked at 99% cutoff` with a tooltip

## [2.17.0] - 2026-11-19

### Added

- Claude chats of PhpStorm's AI panel carry `client: "phpstorm"`, show `PhpStorm` in the widget and get their own
  handoff reason instead of the unmanaged-CLI advice

### Fixed

- A session in a nested PhpStorm project, such as `private/bestcodename/ai`, takes that project from PhpStorm's recent
  projects, so *Jump to window* raises its window instead of any PhpStorm window
- CI: the `workspaces` job's container gets `SYS_NICE`, so `kwin_wayland` starts, and `qt6-wayland`, so the test
  window can open on it

### Changed

- TODO #47 covers reminders of a session continued under a new ID
- TODO #49 plan completion meter, #50 simpler usage section, #51 support for PhpStorm's JetBrains AI agents
- TODO #37 pre-planned: configurable block cutoffs per usage window in `config.json`
- TODO #51 pre-planned: PhpStorm AI chats run Claude over ACP; project root from PhpStorm, client marker, handoff reason
- TODO #50 widened to a modal-wide declutter: details on hover, focus or a large popup
- TODO #51 checks which budget an ACP chat bills, since it runs through the JetBrains proxy

## [2.16.1] - 2026-11-17

### Fixed

- Workspace preview reports no order conflict for duplicate desktop names between matched desktops
- A Claude launch without a session ID names that as the reason it cannot move

### Changed

- Remote viewer match and launch detection simplified
- Docs: `attach` source forms in one sentence

## [2.16.0] - 2026-11-17

### Added

- A managed Claude launch without a registry record, such as one at the folder-trust dialog, lists as waiting
- TODO: #47 reminders stay with a session that moved to another account or host
- TODO: #48 split `agent-eta` past 2000 lines
- TODO: #43 a launched session cannot be attached remotely before its first prompt
- TODO: #44 Claude usage readings go stale on the host without a session of that account
- TODO: #45 a remote attach by the `claude:<pid>` key that `list` shows fails
- TODO: #46 workspace sync refuses a host with duplicate desktop names
- TODO: #44 the newest stale Claude usage reading should win over an older local one

### Fixed

- `attach claude:<pid>` resolves the key `list --json` shows
- A failed remote attach keeps its window open with the error
- The widget shows a failed attach in its footer
- The newest stale Claude usage reading wins over an older local one
- Workspace sync leaves duplicate desktop names unmatched instead of refusing the host

### Changed

- TODO: effort estimates halved, by the user's request of 2026-11-16
- TODO: #43, #45, #46 and the stale usage gap of #44 resolved; #24 records the viewers that closed on 2026-11-13

## [2.15.1] - 2026-11-17

### Fixed

- Workspace commands over SSH set `KDE_SESSION_VERSION`, which kdotool requires

## [2.15.0] - 2026-11-17

### Added

- Optional KWin workspace snapshots, conservative preview/application and verification receipts through kdotool
- Desktop identity preservation, output-relative geometry and managed-session matching
- Explicit or branch-inferred Jira desktop assignments for managed launch, attach and Jump
- Optional placement metadata for native host handoffs and assignment retention across provider handoffs
- Unit coverage and isolated X11/Wayland compositor integration tests

## [2.14.1] - 2026-11-17

### Fixed

- Newer Claude usage from configured remote hosts replaces older local readings for the same authenticated login
- Native-only peer listings prevent shared readings from circulating or extending their freshness

## [2.14.0] - 2026-11-14

### Changed

- Remote hosts' sessions count in the tray orb, its number, the headline and the progress bar
- Remote hosts' waiting and overdue signals notify, with the host in the title; their usage resets stay local
- TODO: item 18 notes the remote sessions the badge left out before 2.14.0
- TODO: proposal 42 to compact docs/agent-eta.md
- TODO: proposals 37, 39 and 40; marketplace survey joins item 23
- TODO: proposal 41 on Codex and Claude Code parity; items 29, 30 and 32 raised to next

## [2.13.0] - 2026-11-13

### Added

- Per-window quota exhaustion estimates at the latest current reading's average rate
- Explicit outcomes for reset-first projections, zero usage, missing history, exhausted quotas and stale readings
- Additive usage exhaustion fields in contract schema 1 and model, formatting and QML regression coverage

## [2.12.0] - 2026-11-13

### Added

- Default-on usage time labels with local hours and weekdays anchored to each window's reset
- Width-aware label thinning, full-date tooltips and daylight-saving-aware clock boundaries
- QML coverage for responsive usage rows, setting bindings and missing deadlines

### Changed

- Usage reset text sits above full-width bars

## [2.11.1] - 2026-11-13

### Fixed

- Ended managed terminal records and launcher folders are pruned after cancellation and during lookup
- Cleanup preserves active scopes, launcher groups, concurrent launches and uncertain ownership
- Launcher file creation shares the lock used by runtime cleanup

## [2.11.0] - 2026-11-13

### Added

- Read-only interrupted handoff reporting with recovery instructions and blocked repeat moves
- Explicit Claude account directory selection for cross-provider handoffs
- Isolated SIGKILL regression coverage with real tmux scopes and fake providers

### Fixed

- Unnamed account-menu destinations retain their selected directory through trust, launch and registration
- Source pause uncertainty is persisted before freezing and cleared after confirmed recovery or retirement

## [2.10.1] - 2026-11-13

### Fixed

- Completed Codex command tasks disappear during active turns when their PostToolUse cleanup was missed
- Native completion reconciliation preserves active tasks and manual reminders

## [2.10.0] - 2026-11-13

### Added

- Managed Claude launches accept model, effort, permission mode and a first prompt, including when resuming
- Launch regression tests cover registered and primary accounts, literal prompts and live-writer refusal

## [2.9.2] - 2026-11-13

### Fixed

- Readers in another PID namespace cannot prune shared host sessions, tasks or turn ETAs
- Codex rows remain registered when sandbox commands attempt a listing

## [2.9.1] - 2026-11-13

### Added

- TODO item 38 proposes renaming the project and repository to Agent Desk

### Changed

- TODO items 5 and 16 record title and login reproduction limits measured on 2026-11-13

### Fixed

- Remote navigation recognizes existing SSH viewers using PATH or an absolute path for the remote CLI
- Remote attachment documentation reflects pre-prompt listing of managed Codex resumes

### Removed

- TODO item 19

## [2.9.0] - 2026-11-13

### Changed

- Local launch and attach wait for a viewer; remote attach checks that its SSH viewer stays running
- Live-writer refusal gives the managed terminal's attach command or the writer's gating restriction

### Fixed

- A managed Codex resume is listed idle before its first prompt

### Removed

- TODO item 31

## [2.8.0] - 2026-11-13

### Added

- `reminder_sessions` setting in config.json
- `labels.reminder_pending` and the session field `awaits_reminder` in `list --json`

### Changed

- An idle session whose only entries are future reminders is listed with the working sessions
- TODO item 18 extended by the Needs you report of TODO item 37

### Fixed

- A Claude Code turn ETA ends at the turn's Stop hook

### Removed

- TODO items 35 and 37

## [2.7.0] - 2026-11-13

### Added

- `agent-eta set` gives a recorded entry a new ETA
- TODO item 34 for a flaky Python test
- TODO item 35 for idle sessions with only future reminders under "needs you"

### Changed

- TODO item 31 extended by the remote attach that reported success without attaching

### Removed

- TODO item 7

## [2.6.2] - 2026-11-12

### Added

- GitLab CI jobs for Python, JavaScript and QML tests

### Fixed

- Codex turns that continue with an open asynchronous question stay green in Working without a waiting badge or notification
- An unresolved permission request stays red even when an asynchronous question is also open

## [2.6.1] - 2026-11-12

### Fixed

- An attach over SSH (`--host`) opens a viewer of its own even when a viewer on the agent's machine shows the agent;
  the viewer guard leaves viewers that came in over SSH alone

### Changed

- TODO item 23 extended by distribution as a Claude Code plugin and marketplace listings

## [2.6.0] - 2026-11-12

### Added

- Each agent shows in at most one local viewer; `attach` and status-line clicks point at the viewer that shows it
- `agent-eta viewer-guard` for the viewers' `session-window-changed` hook
- `"viewer_duplicates": true` in `config.json` allows duplicates
- TODO item 31 for Codex CLI resume visibility, mixed-version tmux viewers and desktop handoff recovery
- TODO item 32 for accessible tooltips across settings, context-menu actions and remaining widget controls
- TODO item 33 for Claude CLI/desktop launch preferences and one-launch context-menu overrides

### Removed

- TODO item 34, now implemented

## [2.5.1] - 2026-11-12

### Fixed

- Viewers run the running tmux server's own binary, so they attach after a tmux upgrade before the server restarts

### Changed

- TODO item 31 narrowed to resume visibility and desktop recovery

## [2.5.0] - 2026-11-11

### Added

- Widget setting **Use CLI by default**, enabled by default for new sessions
- Codex account menu actions for a one-launch client override in the default or a chosen directory
- TODO items 29 and 30 for broader user-facing configuration and settings sections

### Changed

- New Codex sessions from the widget use the managed CLI unless the desktop client is selected

## [2.4.5] - 2026-11-11

### Fixed

- A managed viewer closes when its agent ends instead of showing another agent
- Handoff, attach and `account launch --resume` treat a session that only an ETA task keeps listed as ended

### Added

- TODO item 27 for the QML test runner on stefan-desktop
- TODO item 28 for pruning runtime records of ended terminals

### Changed

- TODO item 24 narrowed to a tmux upgrade, with the measured crash cause

### Removed

- Stale TODO notes on the Codex permission counter-test and the 2026-10-18 bug follow-up
- TODO items 25 and 26

## [2.4.4] - 2026-11-11

### Fixed

- A task of a resumed Claude Code session joins its running session instead of a stale row of its own

### Added

- TODO item 26 for viewers that show another agent after theirs ends

## [2.4.3] - 2026-11-11

### Added

- TODO item 23 for macOS support in this repository

## [2.4.2] - 2026-11-06

### Added

- TODO items 21 and 22 for launch settings and desktop Codex threads while the app is closed

## [2.4.1] - 2026-11-06

### Fixed

- A desktop Codex thread driven by `codex exec resume` stays listed after the exec's `SessionEnd`

## [2.4.0] - 2026-11-06

### Added

- `agent-eta account-tabs FILE`, which starts a claude-account handoff's tabs in managed tmux, for host moves

### Changed

- Viewer terminals start through `systemd-run --user`, so they get the graphical environment over SSH

## [2.3.4] - 2026-11-06

### Added

- TODO item 20 for renaming sessions from agent-eta

## [2.3.3] - 2026-11-05

### Added

- TODO item 19 for remote viewers whose `ssh` argv differs from agent-eta's own

## [2.3.2] - 2026-11-05

### Added

- TODO item 18 for the tray badge count reported as wrong

## [2.3.1] - 2026-11-05

### Fixed

- A remote session's viewer is focused again on the next click, also when Konsole runs `ssh` as `/usr/bin/ssh`
- Opening a managed session no longer picks a viewer that another machine attached over SSH, which left nothing to focus

## [2.3.0] - 2026-11-05

### Added

- `agent-eta attach` over SSH from another machine is documented
- `agent-eta remote add|remove|list|refresh` for SSH hosts whose sessions `list --json` merges as display-only rows
- `list --local` leaves out remote rows
- `attach SOURCE --host HOST` focuses or opens a terminal running the remote attach
- Widget 2.1.0: remote rows name their host, and a remote session in managed tmux opens over SSH

### Changed

- `start_worker` and `check_worker_lock` carry the account refresh worker's lock handling, and `open_terminal` the
  viewer terminal launch, for reuse by the remote hosts

### Fixed

- The documented QML test command sets `QML_XHR_ALLOW_FILE_READ=1`, which the contract tests need

## [2.2.1] - 2026-11-04

### Fixed

- Interactive agent launchers clear inherited `NO_COLOR` while preserving terminal color capabilities

## [2.2.0] - 2026-10-26

### Changed

- The Codex Stop hook hands a thread to Claude Code at 98 % of its weekly window instead of 95 %

## [2.1.0] - 2026-10-26

### Added

- The private tmux server loads agent-eta's own `tmux.conf` with mouse support, 50000 lines of scrollback and agent titles in the status line
- Each viewer gets its own grouped tmux session, so several agents can be shown in separate windows

### Changed

- Navigation focuses the window already showing an agent, or opens a new one instead of switching the existing window
- A handoff moves every window showing its source to the destination

## [2.0.0] - 2026-10-26

### Added

- Managed tmux launch, CLI resume and attachment navigation for Claude Code and Codex
- A private tmux server service and individual agent scopes with verified process identities

### Changed

- Cross-provider handoffs require managed tmux sessions; unmanaged sessions remain visible and can be closed and resumed through the managed launcher
- Konsole is the default attachment viewer and no longer controls handoff lifetime; Codex desktop launches remain available
- The installer requires tmux, and local Claude-account migration reuses its native terminal extension

### Fixed

- Successful handoffs remove the source process and pane before reporting completion
- Failed or cancelled destinations must be confirmed stopped before the source thaws; uncertain ownership keeps the source paused
- Claude receives access to its private handoff folder so reading the plan needs no extra permission approval
- Python test failures include their tracebacks in CI annotations
- tmux's automatic pane scopes cannot move agents out of their owned scopes

## [1.3.2] - 2026-10-25

### Fixed

- Codex CLI rows focus their existing terminal window and Konsole tab instead of opening the desktop app;
  desktop rows keep their thread links. The additive `navigation` field in `list --json` identifies the target
  from verified current process ownership. Shared or remote hosts without a proven UI association explain why
  navigation is unavailable, and older listings retain their existing behaviour
- The QML CI job installs the Plasma5Support QML module and executable data engine required by the runner tests

## [1.3.1] - 2026-10-25

### Fixed

- Handoff destinations start in their own transient systemd user service and a separate Konsole process, so
  controller service cleanup does not terminate them after the source exits
- Terminal execution failures fail the move and thaw the source without ending it

### Changed

- Cross-provider handoffs require systemd 254+; terminal overrides use the same independent service

## [1.3.0] - 2026-10-20

### Added

- A handoff refuses a destination folder that Claude Code or Codex does not trust yet, before
  the source is paused and again before the launch, and names the remedy
- A refused handoff sends a notification outside `--dry-run`
- TODO items 14 to 16 record the late-registration race, the approval lost on a second hop and the plan read
  that asks permission in Manual mode

### Changed

- An approved Claude Code destination starts with `--permission-mode manual`, and its prompt says not to ask for
  approval again

### Fixed

- A native plan the source writes while the handoff waits replaces a forked summary
- `plan_origin` names the plan that was handed over

## [1.2.2] - 2026-10-20

### Fixed

- A handoff to Codex starts the desktop app's bundled CLI with `--no-daemon`, without which it exited at once

## [1.2.1] - 2026-10-20

### Added

- `test_handoff_e2e.py` runs a handoff end to end against a real bash job in a pty with the real collectors and
  the cgroup freezer
- `AGENT_ETA_HANDOFF_REGISTER_TIMEOUT` and `AGENT_ETA_HANDOFF_POLL`
- TODO item 13 records the handoff cases left open

### Fixed

- Countdowns count whole clock minutes, so the widget's `resets in`, `for` and row ETAs and the CLI's REMAINING
  and FOR equal the difference of the clock times beside them; a 06:55 reset read `2h 32m` at 04:22
- The handoff pauses its source with the cgroup freezer in a transient user scope instead of SIGSTOP, which
  handed the terminal of a foreground job back to its shell
- Any error, and SIGHUP to the handoff, thaws the source and records the move
- The handoff resolves the Codex CLI off PATH and refuses before the pause when it is missing
- A Codex destination registers by its first user message, beyond the first 64 KiB of its rollout
- The handoff refreshes progress, next step, git state and command once the source is paused
- The owner of tasks without a live session offers no handoff
- A test meant to turn the source busy after the pause turned it busy before

### Removed

- TODO item 11, the reset countdown

## [1.2.0] - 2026-10-20

### Added

- TODO item 10 records the agreed Python model and widget contract refactor with its acceptance criteria
- TODO items 11 and 12 record the reset countdown fix and the lock screen summary
- QML tests in `test_qml/` for `WindowJumper.qml` and `SessionRow.qml` with Qt Quick Test, a stub
  `org.kde.taskmanager`, `test_qml.py` and a CI job in a `debian:trixie` container
- `agent_eta_model.py`, a pure model that builds one snapshot per listing with effective activity, ETAs, order,
  sections, tray summary, usage groups and notification signals, covered by `test_model.py`
- `list --json` contract schema 1 with `schema_version`, stable keys, `reported_state`, `activity_state`,
  `activity_label`, semantic `light`, `summary`, `sections`, `usage_groups`, `notification_signals` and `labels`
- Contract fixtures in `test_fixtures/contract-v1/`, written by the model and read by the JavaScript and QML tests
- QML tests for contract rendering and for `Runner.qml` timeouts and late answers
- `agent-eta handoff SOURCE... --to claude|codex` hands Claude Code sessions and Codex CLI threads over to the
  other provider with their plan, phase, progress, branch and dirty paths, gated by SIGSTOP and confirmed by the
  destination's registration; Claude to Claude delegates to `claude-account handoff --only`
- `agent_eta_handoff.py` with `test_handoff.py`, which drives the gate with real processes
- Contract sessions carry `handoff` with `available`, `reason`, `targets` and the latest move's `status`
- The Codex Stop hook hands a thread to Claude Code at 90 % of its 5-hour or 95 % of its weekly window, once per
  window, with `codex_handoff` settings in `~/.config/agent-eta/config.json`
- The session menu offers a handoff to the other provider, disabled with the reason, and rows show a pending or
  failed handoff
- Account rows move all Codex sessions to a Claude account and all Claude sessions to Codex, through
  `account handoff ID --from claude|codex`

### Changed

- The widget validates each listing, keeps the last valid one on a failure and names an outdated CLI
- The widget takes order, sections, counts, usage groups and notification eligibility from the contract
- Rows, tooltips, detail lines and the CLI STATE column show the activity label, so an idle owner of a running
  job reads working and a Codex turn with an open async question reads "working, question open"
- `Runner.qml` gives every run its own source and reports a timeout with exit code 124
- The dsh collectors moved to `agent_eta_dsh.py` and the state-file helpers to `agent_eta_store.py`
- `docs/agent-eta.md` documents contract schema 1, the handoff and its triggers

### Fixed

- The dormant toggle names the real 2-hour threshold instead of 12 hours
- A late answer to a timed-out run can no longer reach the callback of a newer run
- A Codex turn that runs on with an open async question is no longer marked stopped by a reached account limit

### Removed

- TODO item 10, done with this release

## [1.1.2] - 2026-10-18

### Fixed

- Discard unfinished Codex hook pairs after Stop or Interrupt so rejected commands cannot keep an idle chat working;
  manual reminders and verified PID or lock jobs remain intact
- Recognize native asynchronous questions until every requested answer arrives, including after Stop; the immediate
  accepted result does not clear the waiting state

## [1.1.1] - 2026-10-18

### Fixed

- Manual reminders without a verified live owner or holder remain unknown in the non-working group, preserving
  deadlines and Mark done without contributing working counts, tray activity or progress
- Idle sessions count as working only with verified running background tasks

### Changed

- Document the existing Codex hook setup including SessionEnd, native review and fresh-event verification

## [1.1.0] - 2026-10-18

### Added

- `agent-eta tab PID...` makes the Konsole tab running one of the pids current over D-Bus and prints its window's
  caption titles; `AGENT_ETA_QDBUS_BIN` overrides qdbus

### Fixed

- The tray's jump raises the Konsole window the session runs in, not the first window of the Konsole process

## [1.0.0] - 2026-10-17

### Added

- Repository of its own, split from [bestcodename/ai](https://github.com/bestcodename/ai) 0.99.1 with the history of
  `scripts/agent-eta`; README, TODO, `composer.json` and a GitHub Actions workflow

### Changed

- `claude-account` is found through `AGENT_ETA_CLAUDE_ACCOUNT_BIN`, `~/.local/bin/claude-account` or `PATH`, no longer
  in a sibling folder of the checkout
- `docs/agent-eta.md` moved here; links into bestcodename/ai are absolute

## Before 1.0.0

agent-eta was versioned with bestcodename/ai until the split. The entries below are the agent-eta lines of that
repository's changelog, under its version numbers.

### bestcodename/ai 0.99.1 - 2026-10-17

#### Changed

- agent-eta plasmoid: a left or right click anywhere on an account's usage row opens the account menu, not only a right
  click on its name; account and session rows show a hand pointer where a click does something

### bestcodename/ai 0.99.0 - 2026-10-17

#### Added

- agent-eta: account menu item "Move all sessions here"

### bestcodename/ai 0.98.2 - 2026-10-16

#### Changed

- TODO.md: the live sync carries the agent-eta modal across both machines, with no cross-host code in agent-eta

### bestcodename/ai 0.97.0 - 2026-10-16

#### Added

- host-sync: `installs` area compares the copies made by this repo's installers with the checkout on each side and
  shows both HEADs; `--apply` reruns stale user installers and their follow-up, such as the plasmashell restart for
  the agent-eta widget, and lists stale root installs with their `sudo -A` command
- host-sync: `installs.json` manifest for the agent-eta widget, the git-guard hooks, dgpu, inference-fan-curve and
  nvidia-runfile, overridable with `HOST_SYNC_INSTALLS`

### bestcodename/ai 0.93.1 - 2026-10-15

#### Changed

- `scripts/agent-eta/agent-eta`: the Codex memory-consolidation sub-agent is never listed and its hook record is
  removed, instead of showing as "Codex memories" until its job finished

#### Removed

- `scripts/agent-eta/agent-eta`: the `internal` field of a session in `--json`
- `scripts/agent-eta/plasmoid`: the jump and copy guard for internal Codex threads

### bestcodename/ai 0.92.5 - 2026-10-15

#### Fixed

- agent-eta: a Codex thread whose usage limit has reset counts as idle since its failed turn ended, as the Codex app
  shows its age, instead of since the reset

### bestcodename/ai 0.92.3 - 2026-10-15

#### Changed

- agent-eta plasmoid: the usage headline (`56% · resets in …`, `blocked · resets in …`) moved from the account name
  row to the status line under it, beside `read Xm ago`, so it no longer reads as part of the entry above

### bestcodename/ai 0.92.2 - 2026-10-15

#### Changed

- TODO.md: item 4.7 records the missing `agent-eta set` for revising the ETA of an existing entry

### bestcodename/ai 0.92.1 - 2026-10-15

#### Fixed

- `scripts/agent-eta/agent-eta`: the Codex memory-consolidation sub-agent, which never fires `Stop`, leaves the list
  once its `memory_consolidate_global` job has finished instead of staying "working" for six hours; it is listed as
  "Codex memories" and marked `internal` in `--json`
- `scripts/agent-eta/plasmoid`: an internal Codex thread offers no `codex://threads/` jump or copy link
- `scripts/agent-eta/plasmoid`: an idle session that holds a running task shows a green dot and keeps the tray orb
  green, matching its place among the working sessions, instead of a yellow one

### bestcodename/ai 0.92.0 - 2026-10-15

#### Changed

- `scripts/agent-eta/agent-eta`: idle sessions turn dormant after 2h instead of 12h, so finished threads leave
  "Needs you"; the `--all` help names the threshold from the constant
- `scripts/agent-eta/agent-eta`: Codex threads archived in the app are left out until unarchived

#### Fixed

- `scripts/agent-eta/agent-eta`: a Codex turn stopped by `usage_limit_exceeded` before any window read 100% waits for
  the reset of the fullest window instead of staying stopped without a due time under "Needs you"

### bestcodename/ai 0.87.0 - 2026-10-15

#### Changed

- The agent-eta guide documents account actions, cache behavior and measured validation limits.

### bestcodename/ai 0.80.0 - 2026-10-06

#### Added

- agent-eta: faint ticks at every hour on the 5h usage bar and at every day on the 7d bar

### bestcodename/ai 0.78.0 - 2026-10-06

#### Added

- agent-eta: a tray widget setting for the half-width of a usage bar's yellow band, as a share of the usage past the
  tick, 66% by default

#### Fixed

- agent-eta: no thin gap of the track between the colour bands of a usage bar

### bestcodename/ai 0.77.0 - 2026-10-06

#### Added

- agent-eta: a tray widget setting that fades the yellow band of a usage bar into green and red, on by default, with
  the width of the fade

#### Changed

- agent-eta: the tray widget's usage bars fill in traffic-light bands, green below the tick, yellow around it and red
  where the usage runs far ahead of the time, and a reached limit yellow up to the tick and red after it

### bestcodename/ai 0.76.2 - 2026-10-06

#### Fixed

- agent-eta: blocked usage accounts ordered by the end of their block again, in table and tray widget

### bestcodename/ai 0.74.1 - 2026-10-05

#### Added

- TODO 2.1 (high): agent-eta keeps a logged-out account in the usage section as `Not logged in`, with an *X* and a
  *Log in* button

### bestcodename/ai 0.74.0 - 2026-10-05

#### Changed

- agent-eta: the usage table and the tray widget order the accounts by the 7-day reset first and the 5-hour reset
  second, instead of by whichever window resets first or the reset that ends a block

### bestcodename/ai 0.73.0 - 2026-10-05

#### Changed

- agent-eta tray widget: the line beside an account with room left names the reset that comes first next to its used
  share, as in `56% · resets in 49m (18:30)`

### bestcodename/ai 0.71.0 - 2026-10-05

#### Added

- agent-eta tray widget: the orb on the icon is a traffic light. It is red with the number of waiting sessions, yellow
  with the number of idle and overdue ones, green while all others work and absent when only dormant sessions exist
- agent-eta tray widget: every usage reset carries its countdown, as in `resets in 49m (18:30)` and
  `blocked · resets in 12h 13m (24:00)`
- agent-eta tray widget: a session's state shows when it began, as in `idle for 1h 5m (17:25)`

#### Changed

- agent-eta tray widget: session rows mark their state with a coloured dot instead of play, pause and stop icons
- agent-eta tray widget: the notification for a session that starts waiting is off by default
- agent-eta tray widget: only a waiting session makes the tray pulse, an overdue one turns the orb yellow

#### Fixed

- agent-eta tray widget: the popup no longer shows a horizontal scrollbar when everything fits

### bestcodename/ai 0.68.0 - 2026-10-05

#### Added

- `agent-eta` lists dsh sessions from dsh's own session logs, every session a running dsh process holds the lock of
  and nobody archived in the web UI, with its state, its waiting reason, its model and its web UI address. A turn that
  fails waits for you as `turn failed (<code>)` and goes dormant after twelve hours. A bash call open for ten seconds
  shows as a task without an ETA.
- `DSH_SESSION_ID` attaches `agent-eta add`, `run` and `turn` to the calling dsh session.
- Tray widget action *Open dsh web UI*, and the model in the detail line of a session.

### bestcodename/ai 0.67.0 - 2026-10-05

#### Added

- `agent-eta` tray widget for Plasma 6 in `scripts/agent-eta/plasmoid`. The icon carries a badge with the sessions that
  need you and a bar for the next ETA, hovering lists the sessions, and the popup shows every session and task with a
  progress bar in agent-eta's sections, dormant ones folded, followed by usage bars with an elapsed-time tick.
- Tray widget row actions to jump to the session's window, open the thread in Codex, open the project in PhpStorm, open
  the folder, copy the resume command and mark an `add` entry done.
- Tray widget notifications for a session that starts waiting, an ETA that turns overdue and a usage limit that resets,
  each switchable, sent once across both panel trays.
- `agent-eta list --json` fields `progress` on tasks and `eta_started`, `progress`, `section`, `pids`, `project_root`
  and `project_name` on sessions.
- `test_install.py` for `install.sh`, and node tests for the widget logic in `test_plasmoid.mjs`, run by the Python suite.

#### Changed

- `install.sh` copies the tray widget into `~/.local/share/plasma/plasmoids` and adds it to every system tray through
  plasmashell's scripting interface.
- `docs/agent-eta.md` describes the tray widget, the new JSON fields and the measurements of 2026-10-05, and
  `README.md` mentions the widget.

### bestcodename/ai 0.66.9 - 2026-10-05

#### Fixed

- `agent-eta` usage keeps the Codex row when the most recently written rollouts carry only null usage readings. It
  searches the five latest rollouts that hold a reading, at most 50 back, instead of the five latest rollouts.

#### Changed

- `docs/agent-eta.md` describes the wider search for the Codex usage reading.

### bestcodename/ai 0.66.7 - 2026-10-05

#### Fixed

- `agent-eta` no longer keeps a Codex thread at `waiting (permission)` after the request was decided. The reader ends
  the wait once the rollout transcript holds the output of the script that was open at the request, which also covers
  requests the auto-review agent decided without asking.

#### Changed

- `docs/agent-eta.md` explains how a permission wait ends, records the auto-review measurements and narrows the
  limit to scripts that wait long for an approved command.

### bestcodename/ai 0.66.6 - 2026-10-05

#### Changed

- `TODO.md` cross-project ranking re-ranked. The agent-eta tray overview moves ahead of the progress bar, sdwa5-vps
  deployment and the desktop off-site backup move up, every unranked item is ranked, the yt-dlp Mac test waits for an
  in-person Mac, the notebook's stable address waits for the second laptop-desktop sync, and the history rewrite is
  scheduled with agent-eta item 1.1.

### bestcodename/ai 0.65.0 - 2026-10-04

#### Changed

- `agent-eta` reads sessions, transcript titles and usage windows from every registered account. With at least two
  accounts the AGENT column reads `claude/<name>`, and the usage table has a row per account.
- `agent-eta` lists a session whose account has a reached usage limit as stopped until that limit resets, unless it
  is working or dormant.
- `agent-eta` separates the session table from the usage table with a blank line instead of `---`.

### bestcodename/ai 0.64.0 - 2026-10-04

#### Added

- `agent-eta` ends with a usage table. For every Claude Code and Codex usage window it shows the used share against
  the share of the window that has passed, the pace as their difference in percentage points with `ahead` or `ok`,
  the time until the reset as REMAINING and DUE, and the age of the reading. Each agent has a row with the worst value
  per column and its windows as `└` rows below. Agents with room left come first and agents with a reached limit follow in a section of their own,
  each sorted by the soonest reset. `--json` carries the windows as `usage`.

### bestcodename/ai 0.63.2 - 2026-10-04

#### Added

- `docs/agent-eta.md` records the first live Codex `PermissionRequest`, which showed the thread as waiting.

#### Changed

- `agent-eta` shows every section of the session table, and an empty one says so, for example
  `(no working sessions)`. This replaces `No agent sessions.` and `(no active sessions)`.

### bestcodename/ai 0.63.1 - 2026-10-04

#### Changed

- `agent-eta` separates its sections with a `---` line. Waiting and idle sessions form the first section, working
  sessions the second, threads stopped by a usage limit the third and dormant sessions the last. The dormant section
  under `--all` no longer has a heading of its own.

### bestcodename/ai 0.63.0 - 2026-10-04

#### Added

- `agent-eta --all` lists dormant sessions, which are idle for more than 12 hours without a running task, in a section
  of their own. `--json` marks every session with `dormant`.

#### Changed

- `agent-eta` leaves dormant sessions out of the list and ends it with a line that counts them.
- `agent-eta` sorts sessions by how soon they need you. Waiting sessions come first, then idle ones, then working ones
  by remaining time, then threads stopped by a usage limit and last the dormant ones, also in `--json`.

### bestcodename/ai 0.62.0 - 2026-10-03

#### Added

- `agent-eta` lists every running agent session with its state, waiting, working or idle, how long it has been in that
  state in a column of its own, its ETA and its background tasks underneath. Sessions waiting for an answer come first. Claude Code sessions
  come from the registry Claude Code writes itself, including `waitingFor`, so they need no hook. Codex threads get
  their state from new `UserPromptSubmit`, `PermissionRequest`, `Stop` and `Interrupt` hooks, and a question asked
  through `request_user_input` or a plan waiting for approval, which no hook sees, from the thread's rollout
  transcript.
- `agent-eta turn --eta DUR [--label TEXT]` sets an ETA for the current turn of the calling session, and it ends on its
  own with the turn. The agent rules ask for it on turns longer than ca. 10 minutes.
- `agent-eta --tasks` keeps the flat task list, and `--json` carries `sessions` next to `tasks`.

#### Changed

- `docs/claude-code-config.md` allows `agent-eta turn` and says where the Claude Code session state comes from.

### bestcodename/ai 0.61.0 - 2026-10-03

#### Added

- `scripts/agent-eta/agent-eta`, which lists the background tasks of every Claude Code, Codex and local-model session
  with their ETAs, shortest first and overdue tasks on top. A Claude Code `PostToolUse` hook records every background
  Bash command with the ETA from its description, and a Codex `PreToolUse` and `PostToolUse` pair records every shell
  call with the ETA from a trailing `# ETA` comment. Neither hook lists a command that already goes through `agent-eta
  run`. `run`, `add` and `done` cover everything else. The reader decides
  for itself whether a task still runs, through its pid and starttime, an `flock` that works across the Codex sandbox's
  pid namespace, or an expiry. `install.sh` links it into `~/.local/bin`, 25 tests cover it, and
  `docs/agent-eta.md` describes it.
- `TODO.md` item 1 now holds the agent-eta follow-ups, which are a progress bar per task, further surfaces such as a
  tray icon, phone notifications and a web app, and process matching for Codex tasks. The Codex hooks passed their
  live counter-test, including the shell calls Codex nests in its code-mode `exec`, and a cross-test with three Claude
  Code and five Codex tasks in parallel passed as well.

#### Changed

- `scripts/llm-handoff/run-local.sh` lists each run in agent-eta with its timeout as the ETA, when the tool is
  installed. The selftest checks the registration through a stub and has 21 checks now.
- `docs/claude-code-config.md` documents the agent-eta hook and the permission rules for `list`, `add` and `done`.
- CI runs the agent-eta tests and lints its installer at the default shellcheck severity.

#### Removed

- `TODO.md` priority item 1.1, the ETA list of background tasks across all agent sessions, which agent-eta now provides.

