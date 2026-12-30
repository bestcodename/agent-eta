"""Account inventory, persistent usage cache and shared CLI actions.

Session state remains in /tmp. Account preferences and sanitized readings survive
reboots. Test callers can isolate both through AGENT_ETA_DIR or explicit paths.
"""

import argparse
import contextlib
import fcntl
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from agent_eta_providers import (CLAUDE_WINDOWS, AccountError, claude_read, claude_usage_probe, codex_read, executable,
                                 launch)

REFRESH_SECONDS = 300
CREDENTIALS = {"claude": ".credentials.json", "codex": "auth.json"}
# A Claude usage reading older than this is renewed by a hidden CLI start (claude_usage_probe). An open CLI
# rewrites it every 30 s (statusLine.refreshInterval), so a running session is never probed.
PROBE_SECONDS = 900
# Probe only while the 5h window is open, until TODO 71 proves the probe's quota_check request opens none.
PROBE_ONLY_OPEN_WINDOW = True


def read_json(path):
    try:
        data = json.loads(Path(path).read_text())
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    name = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as handle:
            name = handle.name
            json.dump(data, handle, sort_keys=True)
            handle.write("\n")
        os.replace(name, path)
    except OSError:
        raise AccountError("Account preferences or usage cache could not be saved") from None
    finally:
        if name and os.path.exists(name):
            os.unlink(name)


@contextlib.contextmanager
def file_lock(path, nonblocking=False):
    try:
        Path(path).parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
    except OSError:
        raise AccountError("Account preferences or usage cache cannot be opened") from None
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | (fcntl.LOCK_NB if nonblocking else 0))
        yield fd
    finally:
        os.close(fd)


def start_worker(lock, argv, due):
    """Start `argv --lock-fd N` holding `lock` when `due()`, called under the lock, allows it.

    The worker inherits the open file description and with it the lock, so repeated polls do not
    create a queue of workers.
    """
    try:
        with file_lock(lock, nonblocking=True) as fd:
            if not due():
                return False
            subprocess.Popen(list(argv) + ["--lock-fd", str(fd)], pass_fds=(fd,), stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            return True
    except OSError:
        return False


def check_worker_lock(lock, fd):
    """Refuse a worker whose inherited descriptor is not `lock`, the file start_worker locked."""
    own = os.stat(lock)
    inherited = os.fstat(fd)
    if (own.st_dev, own.st_ino) != (inherited.st_dev, inherited.st_ino):
        raise AccountError("Invalid refresh worker lock")


class AccountStore:
    def __init__(self):
        isolated = os.environ.get("AGENT_ETA_DIR")
        config_home = Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config")))
        cache_home = Path(os.environ.get("XDG_CACHE_HOME", str(Path.home() / ".cache")))
        self.config_path = Path(os.environ.get("AGENT_ETA_CONFIG", str(Path(isolated) / "account-config.json" if isolated else config_home / "agent-eta/config.json")))
        self.cache_dir = Path(os.environ.get("AGENT_ETA_CACHE_DIR", str(Path(isolated) / "accounts" if isolated else cache_home / "agent-eta")))
        self.cache_path = self.cache_dir / "accounts.json"
        self.worker_lock = self.cache_dir / "refresh.lock"

    def settings(self):
        return read_json(self.config_path)

    def configure(self, change):
        with file_lock(str(self.config_path) + ".lock"):
            data = self.settings()
            change(data)
            write_json(self.config_path, data)

    def update(self, change):
        with file_lock(self.cache_dir / "cache.lock"):
            data = read_json(self.cache_path)
            change(data)
            write_json(self.cache_path, data)

    def inventory(self, include_disabled=False):
        settings = self.settings()
        registry = Path(os.environ.get("CLAUDE_ACCOUNTS_FILE", str(Path.home() / ".config/claude-account/accounts.json")))
        registered = [a for a in read_json(registry).get("accounts", [])
                      if isinstance(a, dict) and isinstance(a.get("name"), str) and isinstance(a.get("dir"), str)]
        accounts = []
        for item in registered:
            accounts.append({"id": "claude:" + item["name"], "provider": "claude", "name": item["name"],
                             "agent": "claude/" + item["name"] if len(registered) > 1 else "claude",
                             "email": item.get("email"), "directory": str(Path(item["dir"]).expanduser()),
                             "registered": True, "can_remove": True, "private": item.get("private") is True})
        if not registered:
            directory = os.environ.get("CLAUDE_CONFIG_DIR", str(Path.home() / ".claude"))
            if directory not in settings.get("removed_claude_directories", []):
                accounts.append({"id": "claude:default", "provider": "claude", "name": None, "agent": "claude",
                                 "directory": directory, "registered": False, "can_remove": False,
                                 "private": False})
        if include_disabled or not settings.get("codex_disabled", False):
            accounts.append({"id": "codex", "provider": "codex", "name": None, "agent": "codex",
                             "directory": os.environ.get("CODEX_HOME", str(Path.home() / ".codex")),
                             "registered": False, "can_remove": True, "private": False})
        for account in accounts:
            account["default_directory"] = settings.get("default_directories", {}).get(account["id"], str(Path.home()))
        return accounts

    @staticmethod
    def cache_key(account):
        # A directory moved to another registration must not inherit another account's cache.
        return account["id"] + ":" + os.path.realpath(account["directory"])

    def find(self, identifier):
        for account in self.inventory():
            if account["id"] == identifier:
                return account
        raise AccountError("The account is not registered or monitored")

    def snapshot(self, local_windows=(), now=None):
        now = time.time() if now is None else now
        inventory = self.inventory()
        # Import newer local readings once, so bounded transcript scans cannot erase them.
        def ingest(cache):
            records = cache.setdefault("accounts", {})
            for account in inventory:
                record = records.setdefault(self.cache_key(account), {})
                windows = [w for w in local_windows if w.get("agent") == account["agent"]]
                seen = max((w.get("seen_at") or 0 for w in windows), default=0)
                read = max((w.get("read_at") or 0 for w in windows), default=0) or seen
                # An idle session repeats the windows of its last answer on every render, so what was seen last
                # can be older than the reading renew_usage() stored.
                newer = (seen > max(record.get("seen_at") or 0, record.get("identity_changed_at") or 0)
                         and read >= (record.get("read_at") or 0))
                first = windows and not record.get("windows") and not record.get("identity_changed_at")
                if (newer or first) and record.get("auth_state") != "logged_out":
                    record["windows"] = [{k: w.get(k) for k in ("minutes", "used", "resets_at")} for w in windows]
                    record.update(seen_at=seen or None, read_at=read or None)
        if local_windows:
            self.update(ingest)
        records = read_json(self.cache_path).get("accounts", {})
        accounts, windows = [], []
        for account in inventory:
            record = records.get(self.cache_key(account), {})
            auth = record.get("auth_state", "unknown")
            seen = record.get("seen_at")
            # A mismatch keeps its readings. The status line records them per config directory, so they
            # belong to the login stored there, while the email behind a mismatch is a cached profile copy.
            reading = record.get("windows", []) if auth != "logged_out" else []
            expired = any(not w.get("resets_at") or w["resets_at"] <= now for w in reading)
            probed = (account["provider"] == "claude" and auth == "authenticated"
                      and os.environ.get("AGENT_ETA_NO_USAGE_PROBE") != "1")
            # A probed Claude reading is renewed only once it is PROBE_SECONDS old, by a worker due every
            # REFRESH_SECONDS, so it stays current until then.
            limit = PROBE_SECONDS + REFRESH_SECONDS if probed else REFRESH_SECONDS
            current = reading and not expired and seen and seen >= now - limit and not record.get("error")
            status = "current" if current else "stale" if reading else "unavailable"
            paused = bool(probed and PROBE_ONLY_OPEN_WINDOW and status == "stale" and not window_open(
                read_json(Path(account["directory"]) / "usage-state.json"), now))
            accounts.append({k: account[k] for k in ("id", "provider", "agent", "name", "can_remove", "default_directory",
                                                     "private")})
            accounts[-1].update(auth_state=auth, usage_status=status, seen_at=seen, read_at=record.get("read_at"),
                                checked_at=record.get("checked_at"),
                                error=record.get("error"), usage_identity=record.get("identity"),
                                probe_paused=paused)
            for window in reading:
                windows.append(dict(window, agent=account["agent"], account_id=account["id"], seen_at=seen,
                                    usage_status=status, auth_state=auth))
        return {"accounts": accounts, "usage": windows}

    def maybe_refresh(self, cli_path, now=None):
        if os.environ.get("AGENT_ETA_NO_REFRESH") == "1":
            return False
        now = time.time() if now is None else now
        return start_worker(self.worker_lock, [sys.executable, str(cli_path), "account", "refresh"],
                            lambda: self._due(now))

    def refresh(self, lock_fd=None, now=None):
        now = time.time() if now is None else now
        if lock_fd is not None:
            try:
                check_worker_lock(self.worker_lock, lock_fd)
                return self._refresh(now)
            finally:
                os.close(lock_fd)
        try:
            with file_lock(self.worker_lock, nonblocking=True):
                return self._due(now) and self._refresh(now)
        except BlockingIOError:
            return False

    def _due(self, now):
        """Whether the throttle allows a refresh now, and if so mark it as attempted. Call under the worker lock."""
        cache = read_json(self.cache_path)
        attempted = cache.get("refresh_attempted_at")
        if (attempted is not None and 0 <= now - attempted < REFRESH_SECONDS
                and not self._login_since(attempted, now, cache.get("accounts", {}))):
            return False
        self.update(lambda cache: cache.update(refresh_attempted_at=now))
        return True

    def _login_since(self, attempted, now, records):
        """Whether an account that is not known as logged in got new credentials after the last refresh. Only the
        time of the file counts, and each refresh moves `attempted`, so one login causes one refresh."""
        for account in self.inventory():
            if records.get(self.cache_key(account), {}).get("auth_state") == "authenticated":
                continue
            try:
                written = (Path(account["directory"]) / CREDENTIALS[account["provider"]]).stat().st_mtime
            except OSError:
                continue
            if attempted < written <= now:
                return True
        return False

    def _refresh(self, now):
        deadline = time.monotonic() + 30
        for account in self.inventory():
            timeout = min(10, deadline - time.monotonic())
            try:
                if timeout <= 0:
                    raise AccountError("Account refresh timed out")
                result = codex_read(timeout) if account["provider"] == "codex" else claude_read(account, timeout)
            except AccountError as error:
                result = {"auth_state": "unknown", "error": str(error)}
            def save(cache):
                record = cache.setdefault("accounts", {}).setdefault(self.cache_key(account), {})
                if result.get("identity") and record.get("identity") and result["identity"] != record["identity"]:
                    record.update(windows=[], seen_at=None, read_at=None, identity_changed_at=now)
                if result["auth_state"] == "logged_out":
                    record.update(windows=[], seen_at=None, read_at=None, identity_changed_at=now)
                record.update({k: result[k] for k in ("identity", "auth_state", "auth_type") if k in result})
                record.update(checked_at=now, error=result.get("error"))
                if result.get("windows"):
                    record.update(windows=result["windows"], seen_at=now, read_at=now)
            self.update(save)
        self._probe_usage(now)
        return True

    def _probe_usage(self, now):
        """Renew stale Claude usage windows of authenticated accounts. snapshot() ingests the renewed file."""
        if os.environ.get("AGENT_ETA_NO_USAGE_PROBE") == "1":
            return
        records = read_json(self.cache_path).get("accounts", {})
        for account in self.inventory():
            if account["provider"] != "claude":
                continue
            if records.get(self.cache_key(account), {}).get("auth_state") != "authenticated":
                continue
            state = read_json(Path(account["directory"]) / "usage-state.json")
            seen = state.get("windows_seen_at")
            if isinstance(seen, (int, float)) and now - seen <= PROBE_SECONDS:
                continue
            if PROBE_ONLY_OPEN_WINDOW and not window_open(state, now):
                continue
            try:
                claude_usage_probe(account)
            except AccountError as error:
                message = str(error)
                self.update(lambda cache: cache["accounts"][self.cache_key(account)].update(error=message))

    def renew_usage(self, identifier, minutes, now=None):
        """Renew the usage reading of a Claude account whose newest one no longer holds, for a caller that decides on it
        now, such as `pace`. Returns whether the stored reading changed.

        `minutes` are the window lengths the caller needs. Another provider's account, one that is not logged in and a
        length the account does not report keep what they have. Raises AccountError when the probe fails, which counts
        for the next PROBE_SECONDS too, so a caller that polls does not start the CLI every time."""
        now = time.time() if now is None else now
        account = self.find(identifier)
        if (account["provider"] != "claude" or not set(minutes) <= set(CLAUDE_WINDOWS.values())
                or os.environ.get("AGENT_ETA_NO_USAGE_PROBE") == "1" or os.environ.get("AGENT_ETA_NO_REFRESH") == "1"):
            return False
        key = self.cache_key(account)
        with file_lock(self.cache_dir / "probe.lock"):
            record = read_json(self.cache_path).get("accounts", {}).get(key, {})
            if reading_holds(record.get("windows") or [], record.get("read_at"), minutes, now):
                # Another caller renewed it while this one waited for the lock.
                return True
            if record.get("auth_state") != "authenticated":
                return False
            last = record.get("probe") or {}
            if now - (last.get("at") or 0) <= PROBE_SECONDS:
                if last.get("error"):
                    raise AccountError(last["error"])
                if not set(minutes) <= set(last["minutes"]):
                    return False
            try:
                windows = claude_usage_probe(account)
            except AccountError as error:
                failed = {"error": str(error), "probe": {"at": now, "error": str(error)}}
                self.update(lambda cache: cache["accounts"][key].update(failed))
                raise
            renewed = {"windows": windows, "seen_at": now, "read_at": now, "error": None,
                       "probe": {"at": now, "minutes": [window["minutes"] for window in windows]}}
            self.update(lambda cache: cache["accounts"][key].update(renewed))
            return True


def reading_holds(windows, read_at, minutes, now):
    """Whether a Claude reading still tells what the account has used: the answer it came with is at most PROBE_SECONDS
    old and every window length in `minutes` is in it and still runs.

    The age counts from the answer and not from the last render, because headless runs record nothing and an idle
    session keeps repeating its last answer."""
    running = {window.get("minutes") for window in windows if (window.get("resets_at") or 0) > now}
    return set(minutes) <= running and now - (read_at or 0) <= PROBE_SECONDS


def window_open(state, now):
    """Whether usage-state.json names a 5h window that resets in the future."""
    windows = state.get("windows")
    five_hour = windows.get("five_hour") if isinstance(windows, dict) else None
    resets_at = five_hour.get("resets_at") if isinstance(five_hour, dict) else None
    return isinstance(resets_at, (int, float)) and resets_at > now


def valid_directory(directory):
    path = Path(directory).expanduser()
    if not path.is_absolute() or not path.is_dir():
        raise AccountError("The session directory must be an existing absolute directory")
    return str(path)


def handoff_here(store, account):
    """Move every session of the other registered Claude accounts to this one, through
    `claude-account handoff --all`. It runs detached and logs to ~/.local/state/claude-account/handoff/,
    because it ends sessions and waits up to half an hour for busy ones. A private account (claude-account
    add --private) takes only the sessions of other private accounts, never those of a work account."""
    if account["provider"] != "claude" or not account["registered"]:
        raise AccountError("Sessions can only move to a registered Claude account")
    others = [a for a in store.inventory() if a["provider"] == "claude" and a["registered"]
              and a["name"] != account["name"]]
    if not others:
        raise AccountError("No other Claude account is registered")
    sources = [a for a in others if not account["private"] or a["private"]]
    if not sources:
        raise AccountError("Work sessions do not move to a private account")
    log_dir = Path.home() / ".local" / "state" / "claude-account" / "handoff"
    log_dir.mkdir(parents=True, exist_ok=True)
    tool = executable("claude-account")
    for source in sources:
        command = [tool, "handoff", source["name"], account["name"], "--all", "--wait", "1800"]
        from agent_eta_tmux import account_environment
        with open(log_dir / time.strftime("handoff-%Y%m%d-%H%M%S.log"), "a") as log:
            subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True,
                             env=account_environment())


def account_action(args, batch=None, inspect=None, launched=None):
    """`batch(agent, target, account_name, account_directory=None)` moves available sessions across providers.
    An unnamed Claude target passes its exact directory instead of invoking automatic account selection.
    Only agent-eta itself collects the sessions. `launched(account, record, resume)`
    runs for a managed terminal right after it starts, before its viewer opens."""
    store = AccountStore()
    action = args.account_action
    if action == "enable":
        store.configure(lambda data: data.update(codex_disabled=False))
    elif action == "refresh":
        store.refresh(args.lock_fd)
    elif action not in ("list",):
        account = store.find(args.id)
        if action in ("launch", "login"):
            chosen = getattr(args, "directory", None)
            directory = valid_directory(account["default_directory"] if chosen is None else chosen)
            resume = getattr(args, "resume", None)
            writer = inspect((account["provider"], resume)) if resume and inspect else None
            if writer is not None:
                if writer.get("gate"):
                    raise AccountError("This session runs in a managed terminal. Show it with agent-eta attach %s:%s."
                                       % (account["provider"], resume))
                raise AccountError("This session still has a live writer (%s). Close it there before resuming."
                                   % (writer.get("gate_reason") or "a process of its own"))
            options = {"cli": getattr(args, "cli", False), "resume": resume} if action == "launch" else {}
            if action == "launch":
                options.update({name: getattr(args, name) for name in
                                ("model", "effort", "permission_mode", "prompt", "jira_key")
                                if getattr(args, name, None) is not None})
            if action == "launch" and launched:
                options["started"] = lambda record: launched(account, record, resume)
            launch(account, directory, login=action == "login", **options)
        elif action == "default-directory":
            if args.directory is None:
                print(account["default_directory"])
            else:
                directory = valid_directory(args.directory)
                store.configure(lambda data: data.setdefault("default_directories", {}).update({account["id"]: directory}))
        elif action == "handoff":
            source = getattr(args, "source", None) or "claude"
            if source == "codex" and account["private"]:
                raise AccountError("Codex sessions do not move to a private account")
            if source == account["provider"]:
                handoff_here(store, account)
            elif batch is None:
                raise AccountError("Sessions cannot move between providers here")
            else:
                if account["provider"] == "claude" and not account["registered"]:
                    batch(source, "claude", None, account_directory=account["directory"])
                else:
                    batch(source, account["provider"], account["name"] if account["registered"] else None)
        elif action == "remove":
            if account["provider"] == "codex":
                store.configure(lambda data: data.update(codex_disabled=True))
            elif account["registered"]:
                try:
                    result = subprocess.run([executable("claude-account"), "remove", account["name"]],
                                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
                except (OSError, subprocess.TimeoutExpired):
                    raise AccountError("Claude account could not be removed") from None
                if result.returncode:
                    raise AccountError("Claude account could not be removed")
                store.configure(lambda data: data.setdefault("removed_claude_directories", []).append(account["directory"]))
            else:
                raise AccountError("The primary account is not registered and cannot be removed")
    if action in ("list", "refresh"):
        data = store.snapshot()
        if args.json:
            print(json.dumps(data, indent=2, sort_keys=True))
        else:
            for account in data["accounts"]:
                print("%s  %s  %s  %s%s" % (account["id"], account["auth_state"], account["usage_status"],
                                          account["default_directory"], "  private" if account["private"] else ""))
    return 0


def add_parser(sub):
    account = sub.add_parser("account", help="account status, login, monitoring and session launch")
    actions = account.add_subparsers(dest="account_action", required=True)
    for action in ("list", "refresh"):
        parser = actions.add_parser(action)
        parser.add_argument("--json", action="store_true")
        if action == "refresh":
            parser.add_argument("--lock-fd", type=int, help=argparse.SUPPRESS)
    parser = actions.add_parser("enable", help="restore Codex monitoring")
    parser.add_argument("id", choices=["codex"])
    for action in ("login", "remove", "launch", "default-directory", "handoff"):
        parser = actions.add_parser(action)
        parser.add_argument("id", help="codex, claude:NAME or claude:default")
        if action == "launch":
            parser.add_argument("--directory")
            parser.add_argument("--cli", action="store_true", help="launch a managed CLI instead of the Codex desktop")
            parser.add_argument("--resume", metavar="SESSION_ID", help="resume a session without a live writer")
            parser.add_argument("--jira-key", metavar="KEY", help="ticket desktop; otherwise infer one key from the Git branch")
            parser.add_argument("--model", help="Claude model alias or full model ID for this launch")
            parser.add_argument("--effort", choices=("low", "medium", "high", "xhigh", "max"),
                                help="Claude effort level for this launch")
            parser.add_argument("--permission-mode", choices=("acceptEdits", "auto", "bypassPermissions",
                                                            "manual", "dontAsk", "plan"),
                                help="Claude permission mode for this launch")
            parser.add_argument("--prompt", help="first Claude prompt, also supported with --resume")
        elif action == "handoff":
            parser.add_argument("--from", dest="source", choices=("claude", "codex"),
                                help="the provider whose sessions move, Claude by default")
        elif action == "default-directory":
            parser.add_argument("directory", nargs="?")
