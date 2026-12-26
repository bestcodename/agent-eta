"""Read Claude Code titles and branch ancestry without editing live sessions."""

import json
import re
from pathlib import Path

# Claude repeats titles periodically, even in transcripts many megabytes long.
TRANSCRIPT_TAIL = 2 * 1024 * 1024
BRANCH = re.compile(r"Branched session(?: \(Branch\))+")
SESSION_ID = re.compile(r"[a-zA-Z0-9_-]+")


def _records(data, marker):
    for line in data.splitlines():
        if marker not in line:
            continue
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict):
            yield row


def transcript_title(path):
    """Prefer custom titles to generated ones within the most recent title block."""
    try:
        with open(path, "rb") as handle:
            size = handle.seek(0, 2)
            for start in ((size - TRANSCRIPT_TAIL, 0) if size > TRANSCRIPT_TAIL else (0,)):
                handle.seek(start)
                titles = {}
                for row in _records(handle.read(size - start), b'-title"'):
                    kind = row.get("type")
                    if kind in ("custom-title", "ai-title"):
                        title = row.get("customTitle" if kind == "custom-title" else "aiTitle")
                        if isinstance(title, str) and title:
                            titles[kind] = title
                if titles:
                    return titles.get("custom-title") or titles.get("ai-title")
    except OSError:
        pass
    return None


def _parent(path):
    """Copied messages at the beginning of a branch identify its source transcript."""
    try:
        with path.open("rb") as handle:
            for row in _records(handle.read(65536), b'"forkedFrom"'):
                fork = row.get("forkedFrom")
                if not isinstance(fork, dict) or row.get("sessionId") != path.stem:
                    continue
                parent = fork.get("sessionId")
                if isinstance(parent, str) and SESSION_ID.fullmatch(parent):
                    return path.with_name(parent + ".jsonl")
    except OSError:
        pass
    return None


def branch_title(path):
    """Follow sibling transcripts only. Bound work for cycles and deeply nested forks."""
    seen = {Path(path)}
    current = Path(path)
    for _ in range(8):
        current = _parent(current)
        if current is None or current in seen:
            break
        seen.add(current)
        title = transcript_title(current)
        if title and not BRANCH.fullmatch(title):
            return title
    return None


def desktop_name(terminal):
    """Use a managed assignment or one saved viewer desktop without querying KWin."""
    workspace = (terminal or {}).get("workspace") or {}
    if not isinstance(workspace, dict):
        return None
    key = workspace.get("jira_key")
    if isinstance(key, str) and key:
        return key
    placement = workspace.get("placement")
    windows = placement.get("windows") if isinstance(placement, dict) else None
    if isinstance(windows, list) and len(windows) == 1 and isinstance(windows[0], dict):
        desktops = windows[0].get("desktops")
        if not windows[0].get("all_desktops") and isinstance(desktops, list) and len(desktops) == 1:
            if isinstance(desktops[0], str) and desktops[0]:
                return desktops[0]
    return None
