#!/usr/bin/env python3
"""Print one checkpoint's brief, cut from its unit plan (MD-007).

Not read by any command yet: MD-008 decides what the brief holds and wires it into
/build-increment. Until then it is run by hand, to check the plans' structure.

Meant to be read once by a checkpoint session, in place of the plan's parts and the standards:

    python3 scripts/brief.py ASCENDRA-PAY-004A B-SPINE.2.5
    python3 scripts/brief.py ASCENDRA-PAY-004A B-SPINE.2.5 --plan archive/b-spine-money-spine.md

It cuts by the plan's fixed headings, never by its content: the header without its Sources and
Versions rows; A0, A2 to A11 and A13 in full; A12 and A14 without their Why column (A1 left out);
B0; the increment's heading with its Go line and its earlier checkpoints' Built blocks; the
checkpoint's section; C2 and C3; the standards the brief cites by name (PAT-NNN rows, the stack
profile's api-contract "Rule N", "module-shape §N"); and standards/conventions.md in full.

Each section starts with a marker naming its first line in its file, so a write to the plan reads
only that section. It reads only the plan and the standards; it writes nothing.

If a section can't be found it prints which one to stderr and exits 2: the checkpoint then reads
the plan in parts, as before MD-007.
"""

import argparse
import glob
import os
import re
import sys

METHOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIRED_A = ["A0", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A9", "A10", "A11", "A12", "A13", "A14"]
NO_WHY = {"A12", "A14"}
DROP_HEADER_ROWS = re.compile(r"^\|\s*(Sources|Versions)\s*\|")


class Missing(Exception):
    pass


def sections(lines, level):
    """Every heading of exactly this level: (title, start, end), lines [start, end)."""
    mark = "#" * level + " "
    heads = [i for i, l in enumerate(lines) if l.startswith(mark)]
    out = []
    for n, i in enumerate(heads):
        end = len(lines)
        for j in range(i + 1, len(lines)):
            if re.match(r"#{1,%d} " % level, lines[j]):
                end = j
                break
        out.append((lines[i][len(mark):].strip(), i, end))
    return out


def find(secs, prefix, name):
    hits = [s for s in secs if s[0] == prefix or s[0].startswith(prefix + " ")]
    if len(hits) != 1:
        raise Missing(name if not hits else name + " (more than once)")
    return hits[0]


def split_row(row):
    return re.split(r"(?<!\\)\|", row.strip())[1:-1]


def drop_why(body):
    """Drop the Why column from each table in the body; a row that doesn't split cleanly stays whole."""
    out, why, width = [], None, None
    for l in body:
        if l.startswith("|"):
            cells = split_row(l)
            if why is None and width is None:
                names = [c.strip() for c in cells]
                width = len(cells)
                why = names.index("Why") if "Why" in names else -1
            if why >= 0 and len(cells) == width:
                cells = cells[:why] + cells[why + 1:]
                l = "|" + "|".join(cells) + "|"
            out.append(l)
        else:
            why = width = None
            out.append(l)
    return out


def marker(title, path, line):
    return "\n── %s (%s line %d) ──\n" % (title, path, line + 1)


def plan_for(project, checkpoint):
    head = "### %s " % checkpoint
    found = []
    for path in sorted(glob.glob(os.path.join(project, "delivery", "units", "*.md"))):
        with open(path, encoding="utf-8") as f:
            if any(l.startswith(head) for l in f):
                found.append(path)
    if len(found) != 1:
        raise Missing("the plan holding %s in delivery/units/%s" % (checkpoint, " (more than one)" if found else ""))
    return found[0]


def stack_dir(project):
    with open(os.path.join(project, "CLAUDE.md"), encoding="utf-8") as f:
        m = re.search(r"Stack profile\s*\|\s*`?(stacks/[\w-]+)/?`?", f.read())
    return os.path.join(METHOD, m.group(1)) if m else None


def cited(text, project, out):
    """Append the standards the brief names: PAT rows, contract rules, module-shape sections."""
    std = os.path.join(project, "standards")
    pats = sorted(set(re.findall(r"\bPAT-\d{3}\b", text)))
    if pats:
        path = os.path.join(std, "patterns.md")
        lines = open(path, encoding="utf-8").read().split("\n") if os.path.exists(path) else []
        head = next((i for i, l in enumerate(lines) if l.startswith("| ID ") or l.startswith("| # ")), None)
        if head is not None:
            out.append(marker("Patterns' columns", "standards/patterns.md", head))
            out.extend(lines[head:head + 2])
        for p in pats:
            i = next((i for i, l in enumerate(lines) if l.startswith("| %s |" % p)), None)
            if i is None:
                out.append(marker(p, "standards/patterns.md", 0).replace(" line 1", ": not found"))
                continue
            out.append(marker(p, "standards/patterns.md", i))
            out.append(lines[i])
    rules = sorted(set(int(n) for n in re.findall(r"\bRule (\d+)\b", text)))
    sd = stack_dir(project)
    if rules and sd:
        path = os.path.join(sd, "api-contract.md")
        lines = open(path, encoding="utf-8").read().split("\n") if os.path.exists(path) else []
        secs = sections(lines, 2)
        rel = os.path.relpath(path, METHOD)
        for n in rules:
            hit = next((s for s in secs if re.match(r"Rule %d\b" % n, s[0])), None)
            if hit:
                out.append(marker("Rule %d" % n, rel, hit[1]))
                out.extend(lines[hit[1]:hit[2]])
    shapes = sorted(set(int(n) for n in re.findall(r"module-shape §(\d+)", text)))
    if shapes:
        path = os.path.join(std, "module-shape.md")
        lines = open(path, encoding="utf-8").read().split("\n") if os.path.exists(path) else []
        secs = sections(lines, 2)
        for n in shapes:
            hit = next((s for s in secs if s[0].startswith("%d. " % n)), None)
            if hit:
                out.append(marker("module-shape §%d" % n, "standards/module-shape.md", hit[1]))
                out.extend(lines[hit[1]:hit[2]])
    path = os.path.join(std, "conventions.md")
    if os.path.exists(path):
        lines = open(path, encoding="utf-8").read().split("\n")
        out.append(marker("Conventions, in full", "standards/conventions.md", 0))
        out.extend(lines)


def brief(project, checkpoint, plan):
    lines = open(plan, encoding="utf-8").read().split("\n")
    rel = os.path.relpath(plan, project)
    increment = checkpoint.rsplit(".", 1)[0]
    h2 = sections(lines, 2)
    h3 = sections(lines, 3)
    out = []

    a0 = find(h2, "A0.", "A0")
    out.append(marker("Header", rel, 0))
    out.extend(l for l in lines[:a0[1]] if not DROP_HEADER_ROWS.match(l))

    for a in REQUIRED_A:
        title, s, e = find(h2, a + ".", a)
        body = lines[s:e]
        out.append(marker(title, rel, s))
        out.extend(drop_why(body) if a in NO_WHY else body)

    title, s, e = find(h2, "B0.", "B0")
    out.append(marker(title, rel, s))
    out.extend(lines[s:e])

    title, s, e = find(h2, increment, "the increment's heading (## %s)" % increment)
    first = next((i for i in range(s, e) if lines[i].startswith("### ")), e)
    out.append(marker(title, rel, s))
    out.extend(lines[s:first])

    ck = find(h3, checkpoint, "the checkpoint's section (### %s)" % checkpoint)
    for t, cs, ce in h3:
        if cs < s or cs >= ck[1]:
            continue
        b = next((i for i in range(cs, ce) if lines[i].startswith("**Built**")), None)
        if b is None:
            continue
        end = next((i for i in range(b + 1, ce) if lines[i].startswith("**Status:**")), ce)
        out.append(marker("Built: " + t, rel, b))
        out.extend(lines[b:end])

    out.append(marker(ck[0], rel, ck[1]))
    out.extend(lines[ck[1]:ck[2]])

    for c in ("C2", "C3"):
        title, s, e = find(h2, c + ".", c)
        out.append(marker(title, rel, s))
        out.extend(lines[s:e])

    cited("\n".join(out), project, out)
    return "\n".join(out).strip() + "\n"


def main():
    p = argparse.ArgumentParser(description="Print one checkpoint's brief, cut from its unit plan (MD-007).")
    p.add_argument("code", help="the project's folder under projects/")
    p.add_argument("checkpoint", help="the checkpoint's ID, e.g. B03.1.2")
    p.add_argument("--plan", help="the plan's path, relative to the project (default: found in delivery/units/)")
    a = p.parse_args()
    project = os.path.join(METHOD, "projects", a.code)
    try:
        plan = os.path.join(project, a.plan) if a.plan else plan_for(project, a.checkpoint)
        sys.stdout.write(brief(project, a.checkpoint, plan))
    except Missing as e:
        sys.stderr.write("brief: not found: %s. Read the plan in parts instead.\n" % e)
        sys.exit(2)


if __name__ == "__main__":
    main()
