"""Bounded native account reads and process launches without handling credentials.

The native clients own authentication. Only allowlisted account metadata and usage
windows cross this boundary; native stderr and full responses never become diagnostics.
"""

import hashlib
import json
import math
import os
import selectors
import shutil
import signal
import subprocess
import time
import uuid
from pathlib import Path


class AccountError(Exception):
    """A safe, user-facing account or launch failure."""


# The Codex CLI bundled with the desktop app. Interactive, it runs only with --no-daemon, measured on
# codex-cli 0.163.0-alpha.10.2 on 2026-10-20.
DESKTOP_CODEX = "/usr/lib/chatgpt/resources/codex"


def executable(kind):
    """Resolve desktop binaries even when Plasma's PATH lacks ~/.local/bin."""
    candidates = {
        "codex": [os.environ.get("AGENT_ETA_CODEX_BIN"), shutil.which("codex"), DESKTOP_CODEX],
        "claude": [os.environ.get("CLAUDE_BIN"), str(Path.home() / ".local/bin/claude"), shutil.which("claude")],
        "claude-account": [os.environ.get("AGENT_ETA_CLAUDE_ACCOUNT_BIN"), str(Path.home() / ".local/bin/claude-account"),
                           shutil.which("claude-account")],
        "terminal": [os.environ.get("AGENT_ETA_TERMINAL_BIN"), shutil.which("konsole")],
        "opener": [os.environ.get("AGENT_ETA_OPENER_BIN"), shutil.which("xdg-open")],
    }
    override = candidates[kind][0]
    paths = [override] if override else candidates[kind][1:]
    for path in paths:
        if path and os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    raise AccountError("%s executable is unavailable" % kind)


def identity(value):
    """Keep an account fingerprint, not an email or a native authentication object."""
    return hashlib.sha256(str(value).encode()).hexdigest() if value else None


def claude_command(account, arguments):
    env = dict(os.environ)
    if account.get("registered"):
        return [executable("claude-account"), "run", account["name"], *arguments], env
    env["CLAUDE_CONFIG_DIR"] = account["directory"]
    return [executable("claude"), *arguments], env


def claude_token_owner(account, timeout):
    """The owner of a registered account's CLI token, from claude-account whoami.

    claude auth status names the account in the state file's oauthAccount, which the Claude desktop app
    overwrites with its own signed-in account. None when the owner is unverified or unavailable, so no
    mismatch is claimed without proof."""
    try:
        result = subprocess.run([executable("claude-account"), "whoami", account["name"], "--json"],
                                capture_output=True, timeout=timeout, text=True)
        data = json.loads(result.stdout)
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return None
    email = data.get("email") if isinstance(data, dict) and data.get("source") in ("state", "token") else None
    return email if isinstance(email, str) and email else None


def claude_read(account, timeout=10):
    command, env = claude_command(account, ["auth", "status", "--json"])
    try:
        result = subprocess.run(command, env=env, capture_output=True, timeout=timeout, text=True)
        data = json.loads(result.stdout)
    except (OSError, subprocess.TimeoutExpired, ValueError):
        raise AccountError("Claude authentication status is unavailable") from None
    # Claude auth status returns a nonzero code when logged out, alongside valid JSON.
    if not isinstance(data, dict) or not isinstance(data.get("loggedIn"), bool) or (result.returncode and data["loggedIn"]):
        raise AccountError("Claude authentication status is unavailable")
    email = data.get("email")
    if data["loggedIn"] and account.get("registered"):
        email = claude_token_owner(account, timeout)
    mismatch = data["loggedIn"] and email and account.get("email") and email.lower() != account["email"].lower()
    return {"auth_state": "mismatch" if mismatch else "authenticated" if data["loggedIn"] else "logged_out",
            "identity": identity(email), "auth_type": data.get("authMethod"), "windows": None}


# Trust is stored per folder path in each account's .claude.json, so the probe folder stays fixed and does not
# follow AGENT_ETA_DIR; the user trusts it once per account.
PROBE_DIR = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "agent-eta/usage-probe"


# How long each Claude Code usage window lasts in minutes, by its name in usage-state.json.
CLAUDE_WINDOWS = {"five_hour": 300, "seven_day": 10080}


def claude_windows(state):
    """The usage windows a usage-state.json names, as minutes, used and resets_at."""
    windows = state.get("windows") if isinstance(state.get("windows"), dict) else {}
    return [{"minutes": minutes, "used": windows[name]["used_percentage"], "resets_at": windows[name].get("resets_at")}
            for name, minutes in CLAUDE_WINDOWS.items()
            if isinstance(windows.get(name), dict) and isinstance(windows[name].get("used_percentage"), (int, float))]


def _reading_of(state_path, session_id):
    """The windows this very session reported to usage-state.json, or [].

    Every open session of the account rewrites the file on each render, an idle one with the windows of its last
    answer. A session without a transcript, as the probe's, records its reading without `windows_read_at`, and a
    render that only kept older windows leaves `windows_seen_at` behind `updated_at`."""
    try:
        state = json.loads(state_path.read_text())
    except (OSError, ValueError):
        return []
    if (not isinstance(state, dict) or state.get("session_id") != session_id
            or state.get("windows_read_at") is not None or state.get("windows_seen_at") != state.get("updated_at")):
        return []
    return claude_windows(state)


def claude_usage_probe(account, timeout=60, directory=None):
    """Start the Claude CLI hidden on a pty until its status line writes fresh usage windows, stop it and return them.

    A bare CLI start sends one quota_check request whose rate limits the status line script stores in
    <config dir>/usage-state.json (measured on Claude Code 2.1.340, 2026-12-11, after 1.5 to 33 s). Sends no
    keys, reads no credentials and discards the terminal output. Raises AccountError when the CLI cannot start or writes no
    reading in time, such as at an unanswered trust prompt."""
    directory = Path(directory or PROBE_DIR)
    directory.mkdir(parents=True, exist_ok=True)
    session_id = str(uuid.uuid4())
    command, env = claude_command(account, ["--session-id", session_id])
    state_path = Path(account["directory"]) / "usage-state.json"
    controller, terminal = os.openpty()
    try:
        try:
            process = subprocess.Popen(command, env=env, cwd=directory, stdin=terminal, stdout=terminal,
                                       stderr=terminal, start_new_session=True)
        except OSError:
            raise AccountError("Claude usage probe could not start") from None
        finally:
            os.close(terminal)
        os.set_blocking(controller, False)
        try:
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                try:
                    os.read(controller, 65536)
                except (BlockingIOError, OSError):
                    pass
                windows = _reading_of(state_path, session_id)
                if windows:
                    return windows
                # Another session's render replaces the file within seconds on a busy account.
                time.sleep(0.1)
        finally:
            _stop_group(process)
    finally:
        os.close(controller)
    raise AccountError("Claude usage probe got no reading in %d s; trust the probe folder or check the CLI's "
                       "rate limits: cd %s && claude-account run %s --debug"
                       % (timeout, directory, account["name"]))


def _stop_group(process):
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        process.wait()
        return
    try:
        process.wait(5)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()


class CodexClient:
    """One private stdio connection, with an overall deadline and bounded buffering.

    This process never starts or resumes a thread. Terminating it cannot terminate the
    desktop app's app-server. JSON-RPC notifications may arrive between responses.
    """

    def __init__(self, timeout):
        self.deadline = time.monotonic() + timeout
        self.buffer = b""
        self.number = 0
        self.process = None
        self.selector = selectors.DefaultSelector()

    def __enter__(self):
        try:
            self.process = subprocess.Popen([executable("codex"), "app-server", "--listen", "stdio://"],
                                            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                            stderr=subprocess.DEVNULL)
            self.selector.register(self.process.stdout, selectors.EVENT_READ)
            self.request("initialize", {"clientInfo": {"name": "agent_eta", "title": "Agent ETA", "version": "1.0.0"}})
            self.send({"method": "initialized"})
            return self
        except (OSError, AccountError):
            self.close()
            raise AccountError("Codex account service is unavailable") from None

    def send(self, message):
        try:
            self.process.stdin.write(json.dumps(message).encode() + b"\n")
            self.process.stdin.flush()
        except (OSError, BrokenPipeError):
            raise AccountError("Codex account service is unavailable") from None

    def request(self, method, params=None):
        self.number += 1
        message = {"id": self.number, "method": method}
        if params is not None:
            message["params"] = params
        self.send(message)
        while time.monotonic() < self.deadline:
            if b"\n" in self.buffer:
                line, self.buffer = self.buffer.split(b"\n", 1)
                try:
                    response = json.loads(line)
                except ValueError:
                    raise AccountError("Codex returned an invalid account response") from None
                if not isinstance(response, dict) or response.get("id") != self.number:
                    continue
                if "error" in response or not isinstance(response.get("result"), dict):
                    raise AccountError("Codex account request failed")
                return response["result"]
            if not self.selector.select(max(0, self.deadline - time.monotonic())):
                break
            data = os.read(self.process.stdout.fileno(), 65536)
            if not data:
                raise AccountError("Codex account service is unavailable")
            self.buffer += data
            if len(self.buffer) > 1024 * 1024:
                raise AccountError("Codex account response is too large")
        raise AccountError("Codex account request timed out")

    def close(self):
        self.selector.close()
        if self.process:
            self.process.terminate()
            try:
                self.process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
            self.process.stdin.close()
            self.process.stdout.close()

    def __exit__(self, *_):
        self.close()


def codex_read(timeout=15):
    with CodexClient(timeout) as client:
        account = client.request("account/read", {"refreshToken": False}).get("account")
        if account is None:
            return {"auth_state": "logged_out", "identity": None, "windows": []}
        if not isinstance(account, dict):
            raise AccountError("Codex returned an invalid account response")
        result = {"auth_state": "authenticated", "auth_type": account.get("type"),
                  "identity": identity(account.get("chatgptAccountId") or account.get("email") or account.get("type")),
                  "windows": None}
        if account.get("type") not in ("chatgpt", "chatgptAuthTokens"):
            result["error"] = "Usage is unavailable for this authentication method"
            return result
        try:
            data = client.request("account/rateLimits/read")
        except AccountError as error:
            result["error"] = str(error)
            return result
        # The session classifier consumes the Codex bucket, not an unrelated premium bucket.
        buckets = data.get("rateLimitsByLimitId")
        bucket = buckets.get("codex") if isinstance(buckets, dict) else data.get("rateLimits")
        if not isinstance(bucket, dict):
            result["error"] = "Codex usage is unavailable"
            return result
        result["windows"] = []
        for name in ("primary", "secondary"):
            window = bucket.get(name)
            if not isinstance(window, dict):
                continue
            used, minutes, reset = window.get("usedPercent"), window.get("windowDurationMins"), window.get("resetsAt")
            if (isinstance(used, (int, float)) and not isinstance(used, bool) and math.isfinite(used) and used >= 0
                    and isinstance(minutes, (int, float)) and not isinstance(minutes, bool) and math.isfinite(minutes) and minutes >= 1):
                result["windows"].append({"used": used, "minutes": int(minutes),
                                          "resets_at": reset if isinstance(reset, (int, float)) else None})
        if not result["windows"]:
            result["error"] = "Codex usage is unavailable"
        return result


def spawn(command, env=None):
    try:
        process = subprocess.Popen(command, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL, start_new_session=True)
        try:
            code = process.wait(timeout=0.2)
            if code != 0:
                raise AccountError("The account action could not be started")
        except subprocess.TimeoutExpired:
            pass
    except OSError:
        raise AccountError("The account action could not be started") from None


def launch(account, directory, login=False, cli=False, resume=None, started=None,
           model=None, effort=None, permission_mode=None, prompt=None, jira_key=None):
    """Pass argv directly to processes; no directory or account name becomes shell code.
    `started(record)` runs once a managed terminal is up and before its viewer opens, so the
    session is known even when no viewer attaches. Claude settings apply to this launch;
    omitted values retain native defaults. A prompt follows -- so it cannot become an option."""
    settings = {"--model": model, "--effort": effort, "--permission-mode": permission_mode}
    if prompt is not None or any(value is not None for value in settings.values()):
        if login or account["provider"] != "claude":
            raise AccountError("Model, effort, permission mode and prompt options require a Claude session launch")
        if any(not isinstance(value, str) or not value.strip() or "\0" in value
               for value in (*settings.values(), prompt) if value is not None):
            raise AccountError("Claude launch options must be nonempty text without NUL characters")
    if account["provider"] == "codex" and not login and not cli and not resume:
        if jira_key is not None:
            raise AccountError("Ticket placement requires a managed CLI viewer; use --cli.")
        from urllib.parse import urlencode
        spawn([executable("opener"), "codex://threads/new?" + urlencode({"path": directory})])
        return
    if not login:
        import agent_eta_tmux
        import agent_eta_workspace
        try:
            key = agent_eta_workspace.assignment(directory, jira_key)
        except agent_eta_workspace.WorkspaceError as error:
            raise AccountError(str(error)) from None
        if account["provider"] == "claude":
            arguments = ["--resume", resume] if resume else []
            for option, value in settings.items():
                if value is not None:
                    arguments.append(option + "=" + value)
            if prompt is not None:
                arguments.extend(["--", prompt])
            command, _ = claude_command(account, arguments)
            environment = {"CLAUDE_CONFIG_DIR": account["directory"]}
        else:
            binary = executable("codex")
            command = [binary] + (["--no-daemon"] if os.path.realpath(binary) == DESKTOP_CODEX else [])
            command += ["-C", directory] + (["resume", resume] if resume else [])
            environment = {"CODEX_HOME": account["directory"]}
        runtime = agent_eta_tmux.Runtime()
        identifier = uuid.uuid4().hex
        try:
            record = runtime.start(command, directory, environment=environment, identifier=identifier)
        except agent_eta_tmux.TmuxError as exc:
            try:
                cancelled = runtime.stop(identifier)
            except agent_eta_tmux.TmuxError:
                cancelled = False
            raise AccountError(str(exc) + ("" if cancelled else "; terminal cleanup is unconfirmed")) from None
        if started:
            started(record)
        agent_eta_workspace.configure(runtime, record, key)
        if resume:
            record["source"] = account["provider"] + ":" + resume
            runtime.write(record)
        runtime.attach(record)
        return record
    if account["provider"] == "claude":
        command, env = claude_command(account, ["auth", "login"] if login else [])
    else:
        command, env = [executable("codex"), "login"], None
    spawn([executable("terminal"), "--separate", "--workdir", directory, "-e", *command], env)
