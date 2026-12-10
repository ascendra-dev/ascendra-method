# MD-009: Token economy measured on B06; checkpoint size by the session; test time

| Field | Value |
|---|---|
| Date | 2026-12-10 |
| Decided by | PO |
| Status | Agreed by the PO, 2026-12-10 |

## Why

MD-008 decision 12 made B06 the first unit planned and built with MD-008's documents and the brief, compared with B-SPINE per checkpoint and per changed line, and left the result to this decision. Ali Ehtisham planned and built B06 on his machine; his `scripts/session-cost.py` output (`--args B06 --csv`) is the source for B06. B-SPINE's, B-THEME's and B07's plan session are from the PO's machine. Changed lines are B06's Built blocks' Size lines (15,500 in all) and, for B-SPINE, MD-007's count from its commits; both leave out tests, generated files and migrations.

### The build

| | B-SPINE: 10 checkpoints | B06: 17 checkpoints | Change |
|---|---|---|---|
| Changed lines per checkpoint | 559 | 912 | +63% |
| Cache read per checkpoint | 15.4M | 24.8M | +61% |
| **Cache read per 100 changed lines** | 2.76M | **2.72M** | about the same |
| Weighted cost per 100 changed lines (MD-007's weights) | 0.39M | 0.37M | about the same |
| Context per turn, average | 191k | 238k | +25% |
| Largest context | 305k | 484k | +59% |
| Turns per checkpoint | 82 | 106 | +29% |
| Time in tests per checkpoint | 4.9 min | 14.8 min | ×3 |
| Plan and standards read per session | 16.6k | 12.1k | about −27% |
| Code read per session | 31k | 70k | ×2.3 |

1. **Per line, nothing moved.** Phase 1's gain (MD-007) held; MD-008's documents and the brief added nothing measurable on top. A checkpoint cost more only because it was larger.
2. **The brief: no gain shown, and no fair test.** The plan and standards read fell by about a quarter, but those reads are about 5% of a session, below what B06 can show: it has screens and B-SPINE has none, its checkpoints were 63% larger, and it was built on Windows, where the script counts reads made with Read under code (decision 6). MD-008 decision 10 removes the brief if it shows no gain; this measurement can't tell gain from noise.
3. **MD-008's documents are current and kept.** Conventions match `main`, and there is no second module-shape document to drift. Undoing them would save nothing.

### Checkpoint size

B06's estimates totalled 10,450 changed lines; its checkpoints came to 15,500, 48% over. 16 of 17 went past their estimate in total, and all 17 in at least one repository; 6 went past about 600 lines in a repository. Most Built blocks name doc comments. By size:

| B06 checkpoints | Count | Cache read per checkpoint | Cache read per 100 lines |
|---|---|---|---|
| 750 lines or fewer | 8 | 21.0M | 3.32M |
| Over 1,000 lines | 6 | 32.8M | 2.53M |

4. **A smaller checkpoint costs more per line.** Every session pays a fixed start: its starting context (about 50k), the brief, finding its way in the code, and its tests. Splitting at 600 adds sessions and test runs for the same code.
5. **What size does cost is the window.** The largest context follows size loosely: the three checkpoints over 1,300 lines reached 360k to 484k (B06.4.2, 1,781 lines: 484k); the others ran from about 260k to 360k, with one at 383k (B06.4.3, 738 lines). The PO's sessions fill 50 to 80% of a 400k auto-compact limit per checkpoint. A checkpoint that passes the window compacts, and loses exact errors and paths (MD-006's reason for not compacting).

### Planning

| Plan session | Turns | Cache read | Context per turn | Code read |
|---|---|---|---|---|
| B-SPINE (10 checkpoints) | 60 | 12.4M | 211k | 83k |
| B-THEME (3) | 52 | 8.4M | 165k | 60k |
| B06 (17), Ali | about 163 | about 27.5M | about 215k in its main session | about 160k, plan reads included (decision 6) |
| B07 (10) | 73 | 15.2M | 213k | 93k |

6. **Planning isn't cheaper.** Context per turn is where it was at B-SPINE, and the PO's plan sessions nearly fill the window. Code is the largest read in every plan session, which meets MD-008 decision 11's condition for considering a read-only subagent for the survey of the code.
7. **The script counted a resumed session twice.** B06's plan session was resumed into a second file, which repeats the first 53 turns; the table counts them once, by hand.

### Test time

| Where | What runs |
|---|---|
| A checkpoint | static checks, its new tests, the unit's unit and database tests, the browser tests of the surfaces it touched |
| An increment's last checkpoint | every suite, every unit's browser tests included, once, in the background |
| The close | the demo and every closed unit's browser tests |
| API CI | unit and database tests on every push and every pull request: a push to an open pull request runs them twice |
| Web CI, deploys | lint, type check, build; migrations. No browser tests |

8. **Browser tests are run one at a time.** `workers: 1`: one run starts five servers on one database (the API on 3001 and, with two-step, 3002; Next on 3100 and 3102; a production build on 3101), and `resetSeed` resets the whole database. B06's close ran 316 browser tests in 15 minutes; the suite grows by 20 to 30 a unit. The database tests run one file at a time (`fileParallelism: false`, 82 files) on a fresh database per run.
9. **Every full run happened where the rule puts it.** B06's Built blocks record full runs only at B06.1.5, 2.4, 3.4 and 4.4 and the close; the PO's transcripts show them only at B-SPINE.1.2, 2.6 and 3.2 and B-THEME.1.2 and 2.1. Each is an increment's last checkpoint.
10. **The full runs find what the checkpoint's scope misses.** B-THEME.1.2's found My account broken in `local-real` since B-THEME.1.1; B06.1.5's, three specs of other units broken by B06's changes (`demo-group-01`, `staff.spec`); B-SPINE.1.2's, `demo-b05a`. B06.2.4's, 3.4's and 4.4's found only load timeouts; B06's and B-THEME's closes found nothing. The touched surfaces' tests catch a changed behaviour in the session that changed it, which is cheaper than a later one. Cutting any of these runs costs quality; the time is cut by running the same tests faster.

## Decision

### Size

1. **A checkpoint is sized by the session, not by 600 lines.**
   - `/plan-unit` estimates each checkpoint's changed lines by repository as today, counting doc comments, which B06's estimates left out.
   - A checkpoint is split when its estimate passes **about 1,000 changed lines across its repositories**, by surface or action, never by layer (METHOD.md section 6.3). Past it, the header's Length line says why not.
   - The Built block's Size line stays (MD-008 decision 9): it is the evidence for this limit.

### Tests

2. **Test scope stays as MD-005 and MD-006 set it.** A checkpoint runs its touched surfaces' browser tests, an increment's last checkpoint runs every suite once, the close runs the regression. No run is cut (Why, 9 and 10).

3. **A trial of parallel tests, before any change to the method.** On the web's and the API's own branches, not merged until the next method decision:
   - **Browser tests with 2 workers**, each on its own database copied from a template. First the way that changes no product code: a set of servers per worker. If memory doesn't allow it on both machines, the other way: one set of servers, a database picked per request in development only, never reachable on staging or production.
   - **Database tests with files in parallel**, a database per worker from the template, after a check that no file depends on another's data.
   - **Measured on the PO's Mac and Ali's Windows machine:** the setup time, the full run's time, memory, and any failure that wasn't there with one worker.
   - The workers are raised only while their setup stays small against what they save. The next method decision adopts the trial into the stack profile and the test runner, or drops it.

4. **New rules are tested where they live.** `/plan-unit` names a rule's refusal as an API or database test; a browser test covers a screen's flow and what the screen shows of a rule, not each refusal again. Existing tests stay. This slows the browser suite's growth; it removes nothing.

### The brief and planning

5. **The brief stays wired in, measured on B07's build.** B07's checkpoints are compared with B-SPINE's and B06's per changed line, with the script fixed (decision 6). If B07 shows no gain either, the next method decision takes the brief out of `/build-increment`.

6. **`scripts/session-cost.py` is fixed:**
   - a path is matched with its backslashes turned to slashes, so a Windows transcript's reads count as plan, standards or code as a Mac's do;
   - a turn is counted once by its request's id across all files, so a resumed session's copied turns aren't counted twice;
   - checked on the PO's transcripts with Windows paths put in, and confirmed by one run on Ali's machine.

7. **A trial of a read-only subagent for `/plan-unit`'s survey of the code, at B08's planning.** The skill sends one subagent the questions its survey answers (which modules, files and shapes a unit's blocks follow, and what exists already) and plans from its answer, reading a file itself only where the answer isn't enough. B08's plan session is compared with B06's and B07's. It is kept if the context per turn falls clearly and the plan's review finds nothing the survey missed; otherwise the skill goes back to reading the code itself. `/build-increment` uses no subagent (MD-006).

### Parked

8. **The reasoning effort and the starting context** (MD-006's Phase 4) wait until the size limit and the tests' trial are measured: neither shows in this measurement as the cost that matters most.

### Measured next

| What | Where | Recorded in |
|---|---|---|
| The brief | B07's build (Ali) | The next method decision |
| The subagent | B08's plan session | The next method decision |
| The size limit | B08's build, the first planned under it | The next method decision |
| Parallel tests | The trial, on both machines | The next method decision |

## What changes

| File | Change |
|---|---|
| `METHOD.md` | §6.3: the checkpoint's budget about 1,000 changed lines across its repositories, doc comments counted; change log 1.10 |
| `.claude/skills/plan-unit/SKILL.md` | The Size step and its check: doc comments counted, the split past about 1,000 (decision 1); tests: a rule's refusal at the API (decision 4); the survey through one read-only subagent, marked a trial (decision 7) |
| `projects/TEMPLATE/delivery/units/unit.template.md` | The Length row's, the Increments guide's and the Size guide's 600 become about 1,000 across repositories, doc comments counted |
| `.claude/skills/build-increment/SKILL.md` | Its stop-and-split line: about 1,000 across repositories, in place of 600 |
| `scripts/session-cost.py` | Decision 6 |
| `decisions/index.md` | MD-009's row |

`/build-increment` is otherwise unchanged: the brief, the test scope and the gates stay.

**In ASCENDRA-PAY-004A** (its own decision, applied with this one): STATUS's Next lines (the tests' trial; B07's build measured; B08's planning with the subagent trial). B07's plan, planned before this decision, keeps its checkpoints.

**In the code repositories,** each on its own branch: the parallel tests' trial in the web and the API (decision 3), not merged until the next method decision; the API's CI on pull requests and on pushes to `main` only, so a push to an open pull request runs once (a project change, merged by the PO).

## Not in this decision

- **The Known failures' timing rows** (Find's spinner, `payer-students`, `link-commands`, `shell`, `demo-b05a`): already the project's STATUS Next 2. They cause reruns, and they may show again under parallel runs.
- **Doc comments' length:** most of B06's overruns. Whether the project's conventions shorten them is a project decision.
- **The library's docs and the test output's size** (MD-008): B06 shows neither as a large cost.

## Alternatives rejected

- **Hold checkpoints to 600 lines:** more sessions and test runs for the same code, at a higher cost per line (Why, 4).
- **Drop the size limit:** a checkpoint past the window compacts and loses exact errors and paths.
- **Fewer full browser runs** (only at the close, or only the unit's own specs at an increment's end): they found real breaks at B-THEME.1.2, B06.1.5 and B-SPINE.1.2.
- **Move the touched surfaces' browser tests to the increment's end:** a break is then fixed in a later session, without the context that made it.
- **Remove the brief now:** B06 can't tell its effect from the differences between the units.
- **Adopt parallel tests without a trial:** their setup time and memory on both machines are unknown.
- **A subagent per checkpoint:** rejected in MD-006; unchanged.
