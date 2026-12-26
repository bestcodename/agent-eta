"""The pace gate: whether an account's usage is at or below the even-pace tick of every window.

The tick is the share of a usage window that has passed, the mark the usage bars of the list and
the widget show. An account is on pace while no window's usage runs ahead of its tick. A batch
runner calls `agent-eta pace <account>` before each run, so it spends a quota no faster than time
passes and never uses a window up early.
"""

import sys
import time

EXIT_ON_PACE = 0
EXIT_AHEAD = 1
EXIT_NO_READING = 2

# A wait ends this long after the computed catch-up, so the next check sees the tick past the usage.
WAIT_MARGIN = 60


def window_name(minutes):
    """A window length as the list prints it: 5h, 7d, 31d."""
    if minutes % 1440 == 0:
        return "%dd" % (minutes // 1440)
    if minutes % 60 == 0:
        return "%dh" % (minutes // 60)
    return "%dm" % minutes


def window_tick(window, now):
    """Return (used, elapsed, catch_up) in percent and epoch seconds, or None when the reading is
    of a window that has reset since. Such a window started over, so its usage is unknown and
    counts as on pace. `catch_up` is when the tick reaches `used`, the reset at 100 % or more."""
    resets_at = window.get("resets_at")
    used = window.get("used")
    if not resets_at or resets_at <= now or used is None:
        return None
    length = window["minutes"] * 60
    start = resets_at - length
    used = float(used)
    elapsed = max(0.0, min(100.0, 100.0 * (now - start) / length))
    catch_up = resets_at if used >= 100 else start + used / 100.0 * length
    return used, elapsed, catch_up


def check(windows, account, now, only=None):
    """Return (state, wait_until, lines) for every window of `account`, or only those named in `only`
    (such as {"5h"}) when it is given.

    `state` is EXIT_ON_PACE, EXIT_AHEAD or EXIT_NO_READING. `wait_until` is the latest catch-up
    of the windows that run ahead, or None. `lines` describe each window for the user."""
    own = sorted((w for w in windows if w.get("account_id") == account), key=lambda w: w["minutes"])
    if only:
        own = [w for w in own if window_name(w["minutes"]) in only]
    if not own:
        return EXIT_NO_READING, None, ["%s: no usage reading" % account]
    lines = []
    wait_until = None
    for window in own:
        name = window_name(window["minutes"])
        tick = window_tick(window, now)
        if tick is None:
            lines.append("%s %s: reset since the last reading, on pace" % (account, name))
            continue
        used, elapsed, catch_up = tick
        if used <= elapsed:
            lines.append("%s %s: used %.0f%%, tick %.0f%%, on pace" % (account, name, used, elapsed))
            continue
        wait_until = catch_up if wait_until is None else max(wait_until, catch_up)
        lines.append("%s %s: used %.0f%%, tick %.0f%%, ahead until %s"
                     % (account, name, used, elapsed, time.strftime("%d.%m. %H:%M", time.localtime(catch_up))))
    return (EXIT_ON_PACE if wait_until is None else EXIT_AHEAD), wait_until, lines


def still_ahead(windows, now):
    """The readings that prove an account ahead however old they are, because usage only grows until the reset."""
    ticks = ((window, window_tick(window, now)) for window in windows)
    return [window for window, tick in ticks if tick and tick[0] > tick[1]]


def window_lengths(names, lengths):
    """The window lengths in minutes that `names` (such as ["5h"]) ask for, all of `lengths` without names."""
    return [minutes for minutes in lengths if not names or window_name(minutes) in names]


def add_parser(sub):
    parser = sub.add_parser("pace", help="exit 0 when an account's usage is at or below the tick of every window")
    parser.add_argument("account", help="the account_id of list --json, e.g. codex or claude:me@example.org")
    parser.add_argument("--wait", action="store_true", help="sleep until every window is on pace, then exit 0")
    parser.add_argument("--window", action="append", metavar="NAME",
                        help="check only this window, as the list names it (5h, 7d); repeatable")


def pace_action(args, read_windows, clock=time.time, sleep=time.sleep, out=sys.stdout, on_wait=None):
    """Run `agent-eta pace`. `read_windows(now)` returns the usage rows list --json shows, and `on_wait(now, until)`
    learns of every wait before it starts."""
    while True:
        now = clock()
        state, wait_until, lines = check(read_windows(now), args.account, now, set(getattr(args, "window", None) or []))
        for line in lines:
            print(line, file=out)
        if state != EXIT_AHEAD or not args.wait:
            return state
        pause = max(WAIT_MARGIN, int(wait_until - now) + WAIT_MARGIN)
        print("waiting %ds" % pause, file=out)
        out.flush()
        if on_wait:
            on_wait(now, now + pause)
        sleep(pause)
