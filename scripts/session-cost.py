#!/usr/bin/env python3
"""Measure what each method command session cost (MD-006, Phase 0).

Reads the Claude Code transcripts on this machine (~/.claude/projects/*/*.jsonl),
finds every run of a method command, and prints per run: the command and its
arguments, turns, cache read, cache write, output, the context per turn (average
and largest), the wall time, the time spent in tools by kind, and the tokens its
tool results brought in by kind: the plan or the brief, standards, code, test output
(MD-007; estimated at four characters a token).

It reads nothing else and sends nothing anywhere.

    python3 scripts/session-cost.py                      # every run
    python3 scripts/session-cost.py --command build-increment --args B-SPINE
    python3 scripts/session-cost.py --since 2026-12-01 --csv

A run starts where the command is typed, or where a message the person wrote
names it ("start /plan-unit for B05", marked "from chat"), and ends where the next method command
starts in the same session, or at the session's end. A turn is one request to
the model; a request split over several transcript lines is counted once.
Context is input + cache write + cache read for that request. Subagent turns
(side chains) are left out and counted on their own. The text a skill loads when
it starts is never taken for a command named in chat.
"""

import argparse
import csv
import glob
import json
import os
import re
import sys
from datetime import datetime

COMMANDS = {
    "build-increment", "build-chunk", "build-checkpoint", "plan-unit", "plan-build-group",
    "sync-worklogs", "design-group", "map-screens", "split-blueprint", "init-project",
}
COMMAND_RE = re.compile(r"<command-name>/?([\w:-]+)</command-name>")
ARGS_RE = re.compile(r"<command-args>(.*?)</command-args>", re.S)
# A run started from chat: a message the person wrote that names a method command
# ("start /plan-unit for B-SECURITY"), not the text of a command itself.
SAID_RE = re.compile(r"(?<![\w/{])/(" + "|".join(sorted(COMMANDS)) + r")\b([^\n]*)")

TEST_RE = re.compile(r"\b(jest|vitest|playwright|mocha|pytest|test:|run test|pnpm test|npm test|yarn test|npx test|\btest\b)")
STATIC_RE = re.compile(r"\b(tsc|typecheck|type-check|lint|eslint|prettier|boundar|depcruise|check:)")
READ_RE = re.compile(r"^\s*(cd [^;&]+(&&|;)\s*)?(cat|sed|grep|rg|head|tail|ls|find|wc|awk|diff|less|tree)\b")
GIT_RE = re.compile(r"^\s*(cd [^;&]+(&&|;)\s*)?git\b")
# The project's test runner (MD-006): `npm run check -- {scope}`.
RUNNER_RE = re.compile(r"\bcheck\s+--\s+(static|unit|db|browser|all)\b")
# Which suite a test command runs (MD-009 follow-up): browser, database, unit, or all of them.
SUITE_RES = [
    ("browser", re.compile(r"playwright|test:e2e|check\s+--\s+browser")),
    ("db", re.compile(r"test:db|--project[ =]db\b|check\s+--\s+db")),
    ("unit", re.compile(r"test:unit|--project[ =]unit\b|check\s+--\s+unit|vitest run(?!.*\bdb\b)")),
    ("all", re.compile(r"check\s+--\s+all|npm (run )?test\b(?!:)")),
]
RERUN_RE = re.compile(r"--failed|--last-failed|\s-g\s|--grep")


def test_suite(cmd):
    """The suite a test command runs: browser, db, unit, all; "mixed" for more than one; "other" for none named."""
    found = [name for name, rx in SUITE_RES if rx.search(cmd)]
    return found[0] if len(found) == 1 else ("mixed" if found else "other")


def ts(value):
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def tool_kind(name, tool_input):
    if name in ("Read", "Grep", "Glob", "NotebookRead"):
        return "reads"
    if name in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        return "edits"
    if name == "Bash":
        cmd = (tool_input or {}).get("command", "")
        runner = RUNNER_RE.search(cmd)
        if runner:
            return "static" if runner.group(1) == "static" else "tests"
        if STATIC_RE.search(cmd) and not TEST_RE.search(cmd):
            return "static"
        if TEST_RE.search(cmd):
            return "tests"
        if GIT_RE.search(cmd):
            return "git"
        if READ_RE.search(cmd):
            return "reads"
        return "shell"
    if name.startswith("mcp__"):
        return "mcp"
    return "other"


def result_kind(kind, tool_input):
    """What a tool result brought in: the plan or the brief, standards, code, test output."""
    # A Windows path's backslashes become slashes, so its reads are sorted as a Mac's are (MD-009).
    s = json.dumps(tool_input or {}).replace("\\\\", "/")
    if "brief.py" in s or "delivery/units/" in s or re.search(r"(?<![\w.-])b[0-9a-z]*(-[0-9a-z]+)+\.md", s):
        return "plan"
    if "standards/" in s or "stacks/" in s:
        return "standards"
    if kind in ("tests", "static"):
        return "test_output"
    if kind == "reads":
        return "code"
    return None


def result_tokens(content):
    """A tool result's tokens: its text at four characters a token, an image at about 1,600."""
    if isinstance(content, str):
        return len(content) // 4
    n = 0
    for part in content if isinstance(content, list) else []:
        if isinstance(part, dict) and part.get("type") == "image":
            n += 1600
        elif isinstance(part, dict):
            n += len(part.get("text", "")) // 4
    return n


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text")
    return ""


def new_run(session, project, command, args, start):
    return {
        "session": session, "project": project, "command": command, "args": args,
        "start": start, "end": start, "turns": 0, "cache_read": 0, "cache_write": 0,
        "input": 0, "output": 0, "contexts": [], "side_turns": 0,
        "tool_time": {}, "tool_calls": {}, "read_tokens": {}, "test_commands": set(),
    }


def runs_in(path, seen, seen_tools):
    """seen and seen_tools are shared by every file: a resumed session's file repeats the
    turns and tool calls of the one it resumed, and each is counted once (MD-009)."""
    project = os.path.basename(os.path.dirname(path))
    session = os.path.splitext(os.path.basename(path))[0]
    runs, run = [], None
    pending = {}  # tool_use_id -> (kind, started, run)
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            when = ts(d.get("timestamp"))
            msg = d.get("message") or {}
            if d.get("type") == "user" and not d.get("isSidechain"):
                text = text_of(msg.get("content"))
                m = COMMAND_RE.search(text)
                said = None if m or d.get("isMeta") or text.lstrip().startswith("# ") else SAID_RE.search(text)
                if said:
                    run = new_run(session, project, said.group(1), (said.group(2).strip()[:60] + " (from chat)").strip(), when)
                    runs.append(run)
                elif m:
                    name = m.group(1).split(":")[-1]
                    if name in COMMANDS:
                        a = ARGS_RE.search(text)
                        run = new_run(session, project, name, (a.group(1).strip() if a else ""), when)
                        runs.append(run)
                    elif name == "clear":
                        run = None
                if isinstance(msg.get("content"), list):
                    for c in msg["content"]:
                        if isinstance(c, dict) and c.get("type") == "tool_result":
                            kind, started, owner, rk, extra = pending.pop(c.get("tool_use_id"), (None, None, None, None, ()))
                            if owner is not None and rk:
                                owner["read_tokens"][rk] = owner["read_tokens"].get(rk, 0) + result_tokens(c.get("content"))
                            if owner is not None and started and when:
                                secs = (when - started).total_seconds()
                                for key in (kind, *extra):
                                    owner["tool_time"][key] = owner["tool_time"].get(key, 0) + secs
            if run is None or when is None:
                continue
            run["end"] = max(run["end"], when) if run["end"] else when
            if d.get("type") != "assistant":
                continue
            if isinstance(msg.get("content"), list):
                for c in msg["content"]:
                    if isinstance(c, dict) and c.get("type") == "tool_use":
                        if c.get("id") in seen_tools:
                            continue
                        seen_tools.add(c.get("id"))
                        kind = tool_kind(c.get("name", ""), c.get("input"))
                        if not d.get("isSidechain"):
                            run["tool_calls"][kind] = run["tool_calls"].get(kind, 0) + 1
                            extra = ()
                            if kind == "tests":
                                cmd = " ".join(str((c.get("input") or {}).get("command", "")).split())
                                extra = ("suite:" + test_suite(cmd),)
                                if RERUN_RE.search(cmd) or cmd in run["test_commands"]:
                                    extra += ("rerun",)
                                run["test_commands"].add(cmd)
                            pending[c.get("id")] = (kind, when, run, result_kind(kind, c.get("input")), extra)
            key = msg.get("id") or d.get("requestId") or d.get("uuid")
            usage = msg.get("usage")
            if not usage or key in seen:
                continue
            seen.add(key)
            if d.get("isSidechain"):
                run["side_turns"] += 1
                continue
            cr = usage.get("cache_read_input_tokens", 0) or 0
            cw = usage.get("cache_creation_input_tokens", 0) or 0
            inp = usage.get("input_tokens", 0) or 0
            run["turns"] += 1
            run["cache_read"] += cr
            run["cache_write"] += cw
            run["input"] += inp
            run["output"] += usage.get("output_tokens", 0) or 0
            run["contexts"].append(cr + cw + inp)
    return runs


def k(n):
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.0f}k"


def mins(secs):
    return f"{secs / 60:.0f}m"


def row(r):
    ctx = r["contexts"] or [0]
    wall = (r["end"] - r["start"]).total_seconds() if r["start"] and r["end"] else 0
    tools = r["tool_time"]
    return {
        "date": r["start"].strftime("%Y-%m-%d %H:%M") if r["start"] else "",
        "command": f"/{r['command']} {r['args']}".strip(),
        "turns": r["turns"],
        "cache_read": r["cache_read"],
        "cache_write": r["cache_write"],
        "output": r["output"],
        "context_avg": sum(ctx) // len(ctx),
        "context_max": max(ctx),
        "wall_min": round(wall / 60),
        "tests_min": round(tools.get("tests", 0) / 60),
        "tests_unit_min": round(tools.get("suite:unit", 0) / 60),
        "tests_db_min": round(tools.get("suite:db", 0) / 60),
        "tests_browser_min": round(tools.get("suite:browser", 0) / 60),
        "tests_all_min": round(tools.get("suite:all", 0) / 60 + tools.get("suite:mixed", 0) / 60 + tools.get("suite:other", 0) / 60),
        "tests_rerun_min": round(tools.get("rerun", 0) / 60),
        "static_min": round(tools.get("static", 0) / 60),
        "reads_min": round(tools.get("reads", 0) / 60),
        "git_min": round(tools.get("git", 0) / 60),
        "other_tools_min": round(sum(v for x, v in tools.items() if x not in ("tests", "static", "reads", "git") and not x.startswith("suite:") and x != "rerun") / 60),
        "reads_calls": r["tool_calls"].get("reads", 0),
        "plan_tokens": r["read_tokens"].get("plan", 0),
        "standards_tokens": r["read_tokens"].get("standards", 0),
        "code_tokens": r["read_tokens"].get("code", 0),
        "test_output_tokens": r["read_tokens"].get("test_output", 0),
        "subagent_turns": r["side_turns"],
        "session": r["session"],
    }


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--root", default=os.path.expanduser("~/.claude/projects"))
    p.add_argument("--command", help="only this command, e.g. build-increment")
    p.add_argument("--args", help="only runs whose arguments contain this, e.g. B-SPINE")
    p.add_argument("--since", help="only runs started on or after this date, YYYY-MM-DD")
    p.add_argument("--csv", action="store_true", help="print CSV instead of a table")
    o = p.parse_args()

    rows = []
    seen, seen_tools = set(), set()
    # Oldest file first, so a resumed session's turns stay with the session they were made in.
    for path in sorted(glob.glob(os.path.join(o.root, "*", "*.jsonl")), key=os.path.getmtime):
        for r in runs_in(path, seen, seen_tools):
            if o.command and r["command"] != o.command.lstrip("/"):
                continue
            if o.args and o.args not in r["args"]:
                continue
            if o.since and r["start"] and r["start"].strftime("%Y-%m-%d") < o.since:
                continue
            if r["turns"]:
                rows.append(row(r))
    rows.sort(key=lambda x: x["date"])

    if o.csv:
        w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0].keys()) if rows else ["date"])
        w.writeheader()
        w.writerows(rows)
        return

    head = ["Date", "Command", "Turns", "Cache read", "Cache write", "Output", "Ctx avg", "Ctx max",
            "Wall", "Tests", "Unit", "DB", "Browser", "All", "Rerun", "Static", "Reads", "Git", "Other", "Read calls", "Plan in", "Std in", "Code in", "Test out"]
    body = [[x["date"], x["command"][:44], str(x["turns"]), k(x["cache_read"]), k(x["cache_write"]),
             k(x["output"]), k(x["context_avg"]), k(x["context_max"]), f"{x['wall_min']}m",
             f"{x['tests_min']}m", f"{x['tests_unit_min']}m", f"{x['tests_db_min']}m", f"{x['tests_browser_min']}m",
             f"{x['tests_all_min']}m", f"{x['tests_rerun_min']}m", f"{x['static_min']}m", f"{x['reads_min']}m", f"{x['git_min']}m",
             f"{x['other_tools_min']}m", str(x["reads_calls"]), k(x["plan_tokens"]),
             k(x["standards_tokens"]), k(x["code_tokens"]), k(x["test_output_tokens"])] for x in rows]
    widths = [max(len(c) for c in col) for col in zip(head, *body)] if body else [len(h) for h in head]
    for line in [head] + body:
        print("  ".join(c.ljust(w) if i < 2 else c.rjust(w) for i, (c, w) in enumerate(zip(line, widths))))
    if not rows:
        print("No method command runs found.")


if __name__ == "__main__":
    main()
