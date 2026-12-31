# agent-eta

`agent-eta` lists every running Claude Code, Codex, dsh and local-model session on a Linux machine with its state, its
ETA and its background tasks, and shows the usage windows of every account. Claude chats in PhpStorm's AI panel are
listed as Claude Code sessions marked PhpStorm, on the account `jetbrains-ai` with the monthly JetBrains AI quota as
its usage. Sessions waiting for an answer come first.
Claude branches with a generic name show the source title followed by `(Branch)`. The assigned desktop name
serves as a fallback. Renaming a branch in Claude takes precedence.
Completed Codex turns stay idle even when a rejected command misses its completion hook; unanswered native questions
show as waiting. An open asynchronous question stays green in Working while its turn continues, with the label
"working, question open". A permission request still needs attention. A Plasma 6 tray widget shows the same overview,
shows a session's existing terminal on click and offers account
actions such as starting a session, logging in and moving all Claude Code sessions to another account.
New sessions from the widget use the CLI by default. **Use CLI by default** in the widget settings selects the
Codex launch client; its account menu also offers the other client for a single launch.
`agent-eta handoff` moves a session between Claude Code and Codex with its plan, by hand or at a usage limit.
If its controller dies, the next listing reports interrupted ownership and recovery instructions. It never thaws
the source automatically. Confirm the destination has stopped before using the recorded recovery command.
Account-menu handoffs preserve the selected Claude directory even when the account has no registered name.
Stale Claude usage readings refresh themselves through a hidden CLI start while the 5-hour window is open.
Usage bars show local hours for five-hour windows and weekdays for seven-day windows, anchored to each reset.
**Time labels on usage bars** is enabled by default. Labels adapt to the bar width and can be hidden in settings.
Each usage window also shows estimated exhaustion at its current average rate on the line above its bar, beside
its reset.
Usage limits count an account as blocked from 99 % of a window and set the handoff thresholds, per window and per
agent, with `agent-eta config` or the widget's *Usage limits* page.
The widget's usage block and its *Room left* and *Blocked* parts fold by a click on their headings.
Stale readings have no estimate; windows projected to last until reset say so.
Configured remote hosts contribute newer Claude usage when both hosts authenticate the same login fingerprint.
Readings expire after five minutes and peers after one minute. Login state, account actions and Codex usage stay local.
Both hosts need a version that exports login fingerprints. `--local` exports only native readings to prevent feedback.

Hooks and the agents' own session registries fill the list, so an agent only has to write down the ETA it states anyway.
Run process-aware listing on the host. A sandbox with a different PID namespace is refused before it can delete
host session records; explicit `add` and `done` commands remain usable inside the sandbox.
Codex command rows also close on native execution completion when a PostToolUse hook is missed, including during
an ongoing turn. Manual reminders remain until their own lifecycle ends.

## Install

```sh
git clone git@github.com:bestcodename/agent-eta.git ~/PhpstormProjects/agent-eta
~/PhpstormProjects/agent-eta/install.sh
systemctl --user restart plasma-plasmashell.service   # load a new or changed widget
```

The installer links `~/.local/bin/agent-eta` to the checkout, so a `git pull` updates the CLI. The widget is a copy in
`~/.local/share/plasma/plasmoids`, so it needs the installer and a plasmashell restart after each change.

Requirements are Python 3.11 or later with the standard library only (CI runs 3.13), and Plasma 6 for the widget. The Claude Code
account features use `claude-account` from [bestcodename/ai](https://github.com/bestcodename/ai) when it is on `PATH`
or in `~/.local/bin`, and the usage windows come from that repository's `scripts/claude-usage/statusline.py`.
Managed CLI sessions and cross-provider handoffs require tmux and a running systemd 254+ user manager.
Optional KDE workspace placement requires [kdotool 0.3.0 or later](https://github.com/jinliu/kdotool) and KWin 6.
It preserves desktop IDs and skips uncertain matches. See [workspace synchronization](docs/workspaces.md).
Install tmux with your package manager before running the installer. A private tmux server hosts agent terminals
independently of viewers and handoff controllers. Konsole is the default viewer; `AGENT_ETA_TERMINAL_BIN` can select
another terminal supporting `-e`. Closing the viewer leaves agents running; explicitly ending an agent stops it.
A viewer closes once its agent ends, instead of showing another agent. Viewers run the running tmux server's own
binary, so a tmux upgrade does not break new viewers before the server restarts.
Each pane keeps a separate launcher so tmux's own scope tracking cannot move the agent out of its owned scope.
Ended terminal records and launcher folders are pruned after cancellation and during terminal lookup. Cleanup
retains anything with a live pane, launcher group, active scope or uncertain ownership.
The launcher clears inherited `NO_COLOR` so automation tools cannot force an interactive agent into grayscale.
It preserves `TERM` and `COLORTERM`; explicitly supplied launcher settings still take precedence.

## Usage

```sh
agent-eta                          # sessions, their tasks and the usage windows
agent-eta add --eta 10m --label "Run the test suite"
agent-eta set <id> --eta 30m       # a revised ETA replaces the old one
agent-eta set self --eta 30m       # the same from inside a background script, for its own row
agent-eta done <id>
agent-eta turn --eta 20m --label "Long refactor"
agent-eta list --json --all        # what the widget reads, contract schema 1
agent-eta pace codex --wait        # sleep until no usage window runs ahead of its tick
agent-eta pace codex --window 5h   # check only the 5h window
agent-eta account launch claude:NAME --directory /trusted/project
agent-eta account launch claude:NAME --cli --model opus --effort max --permission-mode plan --prompt 'Review this project'
agent-eta account launch codex --cli --directory /trusted/project
agent-eta attach claude:<session>   # show the existing managed terminal; the claude:<pid> key works too
ssh -t HOST agent-eta attach claude:<session>   # the same from another machine
agent-eta remote add HOST           # HOST's sessions join the widget's list, orb and notifications
agent-eta account-tabs FILE         # start a claude-account handoff's tabs in managed tmux
agent-eta handoff claude:<session> --to codex   # continue a session's plan in Codex
agent-eta account launch codex --cli --directory /project --jira-key PROJECT-123
agent-eta workspace snapshot > workspace.json
agent-eta workspace apply < workspace.json      # preview only
agent-eta workspace apply --apply --json < workspace.json
agent-eta workspace assign codex:<session> PROJECT-123
agent-eta workspace assign codex:<session> --clear
```

A handoff refuses a folder the destination client does not trust yet, and its message names the command that opens
the client there once to accept the trust question.

Managed Codex resumes are listed idle before their first prompt, and a managed Claude launch at the folder-trust dialog
as waiting. Local launch and attach succeed only after a viewer attaches; remote attach requires its SSH viewer to stay
running through a short settling period, and a failed one keeps its window open with the error.
For a newly opened ticket viewer, Agent ETA retries window detection for up to two seconds before placement.
Managed CLI rows focus the window already showing their pane, or open a window of their own. Inside a viewer, a
click on a status-line tab switches agents. An agent shows in at most one local viewer; selecting one that another
viewer shows points at that viewer instead. An attach from another machine (`--host`) always opens a viewer of its
own. `"viewer_duplicates": true` in `~/.config/agent-eta/config.json` allows duplicates.
Remote navigation reuses matching SSH viewers opened manually with `agent-eta` on PATH or through a full path.
An idle session whose only open entries are reminders not due yet is listed with the working sessions;
`"reminder_sessions": "needs_you"` in the same file keeps it under Needs you.
For local dsh, the widget focuses the Firefox window whose front tab shows the session, on the desktop in view first.
Existing desktop threads open in the app. Unmanaged CLI sessions remain visible but must be closed and resumed with
`agent-eta account launch ACCOUNT --cli --resume SESSION_ID --directory DIR` before cross-provider handoff.
Resuming a session with a live writer is refused; a session that only an open ETA keeps listed has none.
Existing clients are never moved into tmux.

Claude launches accept `--model`, `--effort`, `--permission-mode` and `--prompt`, including with `--resume`.
These options apply to that launch and keep the chosen account and managed terminal. Omitted settings use native
defaults. Use this route for takeover sessions instead of hand-written Konsole commands. Codex rejects these
Claude-only options.

The hooks for Claude Code and Codex, every command and the widget are described in
[docs/agent-eta.md](docs/agent-eta.md).

## Tests

```sh
python3 -m unittest discover -s . -v
node --test --test-isolation=none test_plasmoid.mjs
```

The QML tests in `test_qml/` need Qt 6's `qmltestrunner` and the Plasma 6 QML modules, see
[docs/agent-eta.md](docs/agent-eta.md#tests).
CI reports Python test failures as GitHub annotations, including their tracebacks.
`.gitlab-ci.yml` provides Python, JavaScript and QML test jobs for GitLab runners as well.

## Changelog and roadmap

See [CHANGELOG.md](CHANGELOG.md) and [TODO.md](TODO.md). Before 1.0.0 agent-eta lived in bestcodename/ai under
`scripts/agent-eta`.

## License

MIT, see [LICENSE](LICENSE).
