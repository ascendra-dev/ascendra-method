# MD-007: Token economy: Phase 1 measured, the brief moves to MD-008

| Field | Value |
|---|---|
| Date | 2026-12-06 |
| Decided by | PO |
| Status | Agreed by the PO, 2026-12-06 |

## Why

### Phase 1 holds (MD-006's measurement)

MD-006 decided this result is recorded here. B-SPINE was the first unit planned and built under Phase 1: one checkpoint per session. It is compared with B-SECURITY, the last unit built before it, per checkpoint and per changed line. Both have about the same amount of code: changed lines are counted without tests and migrations, from each checkpoint's commits in the API and the web.

| Build sessions | B-SECURITY: 9 checkpoints in 4 sessions | B-SPINE: 10 checkpoints in 10 sessions | Change |
|---|---|---|---|
| Changed lines | 5,656 (628 per checkpoint) | 5,588 (559 per checkpoint) | about the same |
| Context per turn, average | 322k | 191k | **−41%** |
| Largest context | 599k | 305k | −49% |
| Cache read | 258.0M | 154.1M | −40% |
| **Cache read per checkpoint** | 28.7M | 15.4M | **−46%** |
| Cache read per 100 changed lines | 4.56M | 2.76M | −40% |
| Turns per checkpoint | 90 | 82 | −9% |
| Output | 695k | 648k | −7% |
| Cache write | 1.77M | 2.36M | +33% |
| Time in tests | 79 min | 49 min | −38% |

Planning: 60 turns, 12.4M cache read, 211k context per turn, against B-SECURITY's 51 turns, 16.4M and 326k. The close: 127 turns, 22.3M and 177k, against 176 turns, 37.8M and 216k.

- **Cost.** Context per turn and cache read per checkpoint fell by close to half, as MD-006 expected. Cache write rose, since each session builds its starting context again (about 53k). At the API's price weights (cache read 0.1, cache write 1.25, output 5 times an input token) a build costs about 30% less.
- **Quality.** All tests passed: the close's regression of every closed unit was green (web 260 of 260; API 248 unit and 434 database tests), and so were the financial checks (DEC-246). No checkpoint was returned to. The developer's review is still open: Ali reviews offline and raises a Finding if he sees something (DEC-246). Until then, this condition is met only in part.
- **Checkpoint size.** It is closer to the limit but not held to it. Four of B-SPINE's ten checkpoints went past about 600 lines: 2.3 (1,013), 1.2 (844), 3.1 (730) and 1.1 (601). B05's ran from 1,200 to 1,900.
- **The script mislabelled the sessions.** `scripts/session-cost.py` named every `/build-increment` session `/plan-unit`, because the skill's own text mentions `/plan-unit` and the script took that mention for a command started from chat. Fixed by decision 2.

### What a checkpoint session reads now

These are the tool results of B-SPINE's ten checkpoint sessions, by kind, as the fixed `session-cost.py` counts them. Each result is counted once, text at four characters a token, an image at about 1,600.

| Read | Per session, average (range) |
|---|---|
| Code | about 34k (14k to 57k) |
| Test output | about 16k (9k to 27k) |
| The plan | about 12.9k (2k to 22k) |
| `standards/` and the stack profile | about 4.8k (1k to 10k) |

The plan and the standards took about ten calls a session, counting git commands on the plan. A first count, made while drafting this decision, took repeated transcript lines twice and gave about 20k for the plan.

### The brief, as Phase 2 planned it, gains little now

`scripts/brief.py` was written as MD-006's notes for Phase 2 describe it, and checked on every checkpoint of the project's frozen plans:

1. **The structure holds.** All 58 checkpoints of B02, B04, B05A, B05B, B-SECURITY and B-SPINE got a brief and none fell back. B03, whose plan predates A0, fell back with "A0" named.
2. **The brief is no smaller than what sessions already read.** Average briefs: B-SPINE 19.1k, B-SECURITY 21.2k, B05B 21.6k, B04 22.7k, B02 24.0k, B05A 25.2k. A B-SPINE session read about 17.7k of plan and standards. The brief's plan part, about 12.9k, matches what sessions chose to read, and `conventions.md` in full (4.6k) matches the standards they read. The brief adds the cited pattern, contract and module-shape lines (about 1.6k).
3. **What is left is the turns.** About seven reading calls a checkpoint become one: about 5 to 8% of a checkpoint's cache read. There is one gain this doesn't measure: each checkpoint sees the binding Part A whole, the same way every time.

The brief carries what the documents hold, and MD-008 rewrites those documents: conventions paid once, a build reference, the plan template's reviewers' reasoning marked. Built into `/build-increment` now, the brief would add a moving part for about 5 to 8%, and be changed again within one decision. After MD-008 it can be cut smaller than today's reads, and measured once on real work.

## Decision

1. **Phase 1 stays as MD-006 applied it.** Its measurement above is the evidence MD-006 asked for. The developer's review is outstanding: a Finding from it that Phase 1 would have prevented reopens this.

2. **`scripts/session-cost.py` is fixed and extended** (applied with this decision):
   - it no longer takes the text a skill loads when it starts (`isMeta`) for a command named in chat;
   - it prints the tokens tool results brought in, by kind: the plan or the brief, standards, code, test output (columns "Plan in", "Std in", "Code in", "Test out");
   - it counts each tool result once, and an image at about 1,600 tokens rather than its encoded size.

3. **`scripts/brief.py` is kept, used by no command.** It prints a checkpoint's brief as MD-006's notes for Phase 2 describe it, with a fallback when a heading is missing. No command, skill or template reads it until MD-008.

4. **Phase 2 joins Phase 3, in MD-008.** MD-008 decides what the brief holds, from its trimmed documents. It wires `brief.py` into `/build-increment`'s reading (Step 3) and writes the heading rule into the unit template. It reruns the offline check: every frozen plan's checkpoints, no fallback but B03's, and the average brief clearly smaller than today's 17.7k. B06 is then the first unit built with both, measured against B-SPINE per checkpoint and per changed line.

5. **For MD-008, from this measurement:**
   - **Checkpoint size:** four of B-SPINE's ten checkpoints went past 600 lines although `/plan-unit` estimated each. The size check in `/plan-unit` (MD-006, decision 9) needs to hold.
   - **Test output** (about 16k a session) is now as large as the plan read. The test runner's output is a candidate for trimming.
   - **Code** (about 34k) remains the largest read. It stays with the model (MD-006), guided by the Follows line.

## What changes

| File | Change |
|---|---|
| `scripts/session-cost.py` | Decision 2 |
| `scripts/brief.py` | New, used by no command (decision 3) |
| `decisions/index.md` | MD-007's row |

The method's own text is unchanged: no command, skill, template or `METHOD.md` section, so no change log row. **In ASCENDRA-PAY-004A:** nothing changes in its documents beyond STATUS's Next line, which names MD-008 next.

## Alternatives rejected

- **Apply the brief now (Phase 2 as planned):** about 5 to 8%, and changed again by MD-008. Kept as a script for MD-008 to wire in.
- **Drop the brief:** the structure check passed and MD-008's trims will make it smaller than today's reads. Keeping a script costs nothing.
- **The planner writes each checkpoint's brief into the plan:** it copies facts that then go stale whenever the plan is corrected in place.
- **A subagent writes the brief:** a session of its own, and an answer that differs from run to run.
