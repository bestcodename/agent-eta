"""Account/cache regressions using isolated homes and stub native clients only."""

import argparse
import io
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

import agent_eta_accounts as accounts
import agent_eta_providers as providers
from test_agent_eta import eta


class Isolated(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="agent-eta-accounts-")
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.registry = self.root / "registry.json"
        self.env = mock.patch.dict(os.environ, {
            "HOME": str(self.home), "PATH": "/usr/bin:/bin", "AGENT_ETA_DIR": str(self.root / "state"),
            "CLAUDE_CONFIG_DIR": str(self.root / "claude"), "CODEX_HOME": str(self.root / "codex"),
            "CLAUDE_ACCOUNTS_FILE": str(self.registry), "DSH_HOME": str(self.root / "dsh"),
            "AGENT_ETA_NO_REFRESH": "1", "PYTHONDONTWRITEBYTECODE": "1",
        }, clear=True)
        self.env.start()
        self.addCleanup(self.env.stop)
        self.store = accounts.AccountStore()

    def registered(self, names=("work", "private"), private=()):
        """Register `names`, those in `private` as claude-account add --private does."""
        items = []
        for name in names:
            directory = self.root / ("claude-" + name)
            directory.mkdir(exist_ok=True)
            items.append({"name": name, "dir": str(directory), "email": name + "@example.org"})
            if name in private:
                items[-1]["private"] = True
        self.registry.write_text(json.dumps({"accounts": items}))

    def reading(self, agent="codex", seen=1000, used=80, reset=1600):
        return {"agent": agent, "seen_at": seen, "minutes": 300, "used": used, "resets_at": reset}

    def seed(self, identifier="codex", **fields):
        account = self.store.find(identifier)
        self.store.update(lambda data: data.setdefault("accounts", {}).update({self.store.cache_key(account): fields}))

    def result(self, auth="authenticated", fingerprint="first", windows=None):
        return {"auth_state": auth, "identity": fingerprint, "windows": windows}

    def args(self, action, identifier="codex", **fields):
        return argparse.Namespace(account_action=action, id=identifier, directory=None, json=False, lock_fd=None, **fields)


class Cache(Isolated):
    def test_inventory_contains_accounts_without_readings_and_keeps_auth_unknown(self):
        self.registered()
        data = self.store.snapshot(now=1000)
        self.assertEqual([a["id"] for a in data["accounts"]], ["claude:work", "claude:private", "codex"])
        self.assertEqual(data["usage"], [])
        self.assertTrue(all(a["auth_state"] == "unknown" for a in data["accounts"]))

    def test_one_registered_account_keeps_legacy_usage_label_and_its_actual_directory(self):
        self.registered(("private",))
        account = self.store.find("claude:private")
        self.assertEqual(account["agent"], "claude")
        self.assertEqual(account["directory"], str(self.root / "claude-private"))

    def test_readings_persist_when_the_bounded_rollout_scan_loses_the_old_record(self):
        directory = pathlib.Path(os.environ["CODEX_HOME"]) / "sessions/2026/10/14"
        directory.mkdir(parents=True)
        old = directory / "rollout-old.jsonl"
        old.write_text(json.dumps({"timestamp": "2026-10-10T00:00:00Z", "payload": {
            "type": "token_count", "rate_limits": {"primary": {"window_minutes": 300,
            "used_percent": 80, "resets_at": 2_000_000_000}}}}) + "\n")
        os.utime(old, (1, 1))
        self.assertEqual(len(eta.codex_usage()), 1)
        self.store.snapshot(eta.codex_usage())
        for index in range(eta.USAGE_ROLLOUTS_MAX):
            (directory / ("rollout-empty-%d.jsonl" % index)).write_text("{}\n")
        self.assertEqual(eta.codex_usage(), [])
        restored = accounts.AccountStore().snapshot(eta.codex_usage())
        self.assertEqual([(w["agent"], w["used"]) for w in restored["usage"]], [("codex", 80)])

    def test_cache_lives_in_xdg_directories_when_no_test_state_override_exists(self):
        os.environ.pop("AGENT_ETA_DIR")
        os.environ["XDG_CONFIG_HOME"] = str(self.root / "config")
        os.environ["XDG_CACHE_HOME"] = str(self.root / "cache")
        store = accounts.AccountStore()
        store.snapshot([self.reading()], now=1000)
        self.assertEqual(store.cache_path, self.root / "cache/agent-eta/accounts.json")
        self.assertEqual(store.config_path, self.root / "config/agent-eta/config.json")
        self.assertEqual(store.cache_path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(accounts.AccountStore().snapshot(now=1000)["usage"][0]["used"], 80)

    def test_a_failed_refresh_retains_readings_and_marks_auth_unknown_and_usage_stale(self):
        self.store.snapshot([self.reading()], now=1000)
        with mock.patch.object(accounts, "codex_read", side_effect=providers.AccountError("Unavailable")), \
                mock.patch.object(accounts, "claude_read", return_value=self.result()):
            self.store.refresh(now=1100)
        data = self.store.snapshot(now=1100)
        account = next(a for a in data["accounts"] if a["id"] == "codex")
        self.assertEqual((account["auth_state"], account["usage_status"], account["seen_at"]), ("unknown", "stale", 1000))
        self.assertEqual(data["usage"][0]["used"], 80)

    def test_expired_readings_are_unknown_and_do_not_claim_zero_or_keep_a_session_blocked(self):
        data = self.store.snapshot([self.reading(used=100, reset=1100)], now=1200)
        [window] = eta.usage_view(1200, data["usage"])
        self.assertEqual((window["used"], window["remaining"], window["reached"]), (None, None, False))
        self.assertEqual(next(a for a in data["accounts"] if a["id"] == "codex")["usage_status"], "stale")

    def test_live_readings_replace_cache_and_do_not_need_a_session(self):
        self.store.snapshot([self.reading()], now=1000)
        live = self.result(windows=[{"minutes": 300, "used": 35, "resets_at": 2200}])
        with mock.patch.object(accounts, "codex_read", return_value=live), \
                mock.patch.object(accounts, "claude_read", return_value=self.result()):
            self.store.refresh(now=1300)
        data = self.store.snapshot(now=1300)
        self.assertEqual(data["usage"][0]["used"], 35)
        self.assertEqual(next(a for a in data["accounts"] if a["id"] == "codex")["usage_status"], "current")

    def test_logout_keeps_the_account_but_clears_usage_and_rejects_old_local_readings(self):
        self.store.snapshot([self.reading()], now=1000)
        with mock.patch.object(accounts, "codex_read", return_value=self.result("logged_out", None, [])), \
                mock.patch.object(accounts, "claude_read", return_value=self.result()):
            self.store.refresh(now=1100)
        data = self.store.snapshot([self.reading()], now=1200)
        self.assertEqual(data["usage"], [])
        self.assertEqual(next(a for a in data["accounts"] if a["id"] == "codex")["auth_state"], "logged_out")

    def test_a_mismatch_keeps_the_readings_of_its_own_directory(self):
        # The status line records usage per config directory, so the readings belong to the stored
        # login even when its cached profile names another email.
        self.registered()
        self.store.snapshot([self.reading("claude/work", used=25)], now=1000)
        with mock.patch.object(accounts, "codex_read", return_value=self.result()), \
                mock.patch.object(accounts, "claude_read", return_value=self.result("mismatch")):
            self.store.refresh(now=1100)
        data = self.store.snapshot([self.reading("claude/work", seen=1150, used=30)], now=1200)
        work = next(a for a in data["accounts"] if a["id"] == "claude:work")
        self.assertEqual((work["auth_state"], work["usage_status"]), ("mismatch", "current"))
        self.assertEqual([w["used"] for w in data["usage"] if w["agent"] == "claude/work"], [30])

    def test_login_identity_changes_do_not_reuse_another_accounts_readings(self):
        self.seed(identity="old", auth_state="authenticated", windows=[self.reading()], seen_at=1000)
        with mock.patch.object(accounts, "codex_read", return_value=dict(self.result(fingerprint="new"), error="No reading")), \
                mock.patch.object(accounts, "claude_read", return_value=self.result()):
            self.store.refresh(now=1100)
        self.assertEqual(self.store.snapshot([self.reading()], now=1200)["usage"], [])
        self.assertEqual(next(a for a in self.store.snapshot(now=1200)["accounts"]
                              if a["provider"] == "codex")["usage_identity"], "new")

    def test_claude_and_codex_readings_stay_isolated_and_moved_registrations_do_not_inherit_cache(self):
        self.registered()
        local = [self.reading("claude/work", used=10), self.reading("claude/private", used=90), self.reading(used=40)]
        self.store.snapshot(local, now=1000)
        self.assertEqual([w["used"] for w in self.store.snapshot(now=1000)["usage"]], [10, 90, 40])
        data = json.loads(self.registry.read_text())
        data["accounts"][0]["dir"] = str(self.root / "new-work")
        self.registry.write_text(json.dumps(data))
        self.assertEqual([w["used"] for w in self.store.snapshot(now=1000)["usage"]], [90, 40])

    def test_overlapping_refreshes_use_one_lock_and_the_five_minute_throttle(self):
        with accounts.file_lock(self.store.worker_lock), mock.patch.object(accounts, "codex_read") as read:
            self.assertFalse(self.store.refresh(now=1000))
            read.assert_not_called()
        with mock.patch.object(accounts, "codex_read", return_value=self.result()), \
                mock.patch.object(accounts, "claude_read", return_value=self.result()):
            self.assertTrue(self.store.refresh(now=1000))
            self.assertFalse(self.store.refresh(now=1299))
            self.assertTrue(self.store.refresh(now=1300))

    def login(self, identifier, name, written):
        path = pathlib.Path(self.store.find(identifier)["directory"]) / name
        path.parent.mkdir(exist_ok=True)
        path.write_text("{}")
        os.utime(path, (written, written))

    def test_a_login_after_the_last_refresh_is_checked_without_the_throttle(self):
        self.registered(("work",))
        for identifier, name in (("claude:work", ".credentials.json"), ("codex", "auth.json")):
            with self.subTest(identifier):
                self.seed("claude:work", auth_state="authenticated")
                self.seed("codex", auth_state="authenticated")
                self.seed(identifier, auth_state="logged_out")
                self.store.update(lambda cache: cache.update(refresh_attempted_at=1000))
                self.login(identifier, name, 1010)
                self.assertTrue(self.store._due(1020))
                self.assertFalse(self.store._due(1030))

    def test_new_credentials_of_a_logged_in_account_or_from_the_future_keep_the_throttle(self):
        self.registered(("work",))
        self.seed("codex", auth_state="authenticated")
        self.store.update(lambda cache: cache.update(refresh_attempted_at=1000))
        self.seed("claude:work", auth_state="authenticated")
        self.login("claude:work", ".credentials.json", 1010)
        self.assertFalse(self.store._due(1020))
        self.seed("claude:work", auth_state="logged_out")
        self.login("claude:work", ".credentials.json", 5000)
        self.assertFalse(self.store._due(1020))

    def test_poll_schedules_only_one_worker_and_passes_the_lock(self):
        os.environ.pop("AGENT_ETA_NO_REFRESH")
        with mock.patch.object(subprocess, "Popen") as popen:
            self.assertTrue(self.store.maybe_refresh("/fake/agent-eta", now=1000))
            self.assertFalse(self.store.maybe_refresh("/fake/agent-eta", now=1001))
            self.assertEqual(popen.call_count, 1)
            self.assertIn("--lock-fd", popen.call_args.args[0])
            self.assertEqual(len(popen.call_args.kwargs["pass_fds"]), 1)

    def test_a_real_worker_keeps_the_inherited_lock_after_the_poll_process_releases_it(self):
        worker = self.root / "worker.py"
        worker.write_text("import time\ntime.sleep(0.3)\n")
        children = []
        original = subprocess.Popen
        def start(*args, **kwargs):
            process = original(*args, **kwargs)
            children.append(process)
            return process
        os.environ.pop("AGENT_ETA_NO_REFRESH")
        with mock.patch.object(subprocess, "Popen", side_effect=start):
            self.assertTrue(self.store.maybe_refresh(worker, now=1000))
            # Even past the throttle, the worker's inherited descriptor still owns the lock.
            self.assertFalse(self.store.maybe_refresh(worker, now=2000))
        children[0].wait(timeout=2)
        with accounts.file_lock(self.store.worker_lock, nonblocking=True):
            pass


class Actions(Isolated):
    def test_codex_remove_disables_monitoring_without_logout_and_enable_restores_it(self):
        with mock.patch.object(subprocess, "run") as run:
            accounts.account_action(self.args("remove"))
            run.assert_not_called()
        self.assertNotIn("codex", [a["id"] for a in self.store.snapshot()["accounts"]])
        accounts.account_action(self.args("enable"))
        self.assertIn("codex", [a["id"] for a in self.store.snapshot()["accounts"]])

    def test_default_directory_persists_and_one_off_launch_does_not_change_it(self):
        directory = self.root / "spaces ' $(touch wrong) ü"
        directory.mkdir()
        args = self.args("default-directory")
        args.directory = str(directory)
        accounts.account_action(args)
        self.assertEqual(self.store.find("codex")["default_directory"], str(directory))
        args = self.args("launch")
        args.directory = str(self.root)
        with mock.patch.object(accounts, "launch") as launch:
            accounts.account_action(args)
            self.assertEqual(launch.call_args.args[1], str(self.root))
        self.assertEqual(self.store.find("codex")["default_directory"], str(directory))

    def test_invalid_directory_is_reported_before_starting_any_process(self):
        args = self.args("launch")
        args.directory = str(self.root / "missing")
        with mock.patch.object(accounts, "launch") as launch, self.assertRaises(providers.AccountError):
            accounts.account_action(args)
        launch.assert_not_called()

    def test_claude_unregister_uses_the_existing_tool_and_preserves_the_directory(self):
        self.registered(("work",))
        os.environ["CLAUDE_CONFIG_DIR"] = str(self.root / "claude-work")
        # A stand-in for `claude-account remove`, which lives in bestcodename/ai: it drops the entry and keeps the
        # directory, as the real tool does.
        tool = self.root / "claude-account-stub"
        tool.write_text("#!" + sys.executable + "\nimport json,sys\n"
                        "path=" + repr(str(self.registry)) + "\n"
                        "assert sys.argv[1]=='remove'\n"
                        "data=json.load(open(path))\n"
                        "data['accounts']=[a for a in data['accounts'] if a['name']!=sys.argv[2]]\n"
                        "json.dump(data,open(path,'w'))\n")
        tool.chmod(0o700)
        os.environ["AGENT_ETA_CLAUDE_ACCOUNT_BIN"] = str(tool)
        accounts.account_action(self.args("remove", "claude:work"))
        self.assertTrue((self.root / "claude-work").is_dir())
        self.assertEqual([a["id"] for a in self.store.inventory()], ["codex"])
        self.registered(("work",))
        self.assertIn("claude:work", [a["id"] for a in self.store.inventory()])

    def test_move_all_sessions_here_hands_off_every_other_claude_account_detached(self):
        self.registered(("work", "private"))
        with mock.patch.object(accounts, "executable", side_effect=lambda kind: "/fake/" + kind), \
                mock.patch.object(subprocess, "Popen") as popen:
            accounts.account_action(self.args("handoff", "claude:private"))
        self.assertEqual(popen.call_args.args[0],
                         ["/fake/claude-account", "handoff", "work", "private", "--all", "--wait", "1800"])
        self.assertTrue(popen.call_args.kwargs["start_new_session"])
        with self.assertRaises(providers.AccountError):
            accounts.account_action(self.args("handoff", "codex"))

    def test_a_private_account_takes_only_private_sessions_and_gives_to_any(self):
        self.registered(("work", "spare", "home", "own"), private=("home", "own"))
        flags = {a["id"]: a["private"] for a in self.store.snapshot()["accounts"]}
        self.assertEqual(flags, {"claude:work": False, "claude:spare": False, "claude:home": True,
                                 "claude:own": True, "codex": False})
        with mock.patch.object(accounts, "executable", side_effect=lambda kind: "/fake/" + kind), \
                mock.patch.object(subprocess, "Popen") as popen:
            accounts.account_action(self.args("handoff", "claude:home"))
            self.assertEqual([call.args[0][2:4] for call in popen.call_args_list], [["own", "home"]])
            popen.reset_mock()
            accounts.account_action(self.args("handoff", "claude:work"))
            self.assertEqual([call.args[0][2] for call in popen.call_args_list], ["spare", "home", "own"])
        self.registered(("work", "home"), private=("home",))
        with self.assertRaisesRegex(providers.AccountError, "Work sessions do not move to a private account"):
            accounts.account_action(self.args("handoff", "claude:home"))
        moved = mock.Mock()
        with self.assertRaisesRegex(providers.AccountError, "Codex sessions do not move to a private account"):
            accounts.account_action(self.args("handoff", "claude:home", source="codex"), moved)
        moved.assert_not_called()
        accounts.account_action(self.args("handoff", "claude:work", source="codex"), moved)
        moved.assert_called_once_with("codex", "claude", "work")

    def test_moves_across_providers_go_to_the_batch_of_agent_eta(self):
        self.registered(("work", "private"))
        moved = []
        args = self.args("handoff", "codex")
        args.source = "claude"
        accounts.account_action(args, lambda *call: moved.append(call))
        args = self.args("handoff", "claude:private")
        args.source = "codex"
        accounts.account_action(args, lambda *call: moved.append(call))
        self.assertEqual(moved, [("claude", "codex", None), ("codex", "claude", "private")])

    def test_unnamed_claude_account_batch_keeps_the_clicked_directory(self):
        moved = mock.Mock()
        args = self.args("handoff", "claude:default", source="codex")
        account = self.store.find("claude:default")
        accounts.account_action(args, moved)
        moved.assert_called_once_with("codex", "claude", None, account_directory=account["directory"])

    def test_claude_launch_uses_managed_tmux_and_native_login_stays_native(self):
        self.registered()
        account = self.store.find("claude:work")
        directory = str(self.root / "folder ' $(echo never)")
        with mock.patch.object(providers, "executable", side_effect=lambda kind: "/fake/" + kind), \
                mock.patch.object(providers, "spawn") as spawn, \
                mock.patch("agent_eta_tmux.Runtime") as runtime:
            providers.launch(account, directory)
            call = runtime.return_value.start.call_args
            self.assertEqual(call.args, (["/fake/claude-account", "run", "work"], directory))
            self.assertEqual(call.kwargs["environment"], {"CLAUDE_CONFIG_DIR": account["directory"]})
            runtime.return_value.attach.assert_called_once()
            spawn.assert_not_called()
            providers.launch(account, directory, login=True)
            self.assertEqual(spawn.call_args.args[0][-2:], ["auth", "login"])

    def test_codex_cli_resume_uses_the_bundled_standalone_mode(self):
        with mock.patch.object(providers, "executable", return_value=providers.DESKTOP_CODEX), \
                mock.patch("agent_eta_tmux.Runtime") as runtime:
            providers.launch(self.store.find("codex"), str(self.root), cli=True, resume="thread")
        self.assertEqual(runtime.return_value.start.call_args.args[0],
                         [providers.DESKTOP_CODEX, "--no-daemon", "-C", str(self.root), "resume", "thread"])

    def test_claude_launch_settings_and_prompt_survive_parser_wrapper_and_shell(self):
        import agent_eta_tmux
        self.registered(("work",))
        parser = argparse.ArgumentParser()
        accounts.add_parser(parser.add_subparsers(dest="command"))
        prompt = "--help\nReview 'quotes', $(touch SHOULD_NOT_EXIST) and `commands`. ü"
        # Run the actual managed launcher with a recording client, never a model session.
        client = self.root / "client"
        client.write_text("#!/usr/bin/python3\nimport json, os, sys\n"
                          "print(json.dumps([sys.argv[1:], os.environ.get('CLAUDE_CONFIG_DIR')]))\n")
        client.chmod(0o700)
        for identifier in ("claude:work", "claude:default"):
            if identifier == "claude:default":
                self.registry.unlink()
            for resume in ([], ["--resume", "session-id"]):
                with self.subTest(identifier=identifier, resume=resume):
                    args = parser.parse_args(["account", "launch", identifier, "--cli", *resume,
                                              "--model", "opus", "--effort", "max",
                                              "--permission-mode", "plan", "--prompt", prompt])
                    with mock.patch.object(providers, "executable", return_value=str(client)), \
                            mock.patch("agent_eta_tmux.Runtime") as runtime:
                        accounts.account_action(args, inspect=lambda source: None)
                    call = runtime.return_value.start.call_args
                    script = self.root / "launch.sh"
                    script.write_text(agent_eta_tmux.launcher(call.args[0], call.kwargs["environment"]))
                    result = subprocess.run(["/bin/sh", str(script)], cwd=self.root,
                                            capture_output=True, text=True, check=True)
                    actual, config = json.loads(result.stdout)
                    prefix = ["run", "work"] if identifier == "claude:work" else []
                    self.assertEqual(actual, prefix + resume + ["--model=opus", "--effort=max",
                                                              "--permission-mode=plan", "--", prompt])
                    self.assertEqual(config, self.store.find(identifier)["directory"])
                    self.assertFalse((self.root / "SHOULD_NOT_EXIST").exists())
                    runtime.return_value.attach.assert_called_once()

    def test_claude_settings_are_optional_and_prompt_is_not_required(self):
        self.registered(("work",))
        with mock.patch.object(providers, "executable", return_value="/fake/claude-account"), \
                mock.patch("agent_eta_tmux.Runtime") as runtime:
            accounts.account_action(self.args("launch", "claude:work", model="sonnet"))
        self.assertEqual(runtime.return_value.start.call_args.args[0],
                         ["/fake/claude-account", "run", "work", "--model=sonnet"])

    def test_claude_launch_options_reject_other_actions_and_invalid_text_before_spawn(self):
        with mock.patch.object(providers, "spawn") as spawn, mock.patch("agent_eta_tmux.Runtime") as runtime:
            for option in ("model", "effort", "permission_mode", "prompt"):
                for cli in (False, True):
                    with self.subTest(option=option, cli=cli), self.assertRaisesRegex(
                            providers.AccountError, "require a Claude session launch"):
                        providers.launch(self.store.find("codex"), str(self.root), cli=cli, **{option: "value"})
            account = {"provider": "claude"}
            with self.assertRaises(providers.AccountError):
                providers.launch(account, str(self.root), login=True, prompt="hello")
            for value in ("", " ", "bad\0text"):
                with self.subTest(value=value), self.assertRaises(providers.AccountError):
                    providers.launch(account, str(self.root), model=value)
        spawn.assert_not_called()
        runtime.assert_not_called()

    def test_claude_settings_do_not_bypass_live_writer_refusal(self):
        self.registered(("work",))
        with mock.patch.object(accounts, "launch") as launch, self.assertRaisesRegex(
                providers.AccountError, "live writer"):
            accounts.account_action(self.args("launch", "claude:work", resume="busy", model="opus", prompt="go"),
                                    inspect=lambda source: {"pid": 123})
        launch.assert_not_called()

    def test_a_resume_is_registered_before_its_viewer_even_when_none_attaches(self):
        import agent_eta_tmux
        calls = []
        args = self.args("launch", resume="r1", cli=True)
        with mock.patch.object(providers, "executable", return_value="/fake/codex"), \
                mock.patch("agent_eta_tmux.Runtime") as runtime:
            runtime.return_value.start.return_value = {"scope": "s"}
            runtime.return_value.attach.side_effect = lambda record: (
                calls.append("attach"), (_ for _ in ()).throw(agent_eta_tmux.TmuxError("no viewer")))
            with self.assertRaises(agent_eta_tmux.TmuxError):
                accounts.account_action(args, inspect=lambda source: None,
                                        launched=lambda account, record, resume: calls.append(
                                            ("launched", account["id"], record, resume)))
        self.assertEqual(calls, [("launched", "codex", {"scope": "s", "workspace": {"jira_key": None},
                                                        "source": "codex:r1"}, "r1"), "attach"])

    def test_resume_refuses_a_live_writer_before_starting_anything(self):
        args = self.args("launch", resume="thread", cli=True)
        cases = (({"gate": 123, "gate_reason": None}, "agent-eta attach codex:thread"),
                 ({"gate": None, "gate_reason": "desktop chats cannot be gated"},
                  r"live writer \(desktop chats cannot be gated\)"),
                 ({"pid": 123}, r"live writer \(a process of its own\)"))
        for writer, message in cases:
            with self.subTest(message), mock.patch.object(accounts, "launch") as launch, \
                    self.assertRaisesRegex(providers.AccountError, message):
                accounts.account_action(args, inspect=lambda source: writer)
            launch.assert_not_called()

    def test_codex_launch_encodes_the_directory_and_login_uses_the_native_cli(self):
        from urllib.parse import parse_qs, urlparse
        directory = str(self.root / "space ü ' $(no) &")
        with mock.patch.object(providers, "executable", side_effect=lambda kind: "/fake/" + kind), \
                mock.patch.object(providers, "spawn") as spawn:
            providers.launch(self.store.find("codex"), directory)
            command = spawn.call_args.args[0]
            self.assertEqual(command[0], "/fake/opener")
            self.assertEqual(parse_qs(urlparse(command[1]).query)["path"], [directory])
            providers.launch(self.store.find("codex"), directory, login=True)
            self.assertEqual(spawn.call_args.args[0][-2:], ["/fake/codex", "login"])

    def test_spawn_failure_and_early_nonzero_exit_are_reported_without_native_stderr(self):
        with self.assertRaises(providers.AccountError):
            providers.spawn(["/does/not/exist"])
        with self.assertRaises(providers.AccountError):
            providers.spawn([sys.executable, "-c", "raise SystemExit(2)"])


class NativeProviders(Isolated):
    def binary(self, source, variable):
        path = self.root / (variable + "-stub")
        path.write_text("#!" + sys.executable + "\n" + source)
        path.chmod(0o700)
        os.environ[variable] = str(path)

    def rpc(self, account=None, limits=None, error=False, hang=False):
        methods = self.root / "methods.jsonl"
        self.binary("import sys,json,time\n"
                    "account=" + repr(account) + "\nlimits=" + repr(limits) + "\n"
                    "for line in sys.stdin:\n"
                    " r=json.loads(line)\n"
                    " with open(" + repr(str(methods)) + ", 'a') as f:f.write(r['method']+'\\n')\n"
                    " if 'id' not in r:continue\n"
                    " if " + repr(hang) + " and r['method']=='account/read':time.sleep(10)\n"
                    " result={} if r['method']=='initialize' else {'account':account} if r['method']=='account/read' else limits\n"
                    " response={'id':r['id'],'result':result}\n"
                    " if " + repr(error) + " and r['method']=='account/rateLimits/read':response={'id':r['id'],'error':{'message':'PRIVATE-FAILURE'}}\n"
                    " print(json.dumps({'method':'unrelated/notification','params':{}}),flush=True)\n"
                    " print(json.dumps(response),flush=True)\n", "AGENT_ETA_CODEX_BIN")
        return methods

    def test_rpc_reads_auth_and_usage_without_threads_and_only_keeps_allowlisted_fields(self):
        methods = self.rpc({"type": "chatgpt", "email": "test@example.org", "token": "PRIVATE-MARKER"}, {
            "rateLimitsByLimitId": {"codex": {"primary": {"usedPercent": 30, "windowDurationMins": 300, "resetsAt": 2000}},
                                   "premium": {"primary": {"usedPercent": 90, "windowDurationMins": 60, "resetsAt": 2000}}}})
        result = providers.codex_read()
        self.assertEqual(result["auth_state"], "authenticated")
        self.assertEqual(result["windows"], [{"used": 30, "minutes": 300, "resets_at": 2000}])
        self.assertNotIn("PRIVATE-MARKER", json.dumps(result))
        self.assertNotIn("test@example.org", json.dumps(result))
        self.assertEqual(methods.read_text().splitlines(), ["initialize", "initialized", "account/read", "account/rateLimits/read"])

    def test_logged_out_does_not_request_usage_and_non_chatgpt_auth_is_not_logged_out(self):
        methods = self.rpc()
        self.assertEqual(providers.codex_read()["auth_state"], "logged_out")
        self.assertNotIn("account/rateLimits/read", methods.read_text())
        self.rpc({"type": "apiKey"})
        result = providers.codex_read()
        self.assertEqual(result["auth_state"], "authenticated")
        self.assertIsNone(result["windows"])

    def test_usage_error_retains_confirmed_auth_and_does_not_expose_native_errors(self):
        self.rpc({"type": "chatgpt"}, error=True)
        result = providers.codex_read()
        self.assertEqual(result["auth_state"], "authenticated")
        self.assertIsNone(result["windows"])
        self.assertNotIn("PRIVATE-FAILURE", result["error"])

    def test_rpc_timeout_is_bounded_and_closes_its_own_process(self):
        self.rpc({"type": "chatgpt"}, hang=True)
        start = time.monotonic()
        with self.assertRaises(providers.AccountError):
            providers.codex_read(timeout=0.2)
        self.assertLess(time.monotonic() - start, 2)

    def test_claude_status_accepts_explicit_logout_even_with_nonzero_exit(self):
        self.binary("import json\nprint(json.dumps({'loggedIn':False}))\nraise SystemExit(1)\n", "CLAUDE_BIN")
        self.assertEqual(providers.claude_read(self.store.find("claude:default"))["auth_state"], "logged_out")

    def test_claude_status_failure_is_unknown_not_assumed_logged_out(self):
        self.binary("print('PRIVATE-MARKER')\nraise SystemExit(1)\n", "CLAUDE_BIN")
        with self.assertRaises(providers.AccountError) as caught:
            providers.claude_read(self.store.find("claude:default"))
        self.assertNotIn("PRIVATE-MARKER", str(caught.exception))


    def whoami_stub(self, whoami):
        """A claude-account that reports a logged-in desktop identity and answers whoami with `whoami`."""
        self.binary("import json,sys\n"
                    "if sys.argv[1] == 'whoami':\n"
                    "    print(%r)\n"
                    "else:\n"
                    "    print(json.dumps({'loggedIn':True,'email':'desktop@example.org'}))\n" % whoami,
                    "AGENT_ETA_CLAUDE_ACCOUNT_BIN")

    def test_claude_status_trusts_the_token_owner_over_a_desktop_overwrite(self):
        self.registered()
        self.whoami_stub(json.dumps({"email": "work@example.org", "source": "token"}))
        result = providers.claude_read(self.store.find("claude:work"))
        self.assertEqual(result["auth_state"], "authenticated")
        self.assertEqual(result["identity"], providers.identity("work@example.org"))

    def test_claude_status_reports_a_real_other_token_owner(self):
        self.registered()
        self.whoami_stub(json.dumps({"email": "other@example.org", "source": "token"}))
        self.assertEqual(providers.claude_read(self.store.find("claude:work"))["auth_state"], "mismatch")

    def test_claude_status_claims_no_mismatch_when_the_owner_is_unverified(self):
        self.registered()
        self.whoami_stub(json.dumps({"email": None, "source": "unverified"}))
        result = providers.claude_read(self.store.find("claude:work"))
        self.assertEqual((result["auth_state"], result["identity"]), ("authenticated", None))
        self.whoami_stub("not json")
        self.assertEqual(providers.claude_read(self.store.find("claude:work"))["auth_state"], "authenticated")

if __name__ == "__main__":
    unittest.main()


class UsageProbe(Isolated):
    NOW = 10_000
    binary = NativeProviders.binary

    def state(self, seen=NOW - 1000, resets_at=NOW + 3600):
        directory = pathlib.Path(os.environ["CLAUDE_CONFIG_DIR"])
        directory.mkdir(exist_ok=True)
        windows = {"five_hour": {"used_percentage": 10, "resets_at": resets_at}} if resets_at else {}
        state = {"windows": windows}
        if seen is not None:
            state["windows_seen_at"] = seen
        (directory / "usage-state.json").write_text(json.dumps(state))

    def refresh(self, auth="authenticated", probe_error=None):
        probe = mock.Mock(side_effect=probe_error)
        with mock.patch.object(accounts, "codex_read", side_effect=providers.AccountError("Unavailable")), \
                mock.patch.object(accounts, "claude_read", return_value=self.result(auth)), \
                mock.patch.object(accounts, "claude_usage_probe", probe):
            self.store.refresh(now=self.NOW)
        return probe

    def test_a_stale_reading_in_an_open_window_is_probed_once(self):
        self.state()
        self.assertEqual(self.refresh().call_count, 1)

    def test_fresh_missing_closed_or_unauthenticated_readings_are_not_probed(self):
        cases = [
            ("fresh", dict(seen=self.NOW - 60), "authenticated"),
            ("expired window", dict(resets_at=self.NOW - 1), "authenticated"),
            ("no window", dict(resets_at=None), "authenticated"),
            ("logged out", {}, "logged_out"),
            ("mismatch", {}, "mismatch"),
        ]
        for label, state, auth in cases:
            with self.subTest(label):
                self.state(**state)
                self.assertEqual(self.refresh(auth).call_count, 0)
        with self.subTest("missing file"):
            (pathlib.Path(os.environ["CLAUDE_CONFIG_DIR"]) / "usage-state.json").unlink()
            self.assertEqual(self.refresh().call_count, 0)

    def test_the_environment_switch_disables_the_probe(self):
        self.state()
        os.environ["AGENT_ETA_NO_USAGE_PROBE"] = "1"
        self.assertEqual(self.refresh().call_count, 0)

    def test_a_failed_probe_is_reported_on_the_account_and_refresh_continues(self):
        self.state()
        self.refresh(probe_error=providers.AccountError("Claude usage probe got no reading"))
        account = next(a for a in self.store.snapshot(now=self.NOW)["accounts"] if a["id"] == "claude:default")
        self.assertEqual(account["auth_state"], "authenticated")
        self.assertEqual(account["error"], "Claude usage probe got no reading")

    def fake_claude(self, writes):
        pid_file = self.root / "probe.pid"
        state_file = pathlib.Path(os.environ["CLAUDE_CONFIG_DIR"]) / "usage-state.json"
        source = ("import json,os,time\n"
                  "open(" + repr(str(pid_file)) + ",'w').write(str(os.getpid()))\n")
        if writes:
            # An idle session repeats its last answer, then this one renders before and after its own limits arrive.
            source += ("import sys\n"
                       "own = sys.argv[sys.argv.index('--session-id') + 1]\n"
                       "week = {'used_percentage': 14, 'resets_at': 9000}\n"
                       "old = {'windows': {'seven_day': week}, 'windows_read_at': 50}\n"
                       "new = {'windows': {'five_hour': {'used_percentage': 9, 'resets_at': 900}, 'seven_day': week}}\n"
                       "for state in (dict(old, session_id='idle', windows_seen_at=100),\n"
                       "              dict(old, session_id=own, windows_seen_at=99),\n"
                       "              dict(new, session_id=own, windows_seen_at=100, windows_read_at=None)):\n"
                       "    with open(" + repr(str(state_file)) + ", 'w') as handle:\n"
                       "        json.dump(dict(state, updated_at=100), handle)\n"
                       "    time.sleep(0.3)\n")
        source += "time.sleep(60)\n"
        self.binary(source, "CLAUDE_BIN")
        return pid_file

    def assert_gone(self, pid_file):
        with self.assertRaises(ProcessLookupError):
            os.kill(int(pid_file.read_text()), 0)

    def test_the_probe_returns_once_the_cli_writes_a_reading_and_leaves_no_process(self):
        self.state()
        pid_file = self.fake_claude(writes=True)
        windows = providers.claude_usage_probe(self.store.find("claude:default"), timeout=10, directory=self.root / "probe")
        self.assertEqual(windows, [{"minutes": 300, "used": 9, "resets_at": 900},
                                   {"minutes": 10080, "used": 14, "resets_at": 9000}])
        self.assert_gone(pid_file)

    def test_the_probe_times_out_without_a_reading_and_leaves_no_process(self):
        self.state()
        pid_file = self.fake_claude(writes=False)
        with self.assertRaisesRegex(providers.AccountError, "trust the probe folder"):
            providers.claude_usage_probe(self.store.find("claude:default"), timeout=2, directory=self.root / "probe")
        self.assert_gone(pid_file)

    FRESH = [{"minutes": 300, "used": 40, "resets_at": NOW + 3600}, {"minutes": 10080, "used": 14, "resets_at": NOW + 90_000}]

    def renew(self, minutes=(300,), identifier="claude:default", found=FRESH, now=NOW):
        """Whether the stored reading changed, and how often the hidden CLI started for it."""
        with mock.patch.dict(os.environ, AGENT_ETA_NO_REFRESH="0"), \
                mock.patch.object(accounts, "claude_usage_probe", return_value=found) as probe:
            return self.store.renew_usage(identifier, minutes, now), probe.call_count

    def test_only_a_missing_ended_or_old_reading_no_longer_holds(self):
        five, week = self.FRESH
        cases = [("fresh", self.FRESH, 60, True),
                 ("no 5h window in it", [week], 60, False),
                 ("5h window reset since", [dict(five, resets_at=self.NOW - 1), week], 60, False),
                 ("an old answer an idle session repeats", self.FRESH, 1000, False),
                 ("no reading at all", [], None, False)]
        for label, windows, age, holds in cases:
            with self.subTest(label):
                read_at = None if age is None else self.NOW - age
                self.assertEqual(accounts.reading_holds(windows, read_at, (300,), self.NOW), holds)

    def test_a_reading_renewed_by_another_caller_starts_no_cli(self):
        self.seed("claude:default", auth_state="authenticated", windows=self.FRESH, read_at=self.NOW - 5)
        self.assertEqual(self.renew(), (True, 0))

    def test_other_accounts_and_windows_and_the_switches_start_no_cli(self):
        self.seed("claude:default", auth_state="authenticated")
        for arguments in (dict(identifier="codex"), dict(minutes=(44640,))):
            with self.subTest(arguments):
                self.assertEqual(self.renew(**arguments), (False, 0))
        with mock.patch.dict(os.environ, AGENT_ETA_NO_USAGE_PROBE="1"):
            self.assertEqual(self.renew(), (False, 0))
        self.seed("claude:default", auth_state="logged_out")
        self.assertEqual(self.renew(), (False, 0))

    def test_a_failed_renewal_counts_for_the_next_calls_too(self):
        self.seed("claude:default", auth_state="authenticated")
        for now, starts in ((self.NOW, 1), (self.NOW + 60, 0)):
            with self.subTest(now), mock.patch.object(
                    accounts, "claude_usage_probe", side_effect=providers.AccountError("got no reading")) as probe, \
                    mock.patch.dict(os.environ, AGENT_ETA_NO_REFRESH="0"):
                with self.assertRaisesRegex(providers.AccountError, "got no reading"):
                    self.store.renew_usage("claude:default", (300,), now)
                self.assertEqual(probe.call_count, starts)
        account = next(a for a in self.store.snapshot(now=self.NOW)["accounts"] if a["id"] == "claude:default")
        self.assertEqual(account["error"], "got no reading")
        self.assertEqual(self.renew(now=self.NOW + accounts.PROBE_SECONDS + 1), (True, 1))

    def test_a_window_the_account_does_not_have_is_not_asked_for_again_at_once(self):
        self.seed("claude:default", auth_state="authenticated")
        week = [self.FRESH[1]]
        self.assertEqual(self.renew(found=week), (True, 1))
        self.assertEqual(self.renew(found=week, now=self.NOW + 60), (False, 0))
        self.assertEqual(self.renew(found=week, now=self.NOW + accounts.PROBE_SECONDS + 1), (True, 1))

    def test_a_window_that_reset_after_the_last_probe_is_asked_for_at_once(self):
        self.seed("claude:default", auth_state="authenticated")
        ending = [dict(self.FRESH[0], resets_at=self.NOW + 30), self.FRESH[1]]
        self.assertEqual(self.renew(found=ending), (True, 1))
        self.assertEqual(self.renew(now=self.NOW + 60), (True, 1))

    def test_an_idle_session_never_replaces_a_newer_answer(self):
        self.seed("claude:default", auth_state="authenticated", windows=self.FRESH, seen_at=self.NOW, read_at=self.NOW)
        week = {"agent": "claude", "minutes": 10080, "used": 12, "resets_at": self.NOW + 90_000, "seen_at": self.NOW + 30}
        for label, read_at, used in (("repeated old answer", self.NOW - 5000, [40, 14]), ("new answer", self.NOW + 20, [12])):
            with self.subTest(label):
                data = self.store.snapshot([dict(week, read_at=read_at)], now=self.NOW + 30)
                self.assertEqual([w["used"] for w in data["usage"] if w["account_id"] == "claude:default"], used)

    def pace(self, error=None, account="claude:default", five_hour=None, window=("5h",)):
        """Exit code, output and errors of `pace` while usage-state.json holds an idle session's old answer: the 7d
        window and `five_hour`, a tuple of the percentage used and the seconds until its reset."""
        directory = pathlib.Path(os.environ["CLAUDE_CONFIG_DIR"])
        directory.mkdir(exist_ok=True)
        now = int(time.time())
        windows = {"seven_day": {"used_percentage": 14, "resets_at": now + 90_000}}
        if five_hour:
            windows["five_hour"] = {"used_percentage": five_hour[0], "resets_at": now + five_hour[1]}
        (directory / "usage-state.json").write_text(json.dumps({
            "windows": windows, "windows_seen_at": now, "windows_read_at": now - 6000}))
        self.seed("claude:default", auth_state="authenticated")
        fresh = [dict(window, resets_at=window["resets_at"] - self.NOW + now) for window in self.FRESH]
        with mock.patch.dict(os.environ, AGENT_ETA_NO_REFRESH="0"), \
                mock.patch.object(accounts, "claude_usage_probe", return_value=fresh, side_effect=error), \
                mock.patch.object(accounts.AccountStore, "maybe_refresh"), mock.patch.object(eta.signal, "signal"), \
                mock.patch("sys.stderr", new_callable=io.StringIO) as errors:
            out = io.StringIO()
            action = eta.pace_api.pace_action
            with mock.patch.object(eta.pace_api, "pace_action", lambda *a, **k: action(*a, **dict(k, out=out))):
                code = eta.cmd_pace(argparse.Namespace(account=account, window=window, wait=False))
        return code, out.getvalue(), errors.getvalue()

    def test_pace_reads_an_account_whose_only_session_is_idle(self):
        code, out, _ = self.pace()
        self.assertEqual(code, 0, out)
        self.assertIn("used 40%, tick 80%, on pace", out)

    def test_pace_leaves_a_quota_that_is_no_claude_account_as_it_is(self):
        row = {"account_id": "jetbrains", "minutes": 44640, "used": 10, "resets_at": time.time() + 3600}
        with mock.patch.object(eta, "jetbrains_usage", return_value=[row]):
            for account, window, code, text in (("jetbrains", None, 0, "used 10%"),
                                                ("claude:unknown", ["5h"], 2, "no usage reading")):
                with self.subTest(account):
                    found, out, errors = self.pace(account=account, window=window)
                    self.assertEqual((found, errors), (code, ""), out)
                    self.assertIn(text, out)

    def test_pace_never_guesses_when_the_reading_cannot_be_renewed(self):
        failed = providers.AccountError("Claude usage probe got no reading")
        cases = [("no 5h window in the old answer", None, 2, "no usage reading"),
                 ("its window has reset since", (40, -60), 2, "no usage reading"),
                 ("on pace back then", (40, 3600), 2, "no usage reading"),
                 ("ahead already back then", (95, 3600), 1, "used 95%, tick 80%, ahead")]
        for label, five_hour, code, text in cases:
            with self.subTest(label):
                found, out, errors = self.pace(error=failed, five_hour=five_hour)
                self.assertEqual(found, code, out)
                self.assertIn(text, out)
                self.assertIn("probe got no reading", errors)

    def test_a_callers_timeout_stops_the_hidden_cli_of_pace(self):
        self.seed("claude:default", auth_state="authenticated")
        # The background refresh would start the same fake CLI.
        self.store.update(lambda cache: cache.update(refresh_attempted_at=time.time()))
        pid_file = self.fake_claude(writes=False)
        script = pathlib.Path(__file__).with_name("agent-eta")
        pace = subprocess.Popen([sys.executable, str(script), "pace", "claude:default", "--window", "5h"],
                                env=dict(os.environ, AGENT_ETA_NO_REFRESH="0"), stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)
        self.addCleanup(pace.wait)
        self.addCleanup(pace.kill)
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and not (pid_file.exists() and pid_file.read_text()):
            time.sleep(0.05)
        pace.terminate()
        self.assertEqual(pace.wait(10), 128 + eta.signal.SIGTERM)
        self.assert_gone(pid_file)

    def snapshot_account(self, agent="claude", age=600):
        data = self.store.snapshot([self.reading(agent=agent, seen=self.NOW - age, reset=self.NOW + 3600)], now=self.NOW)
        account_id = "claude:default" if agent == "claude" else "codex"
        return next(a for a in data["accounts"] if a["id"] == account_id)

    def test_a_claude_reading_stays_current_until_the_probe_is_due(self):
        self.seed("claude:default", auth_state="authenticated")
        # Oldest first: the cache keeps the newest reading.
        cases = [("claude 1300 s", "claude", 1300, "stale"), ("claude 600 s", "claude", 600, "current"),
                 ("codex 600 s", "codex", 600, "stale")]
        for label, agent, age, status in cases:
            with self.subTest(label):
                self.assertEqual(self.snapshot_account(agent, age)["usage_status"], status)
        with self.subTest("auth unknown"):
            self.seed("claude:default", auth_state="unknown")
            self.assertEqual(self.snapshot_account("claude", 600)["usage_status"], "stale")
        with self.subTest("probe disabled"):
            self.seed("claude:default", auth_state="authenticated")
            os.environ["AGENT_ETA_NO_USAGE_PROBE"] = "1"
            self.assertEqual(self.snapshot_account("claude", 600)["usage_status"], "stale")

    def test_a_stale_claude_reading_without_an_open_window_reports_a_paused_probe(self):
        self.state(resets_at=self.NOW - 1)
        self.seed("claude:default", auth_state="unknown")
        self.assertFalse(self.snapshot_account(age=1300)["probe_paused"])
        self.seed("claude:default", auth_state="authenticated")
        account = self.snapshot_account(age=1300)
        self.assertEqual((account["usage_status"], account["probe_paused"]), ("stale", True))
        self.state()
        self.assertFalse(self.snapshot_account(age=1300)["probe_paused"])
        self.assertFalse(self.snapshot_account(age=600)["probe_paused"])
        self.assertFalse(self.snapshot_account("codex", 1300)["probe_paused"])
