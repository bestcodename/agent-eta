"""Tests for agent_eta_pace: the pace check per window and `agent-eta pace` with and without --wait."""

import argparse
import io
import unittest

import agent_eta_pace as pace

HOUR = 3600
NOW = 1_000_000


def window(minutes, used, resets_in, account="codex"):
    return {"account_id": account, "minutes": minutes, "used": used, "resets_at": NOW + resets_in}


class Check(unittest.TestCase):
    def test_usage_at_or_below_the_tick_is_on_pace(self):
        # 3 of 5 hours passed, so the tick stands at 60 %.
        state, wait_until, lines = pace.check([window(300, 60, 2 * HOUR)], "codex", NOW)
        self.assertEqual(state, pace.EXIT_ON_PACE)
        self.assertIsNone(wait_until)
        self.assertIn("on pace", lines[0])

    def test_usage_ahead_waits_until_the_tick_reaches_it(self):
        # The window started 1 hour ago; 40 % of 5 hours is reached 2 hours after its start.
        state, wait_until, _ = pace.check([window(300, 40, 4 * HOUR)], "codex", NOW)
        self.assertEqual(state, pace.EXIT_AHEAD)
        self.assertEqual(wait_until, NOW + HOUR)

    def test_a_used_up_window_waits_for_its_reset(self):
        state, wait_until, _ = pace.check([window(300, 100, 2 * HOUR)], "codex", NOW)
        self.assertEqual(state, pace.EXIT_AHEAD)
        self.assertEqual(wait_until, NOW + 2 * HOUR)

    def test_the_latest_catch_up_of_all_windows_counts(self):
        windows = [window(300, 40, 4 * HOUR), window(10080, 16, 167 * HOUR)]
        _, wait_until, lines = pace.check(windows, "codex", NOW)
        self.assertEqual(wait_until, NOW - HOUR + round(0.16 * 168 * HOUR))
        self.assertEqual([line.split(":")[0] for line in lines], ["codex 5h", "codex 7d"])

    def test_a_window_reset_since_its_reading_counts_as_on_pace(self):
        windows = [window(300, 100, -60), window(10080, 1, 166 * HOUR)]
        state, _, lines = pace.check(windows, "codex", NOW)
        self.assertEqual(state, pace.EXIT_ON_PACE)
        self.assertIn("reset since the last reading", lines[0])

    def test_other_accounts_are_ignored_and_none_left_is_no_reading(self):
        windows = [window(300, 100, HOUR, account="claude:someone@example.org")]
        state, wait_until, _ = pace.check(windows, "codex", NOW)
        self.assertEqual(state, pace.EXIT_NO_READING)
        self.assertIsNone(wait_until)


    def test_only_the_named_window_counts(self):
        windows = [window(300, 40, 4 * HOUR), window(10080, 1, 166 * HOUR)]
        state, _, lines = pace.check(windows, "codex", NOW, {"7d"})
        self.assertEqual(state, pace.EXIT_ON_PACE)
        self.assertEqual(len(lines), 1)
        state, _, _ = pace.check(windows, "codex", NOW, {"5h"})
        self.assertEqual(state, pace.EXIT_AHEAD)

    def test_an_unknown_window_name_is_no_reading(self):
        state, _, _ = pace.check([window(300, 40, 4 * HOUR)], "codex", NOW, {"31d"})
        self.assertEqual(state, pace.EXIT_NO_READING)


class Action(unittest.TestCase):
    def run_action(self, wait, readings):
        clock = {"now": NOW}
        slept = []

        def sleep(seconds):
            slept.append(seconds)
            clock["now"] += seconds

        args = argparse.Namespace(account="codex", wait=wait, window=None)
        out = io.StringIO()
        state = pace.pace_action(args, lambda now: readings(now), clock=lambda: clock["now"], sleep=sleep, out=out)
        return state, slept, out.getvalue()

    def test_without_wait_an_ahead_account_exits_one_at_once(self):
        state, slept, _ = self.run_action(False, lambda now: [window(300, 40, 4 * HOUR)])
        self.assertEqual(state, pace.EXIT_AHEAD)
        self.assertEqual(slept, [])

    def test_wait_sleeps_past_the_catch_up_and_rereads(self):
        reading = {"resets_at": NOW + 4 * HOUR}

        def readings(now):
            return [{"account_id": "codex", "minutes": 300, "used": 40, "resets_at": reading["resets_at"]}]

        state, slept, out = self.run_action(True, readings)
        self.assertEqual(state, pace.EXIT_ON_PACE)
        self.assertEqual(slept, [HOUR + pace.WAIT_MARGIN])
        self.assertIn("waiting", out)

    def test_every_wait_is_announced_before_it_starts(self):
        clock = {"now": NOW}
        calls = []

        def sleep(seconds):
            calls.append(("sleep", seconds))
            clock["now"] += seconds

        pace.pace_action(argparse.Namespace(account="codex", wait=True, window=None),
                         lambda now: [window(300, 40, 4 * HOUR)], clock=lambda: clock["now"], sleep=sleep,
                         out=io.StringIO(), on_wait=lambda now, until: calls.append(("wait", now, until)))
        pause = HOUR + pace.WAIT_MARGIN
        self.assertEqual(calls, [("wait", NOW, NOW + pause), ("sleep", pause)])

    def test_wait_without_a_reading_gives_up(self):
        state, slept, _ = self.run_action(True, lambda now: [])
        self.assertEqual(state, pace.EXIT_NO_READING)
        self.assertEqual(slept, [])


class StillAhead(unittest.TestCase):
    def test_an_old_reading_only_holds_back(self):
        ahead, behind = window(300, 90, HOUR), window(10080, 10, HOUR)
        reset = window(300, 90, -HOUR)
        self.assertEqual(pace.still_ahead([ahead, behind, reset], NOW), [ahead])


class WindowName(unittest.TestCase):
    def test_names_ask_for_their_lengths(self):
        for names, lengths in ((None, [300, 10080]), (["5h"], [300]), (["31d"], [])):
            with self.subTest(names):
                self.assertEqual(pace.window_lengths(names, (300, 10080)), lengths)

    def test_names_match_the_list(self):
        self.assertEqual([pace.window_name(m) for m in (300, 10080, 44640, 90)], ["5h", "7d", "31d", "90m"])


if __name__ == "__main__":
    unittest.main()
