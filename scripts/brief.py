#!/usr/bin/env python3
"""Print one checkpoint's brief, cut from its unit plan (MD-007, MD-008).

Read once by a /build-increment session, in place of the plan's parts and the standards:

    python3 scripts/brief.py ASCENDRA-PAY-004A B06.1.2
    python3 scripts/brief.py ASCENDRA-PAY-004A B-SPINE.2.5 --plan archive/b-spine-money-spine.md

It cuts by the documents' fixed headings, never by their content:
- the plan: the header without its Sources and Versions rows; A0, A2 to A11 and A13 in full; A12
  and A14 without their Why column (A1 left out); B0; the increment's heading with its Go line and
  its earlier checkpoints' Built blocks; the checkpoint's section; C2 and C3;
- the standards it cites by ID: PAT-NNN rows, the build reference's "Rule N", DR-NNN lines;
- the conventions' Everywhere section, and its section for each repository the checkpoint's Size
  line names (API ~N, web ~N); the build reference's section for each, but for the API, whose
  rules come only as cited. A checkpoint with no Size line (a plan before MD-006) takes every
  repository's sections. A "<Repository>: modules" section is never in the brief: the build reads
  it when a checkpoint adds a module.

Each section starts with a marker naming its first line in its file, so a write to the plan reads
only that section. It reads only the plan and the standards; it writes nothing.

If a plan section can't be found it prints which one to stderr and exits 2: the checkpoint then
reads the plan in parts, as before.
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


def read_lines(path):
    return open(path, encoding="utf-8").read().split("\n") if os.path.exists(path) else []


def by_title(lines, level, title):
    return next((x for x in sections(lines, level) if x[0].lower() == title.lower()), None)


def repositories(checkpoint_lines):
    """The repositories the checkpoint's Size line names with a non-zero estimate; None when it has none."""
    size = next((l for l in checkpoint_lines if l.startswith("**Size:**")), None)
    if size is None:
        return None
    return [m.group(1) for m in re.finditer(r"([A-Za-z][\w-]*)\s*~\s*(\d+)", size) if int(m.group(2)) > 0]


def cited(text, checkpoint_lines, project, out):
    """Append the standards: cited PAT rows, Rule N, DR-NNN lines; the sections for the checkpoint's repositories."""
    std = os.path.join(project, "standards")
    sd = stack_dir(project)
    repos = repositories(checkpoint_lines)

    pats = sorted(set(re.findall(r"\bPAT-\d{3}\b", text)))
    if pats:
        lines = read_lines(os.path.join(std, "patterns.md"))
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

    drs = sorted(set(re.findall(r"\bDR-\d{3}\b", text)))
    if drs:
        path = os.path.join(project, "experience", "design-rules.md")
        lines = read_lines(path)
        for d in drs:
            i = next((i for i, l in enumerate(lines) if l.startswith("- **%s**" % d) or l.startswith("| %s |" % d)), None)
            if i is not None:
                out.append(marker(d, "experience/design-rules.md", i))
                out.append(lines[i])

    if sd:
        path = os.path.join(sd, "build-reference.md")
        lines = read_lines(path)
        rel = os.path.relpath(path, METHOD)
        wanted = [r for r in (repos if repos is not None else [s[0] for s in sections(lines, 2) if s[0] not in ("Shared modules", "For the plan")]) if r.lower() != "api"]
        taken = []
        for r in wanted:
            hit = by_title(lines, 2, r)
            if hit:
                taken.append(hit[0].lower())
                out.append(marker("Build reference, " + hit[0], rel, hit[1]))
                out.extend(lines[hit[1]:hit[2]])
        if "api" not in taken:
            for n in sorted(set(int(n) for n in re.findall(r"\bRule (\d+)\b", text))):
                hit = next((x for x in sections(lines, 3) if re.match(r"Rule %d\b" % n, x[0])), None)
                if hit:
                    out.append(marker("Rule %d" % n, rel, hit[1]))
                    out.extend(lines[hit[1]:hit[2]])

    lines = read_lines(os.path.join(std, "conventions.md"))
    if lines:
        h2 = [x[0] for x in sections(lines, 2) if x[0] != "Change log"]
        wanted = ["Everywhere"]
        repo_names = repos if repos is not None else [t for t in h2 if t != "Everywhere" and ":" not in t]
        for r in repo_names:
            wanted.append(r)
        for t in wanted:
            hit = by_title(lines, 2, t)
            if hit:
                out.append(marker("Conventions, " + hit[0], "standards/conventions.md", hit[1]))
                out.extend(lines[hit[1]:hit[2]])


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

    cited("\n".join(out), lines[ck[1]:ck[2]], project, out)
    return "\n".join(out).strip() + "\n"


def main():
    p = argparse.ArgumentParser(description="Print one checkpoint's brief, cut from its unit plan (MD-007, MD-008).")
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
