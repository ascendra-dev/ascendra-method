# MD-006: Token economy: one checkpoint per session, increments, smaller checkpoints

| Field | Value |
|---|---|
| Date | 2026-12-06 |
| Decided by | PO |
| Status | Agreed by the PO, 2026-12-06 |

## Why

A chunk took about one to two hours and used most of a session window; two chunks of three or four checkpoints fit in one 5-hour window, and planning a unit took about half of one. The transcripts of the build and plan sessions on the PO's machine give the cost (B-SECURITY was built after MD-005):

| Session | Turns | Cache read | Context per turn, average | Largest context | Output |
|---|---|---|---|---|---|
| `/build-chunk` B-SECURITY.1 | 202 | 63M | 315k | 492k | 176k |
| `/build-chunk` B-SECURITY.2 | 250 | 95M | 381k | 599k | 262k |
| `/build-chunk` B-SECURITY.3 | 161 | 45M | 285k | 420k | 135k |
| `/build-chunk` B-SECURITY.4 | 194 | 55M | 285k | 408k | 122k |
| `/plan-unit` B05 | 120 | 39M | 329k | 529k | 224k |

Measured with `scripts/session-cost.py` (Phase 0). The first count of this table took each transcript line as a turn; Claude Code writes one line per part of a reply (its thinking, its text, each tool call), each repeating the same usage, so turns, cache read and output were counted about 2.2 times. The context per turn was right. Corrected when Phase 0 was applied; the conclusions stand, since every session was counted the same way.

1. **Cost is turns times context.** Every turn sends the whole conversation again. Cache reads are about 80% of a chunk's cost at the API's price ratios, and a larger context also makes each turn slower.
2. **The context never resets within a chunk.** A session starts at about 45k and grows about 2k a turn, to 400k to 600k: checkpoint 3 carries checkpoint 1's reads, code, logs and screenshots on every turn. Of B-SECURITY.1's and .2's growth (about 450k and 550k), tool results were about 150k to 170k (code read 73k to 89k, screenshots about 19k, test output about 10k, the plan and standards 9k to 32k); the rest is the model's own writing.
3. **Turns are spent on small things:** about 100 small reads (`sed`, `grep`, `cat`) a chunk, polling, reruns, and failures already known: `change-access.spec`'s blocked Deactivate (A-113: a reused API on 3001 lacks `DEV_OPEN_CASH_SESSION_FOR`), `audit.spec` (A-94), Find's spinner timing. Each is investigated again at every checkpoint that meets it.
4. **Tests run wider than MD-005 asks.** B05A's and B05B's Built blocks show full `local` browser runs at checkpoints (199, 205, 206, 213 tests); test tools took about 15 to 25 minutes of a chunk session.
5. **Checkpoints are two to three times their size limit.** METHOD.md section 6.3 gives about 600 changed lines, not counting tests and migrations. Measured on the commits (API and web, tests and migrations excluded): B05B.1.1 about 1,900 lines (65 min), B05B.2.1 about 1,330 (130 min), B05A.1.1 about 1,200 (57 min), B05A.2.1 about 1,170 (49 min), against B05A.2.3 about 630 (25 min) and B05A.1.3 about 450 (15 min). Time follows size. `/plan-unit` estimates no size, so nothing checks the limit.
6. **Built blocks run past their limit.** The template allows ten lines; B05B.2.1's is about 4 KB, with 15 "Decided myself" items, read again by every later checkpoint of its chunk.
7. **Rendered design parity adds little.** Screens and artboards are built from the same library parts at their defaults, so the rendered comparison almost always matches; it costs renders, screenshots and turns.
8. **"Chunk" isn't a term the PO wants.** "Part" is taken (METHOD.md section 4, and a plan's Parts A to C); "slice" is in the project's history (DEC-002).

The documents (plan size, legacy stack prose, facts both copied into the plan and read again, decisions read as history) are a smaller cost for the build and the main one for `/plan-unit`; they follow in later phases.

## Decision

### The programme

Four phases, each measured on real work before the next starts. Each later phase is its own method decision, written from what the earlier one showed.

| Phase | Decision | Holds |
|---|---|---|
| 0 | This one | A script measuring each command session; the baseline above |
| 1 | This one | How the build runs: one checkpoint per session, increments, test scope, a test runner, known failures, short Built blocks, parity in source; checkpoint size and an example file in `/plan-unit` |
| 2 | MD-007, later | A script cutting each checkpoint's brief from the plan, so a checkpoint reads one file instead of dozens of parts |
| 3 | MD-008, later | The documents: one build reference for the stack in place of the legacy stack prose, each fact paid once (the plan's A0 only what is the unit's own), the plan template trimmed, decisions read only where newer than the current documents, `/plan-unit` as a skill. Starts with a keep, merge or drop review of each standards and stack file |
| 4 | Per item, later | Only where measured worth it: the reasoning effort, the 45k a session starts with (tools and services a build doesn't use), browser tests in parallel |

Phase 1 is applied before B-SPINE is planned, so B-SPINE is the first unit planned and built under it. B-SPINE has no screens: it is compared per checkpoint and per changed line with B-SECURITY, not with B05's totals; the screen side of Phase 1 is first proved by the next unit with screens. Phase 3 lands before the unit after B-SPINE is planned.

### Phase 0: measuring

1. **`scripts/session-cost.py`** in this repository reads the Claude Code transcripts of a machine (`~/.claude/projects/`), finds each session that ran a method command, and prints per session: the command and its arguments, turns, cache read, cache write, output, the context's average and largest, the wall time, and the time spent in tools, by kind (tests, static checks, reads, git). It reads nothing else and sends nothing anywhere.
2. **The baseline** is the table above, as the script prints it, with B-SECURITY's per-checkpoint times from its Built blocks.

### Phase 1: how the build runs

1. **Increment replaces chunk.** An increment is a capability a named role can use, demonstrated in one sentence: the same thing a chunk was, renamed. Its ID stays (`B03.1`), its branch stays (`b03.1-see-the-staff`). `/build-chunk` becomes `/build-increment`. Frozen plans keep "chunk".

2. **One checkpoint per session.**
   - `/build-increment {CODE} {INCREMENT}` builds the increment's first checkpoint not yet built, records and commits it, then stops: "B03.1.2 built. Clear the session (`/clear`), then run `/build-increment {CODE} B03.1` again." Building on in the same session is no longer offered; `--one` is retired, since every run builds one.
   - The increment's go is given once, at its first checkpoint (Step 4's message, unchanged), and recorded in the plan under the increment's heading: "Go: {date}, {who}". A later checkpoint finds the go there and goes straight to building unless it has its own gap to ask.
   - Everything a later checkpoint needs is on disk: the plan, the earlier Built blocks (or Built entries, in worklog mode) and the commits. Nothing is carried in the conversation.
   - At the increment's last checkpoint the report is assembled from the Built blocks on disk, as Step 10 gives it.

3. **`/build-increment` is a skill**, `.claude/skills/build-increment/`, run only when the PO types it (`disable-model-invocation: true`):
   - `SKILL.md`: Steps 1 to 7, 9 and 10 for a checkpoint;
   - `close.md`: the close (`B{UU}.X`), Step 8's promotion and freeze, read only for the close;
   - `worklog-mode.md`: what changes in worklog mode, read only in worklog mode.
   The other commands stay commands until Phase 3.

4. **Tests by scope.**
   - **A checkpoint:** static checks; the checkpoint's new tests; then, in each repository it touched, the unit's unit and database tests, and only the browser specs of the surfaces it touched. Never a full browser run.
   - **An increment's last checkpoint:** every suite of each repository the increment touched, once, in the background (MD-005, unchanged).
   - **The close:** unchanged.

5. **A test runner per code repository.** One command per repository runs the static checks and the tests a scope names, and prints only the counts and each failure's first lines. The AI reads every failure from one run, fixes them in one pass, and reruns only those that failed. It waits for a background run's notice instead of polling it. The stack profile says what the runner does; the project's `CLAUDE.md` names its command in each repository. Built in the code repositories on their own branches, merged by the PO.

6. **Known failures.** The project's `CLAUDE.md` gains a short "Known failures" table: test, cause, entry or issue. A failure matching a row is reported in one line and not investigated. A row is removed when its fix merges. For ASCENDRA-PAY-004A: A-94 (`audit.spec`) is fixed before B-SPINE's build, since B-SPINE is API only; A-113 and Find's spinner before the next unit with screens.

7. **Built blocks held to ten lines.**
   - "Decided myself": one line per item, at most five; more are summed in one line ("and 4 naming choices") with the details in the commit message.
   - "Differences from the plan": the plan changes only.
   - Tests: counts and where they ran; the failures and their causes only when one stays open.
   The increment's report keeps its shape, and reads its "Decided myself" from the Built blocks.

8. **Design parity in source.**
   - A checkpoint builds each surface from its artboard source and the plan's text, and compares in source: the same library parts at their defaults, the plan's text and states.
   - It renders and takes screenshots only when the PO or a tester reports a difference, or when the checkpoint extracts a shared part.
   - The plan's per-checkpoint line becomes **Artboards:** (the exact titles the surface is built to). The plan's header loses its Design parity row.
   - Manual testing reads the Artboards line where it read the parity line: same titles, same cases.

9. **Smaller checkpoints, from the plan.** `/plan-unit` (still a command) estimates each checkpoint's changed lines, by repository, not counting tests, generated files and migrations, and splits any checkpoint past about 600, by surface or action, never by layer (METHOD.md section 6.3, unchanged). A checkpoint's four lines gain **Size:** (the estimate) and **Follows:** (one existing file the code follows, where one exists: "as `parties`' add payer"). The plan checks: no checkpoint past the limit without a stated reason in the header's Length line.

10. **Units: for later.** A design group that plans past about 8 checkpoints is split into units (as G05 became B05A and B05B), never by changing the design. The units already cut stay as they are.

### Measuring

After Phase 1, `scripts/session-cost.py` is run on B-SPINE's planning session and each of its checkpoint sessions. Phase 1 holds if, against B-SECURITY, the average context per turn and the cache read per checkpoint fall clearly (the expectation is about half), with no loss of quality: tests pass, no checkpoint returned to, and the developer's review finds nothing it would have caught before. The result is recorded in MD-007's Why, or here if Phase 1 is changed instead.

### Notes for the later phases

Settled in the PO's discussion of 2026-12-06, so MD-007 and MD-008 start from them. Each is still decided in its own decision, on Phase 1's evidence.

**Phase 2 (MD-007), the brief:**
- A script cuts the brief by the plan's structure, never its content: the header; Part A without what only reviewers need (A1, A14's why and rejected alternatives, A12's reasons, the Versions and Sources lines); the checkpoint's section; B0; the increment's earlier Built blocks; and the lines its stamps cite (a convention, `PAT-NNN` rows, the contract's "Rule N"). Every plan has this structure whatever its content, so an unusual unit still gets a brief. A section the script can't find falls back to reading the plan as today.
- It doesn't choose the code to read: that stays with the model, guided by the checkpoint's Follows line (Phase 1, decision 9).
- Section headings stay stable and unique in every document, so reading is by section, never by line.

**Phase 3 (MD-008), the documents and `/plan-unit`:**
- **First a review**, file by file, with keep, merge or drop and the reason: `stacks/ascendra/` (README, `api-contract.md`, `ui/usage-rules.md`, `ui/code-style.md`, `validation-messages.md`, `commons.md`) and the project's `standards/` (`conventions.md`, `patterns.md`, `module-shape.md`). The first assessment: `api-contract.md` is the most legacy (it cites framework documents, `system-architecture.md` and `database-standards.md`, and explains general REST practice the model already knows); `ui/usage-rules.md` is mostly kept (the library's own rules, which the model can't know); conventions, module shape and patterns are current but overlap (module names and folders in more than one).
- **One build reference** for the fixed stack (Next.js, NestJS) replaces the legacy prose: how a feature is built here, API (controller, service, rules, repository, migration, tests) and web (page, query, form), where files go, one existing module as the example, and only the rules the model wouldn't follow by default.
- **Each fact paid once:** today the plan's A0 copies conventions and `/build-chunk` Step 3 also reads `conventions.md` in full. The plan's A0 holds only what is the unit's own; the builder reads the build reference.
- **The plan template keeps its structure** (A0 to A14, Part B, Part C), so archived and in-progress plans stay readable; its content is trimmed: A1 one line, the reviewers' reasoning marked so the brief skips it, Built blocks in ten lines.
- **Decisions read as current truth:** recording is unchanged (the log already marks Superseded, History, Revised and names where each decision lives now). `/plan-unit` reads only entries newer than the current documents' last change, or with no target.
- **No change to Requirements or Architecture:** `/build-increment` doesn't read them, and `/plan-unit` reads them by section, which their headings already allow (Requirements' 18 domain areas, Architecture's 12 sections). An Architecture section read for one line is split then. A content review of Requirements is outside this programme.
- **`/plan-unit` becomes a skill**, with its reading list and the template's block library read only where needed. One session still plans one unit.
- **A read-only subagent for `/plan-unit`'s survey of the code** is considered only if Phase 3's measurements still show code reading large. No subagents otherwise.

**Phase 4, each measured first:** the reasoning effort (most of a session's growth is the model's own writing; a lower effort may cost quality, so only on evidence); the 45k a session starts with (Claude Code's instructions, the tool definitions, connected services such as Figma, Gmail, Slack and Supabase, the `CLAUDE.md` files and the memory index: turning off what a build doesn't use); browser tests in parallel (`workers: 1` today; parallel needs a database per worker).

**The measuring script** used for this decision's Why read each session's `message.usage` (cache read, cache write, output), counted tool calls by kind, and timed each tool call from its call to its result. Phase 0 writes it as `scripts/session-cost.py` from this description.

## What changes

| File | Change |
|---|---|
| `METHOD.md` | §4: Chunk becomes **Increment** (`B03.1`); §6.3: the checkpoint's size estimated in the plan; §8.2: the plan names each checkpoint's size and an example file; §8.3: one checkpoint per session, tests by scope, parity in source; §8.5: the Artboards line; §10 and §12: increment, `scripts/`, `.claude/skills/`; §13: `/build-increment`; every other "chunk" becomes "increment"; change log 1.8 |
| `.claude/commands/build-chunk.md` | Removed; replaced by `.claude/skills/build-increment/` (`SKILL.md`, `close.md`, `worklog-mode.md`), with decisions 1 to 8 |
| `.claude/commands/plan-unit.md` | Step 5 items 18 to 20: Size and Follows per checkpoint, the split, the Artboards line; Step 6: the size check; "chunk" becomes "increment" |
| `.claude/commands/sync-worklogs.md` | "chunk" becomes "increment" |
| `projects/TEMPLATE/delivery/units/unit.template.md` | The header without its Design parity row; a checkpoint's Size, Follows and Artboards lines; the increment's Go line; the Built block's ten lines as decision 7 gives them; "chunk" becomes "increment" |
| `projects/TEMPLATE/CLAUDE.template.md` | The test runner's command per repository; the Known failures table |
| `projects/TEMPLATE/STATUS.template.md`, `worklogs/worklog.template.md` | "chunk" becomes "increment" |
| `guides/manual-testing.md` | The Artboards line in place of the parity line; "chunk" becomes "increment" |
| `stacks/ascendra/README.md`, `testing-page.md` | What the test runner does; "chunk" becomes "increment" |
| `scripts/session-cost.py` | New (Phase 0) |
| `decisions/index.md` | MD-006's row |

**In ASCENDRA-PAY-004A** (its own repository and decision, applied with this one): `CLAUDE.md` (the commands' names, the runner's command per repository, Known failures, "increment" in its rules), `delivery/index.md`, `runbooks/developer-start.md` and `runbooks/deploy.md` ("increment"); `standards/conventions.md` and `architecture/commons-changes.md` where they say "chunk". Archived plans and the decision log keep their words.

**In the code repositories,** each on its own branch into `main`, merged by the PO: the test runner, and A-94's fix (the API); A-113's and Find's spinner (the web) before the next unit with screens.

## Alternatives rejected

- **A subagent per checkpoint:** the same fresh context, but a subagent can't ask the PO in the middle of its work, and its work is out of the PO's sight; a new session per checkpoint gives the fresh context without either.
- **Compacting between checkpoints:** a summary loses exact errors and paths; clearing at a committed checkpoint loses nothing, because everything is on disk.
- **YAML or JSON plans:** the format barely changes the tokens (JSON costs more); what is read and carried does.
- **Smaller units or a new design split now:** the designs are done and the units are a sound size; the size problem is the checkpoint's.
- **"Part", "slice", "feature" for the chunk:** "part" and "slice" are taken; "feature" sits too close to Capability.
- **Everything in one decision:** later phases depend on what Phase 1 measures, and Phase 3 rewrites several documents; each is decided on its own evidence.
