"""Claude branch names in the session and task lists."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import agent_eta_titles as titles
from test_agent_eta import eta


class BranchTitles(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.record = {"name": "Branched session (Branch)", "nameSource": "user", "sessionId": "child"}
        paths = mock.patch.object(eta, "claude_transcript_paths", side_effect=self.paths)
        paths.start()
        self.addCleanup(paths.stop)
        terminal = mock.patch.object(eta, "managed_terminal", return_value={"workspace": {"jira_key": "LAB-12"}})
        self.terminal = terminal.start()
        self.addCleanup(terminal.stop)

    def paths(self, session):
        path = self.root / (session + ".jsonl")
        return [str(path)] if path.exists() else []

    def write(self, session, *rows):
        path = self.root / (session + ".jsonl")
        path.write_text("".join(json.dumps(row) + "\n" for row in rows))
        return path

    def branch(self, session="child", parent="source"):
        return self.write(session, {"type": "system", "sessionId": session, "forkedFrom": {"sessionId": parent}},
                          {"type": "custom-title", "customTitle": self.record["name"]})

    def test_generic_user_name_inherits_source_for_session_and_task(self):
        child = self.branch()
        self.write("source", {"type": "ai-title", "aiTitle": "Garden map"})
        with child.open("ab") as stream:
            stream.write(b"x" * (titles.TRANSCRIPT_TAIL + 1))
        expected = "Garden map (Branch)"
        self.assertEqual(eta.claude_name(self.record, 55), expected)
        with mock.patch.object(eta, "claude_session", return_value=self.record):
            self.assertEqual(eta.session_name({"agent": "claude", "session": {"pid": 55}}, {}), expected)
        self.terminal.assert_not_called()

    def test_derived_nested_branch_inherits_custom_title_once(self):
        self.branch()
        self.branch("source", "original")
        self.write("original", {"type": "custom-title", "customTitle": "Field notes (Branch)"},
                   {"type": "ai-title", "aiTitle": "Map"})
        record = dict(self.record, nameSource="derived", name="folder")
        self.assertEqual(eta.claude_name(record, 55), "Field notes (Branch)")

    def test_explicit_name_wins(self):
        self.branch()
        for name in ("Manual", "Other title (Branch)", "Branched session (Branch) notes"):
            self.assertEqual(eta.claude_name(dict(self.record, name=name), 55), name)
        self.terminal.assert_not_called()

    def test_missing_parent_or_transcript_uses_assigned_desktop(self):
        self.assertEqual(eta.claude_name(self.record, 55), "LAB-12 (Branch)")
        self.branch()
        self.assertEqual(eta.claude_name(self.record, 55), "LAB-12 (Branch)")
        self.terminal.assert_called_with({"agent": "claude", "pid": 55})

    def test_cycle_and_bad_metadata_do_not_hide_row(self):
        self.terminal.return_value = None
        self.branch()
        self.branch("source", "child")
        self.assertEqual(eta.claude_name(self.record, 55), self.record["name"])
        for parent in ("../other", "path/to/session", None, {}, 5):
            child = self.branch(parent=parent)
            with child.open("a") as stream:
                stream.write('{"forkedFrom":')
            self.assertEqual(eta.claude_name(self.record, 55), self.record["name"])

    def test_saved_placement_requires_one_unambiguous_desktop(self):
        window = {"desktops": ["Studio"]}
        placement = {"windows": [window]}
        self.terminal.return_value = {"workspace": {"placement": placement}}
        self.assertEqual(eta.claude_name(self.record, 55), "Studio (Branch)")
        window["all_desktops"] = True
        self.assertEqual(eta.claude_name(self.record, 55), self.record["name"])
        window.update(all_desktops=False, desktops=["Studio", "Music"])
        self.assertEqual(eta.claude_name(self.record, 55), self.record["name"])
