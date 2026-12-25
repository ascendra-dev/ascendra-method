# Method Decisions

One row per decision about the method itself. Each has its own file, `MD-NNN-{slug}.md`.

| ID | Date | Decision | Status |
|---|---|---|---|
| [MD-001](MD-001-extract-the-method.md) | 2026-11-25 | Extract the method proven in ASCENDRA-PAY-004 into its own repository; freeze `ascendra-framework` | Agreed |
| [MD-002](MD-002-lighter-build-and-review.md) | 2026-11-25 | Plans keep length in check; easy gaps decided by the AI; build to the chunk's end; chunk pull requests into the unit's branch; sync shows only decisions; reading trimmed; closed plans not re-read | Agreed |
| [MD-003](MD-003-build-chunk-and-unit-branch.md) | 2026-11-25 | `/build-checkpoint` becomes `/build-chunk`; the builder merges a chunk into the unit's branch, the PO merges the unit into the main line; the hold passes with the chunk when turns are sequential | Agreed |
| [MD-004](MD-004-manual-testing.md) | 2026-11-27 | Manual testing as a separate activity: a registry of test cases built from each plan, rounds, per-person results, issues from triage, a local-only test page; nothing in the method reads it | Agreed |
| [MD-005](MD-005-tests-per-checkpoint-and-chunk.md) | 2026-11-28 | `/build-chunk` runs the unit's tests after each checkpoint and every suite once, in the background, at a chunk's last checkpoint | Agreed |
| [MD-006](MD-006-token-economy-and-increments.md) | 2026-12-06 | Token economy in four measured phases; first: one checkpoint per session, chunk renamed increment, `/build-increment` as a skill, tests by scope with a runner and known failures, Built blocks in ten lines, parity in source, checkpoint size and example file from `/plan-unit` | Agreed |
| [MD-007](MD-007-the-checkpoint-brief.md) | 2026-12-06 | Phase 1 measured on B-SPINE (cache read per checkpoint −46%, context per turn −41%) and kept; `session-cost.py` fixed and reads by kind; the brief kept as `scripts/brief.py`, unused, and joined to Phase 3 in MD-008 | Agreed |
| [MD-008](MD-008-standards-and-the-brief.md) | 2026-12-06 | Token economy Phase 3, with the brief: the stack's rules in one build reference, the project's in one conventions (the module shape merged, a section per repository); patterns and usage rules stay registries; Architecture trimmed once; design rules read by section; the brief wired into `/build-increment`, B06 decides; `/plan-unit` a skill reading only newer decisions | Agreed |
| [MD-009](MD-009-b06-measured-and-test-time.md) | 2026-12-10 | B06 measured: no gain per line beyond Phase 1; a checkpoint sized by the session (about 1,000 changed lines, doc comments counted); test scope kept; trials of parallel tests and of a subagent for `/plan-unit`'s survey; the brief measured on B07; `session-cost.py` fixed for Windows and resumed sessions | Agreed |
| [MD-010](MD-010-checkpoint-size-in-formatted-code.md) | 2026-12-26 | A checkpoint is about 1,200 changed lines, in place of 1,000: the same code takes about 20% more lines once formatted | Agreed |
