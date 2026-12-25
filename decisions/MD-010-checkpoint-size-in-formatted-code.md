# MD-010: A checkpoint's size, counted in formatted code

| Field | Value |
|---|---|
| Date | 2026-12-26 |
| Decided by | PO |
| Status | Agreed by the PO, 2026-12-25 |

## Why

MD-009 sized a checkpoint at about 1,000 changed lines, measured on code no tool formatted. ASCENDRA-PAY-004A's code is now formatted by Prettier at a width of 120 (its DEC-292), which wraps long lines: the same code takes about 20% more of them.

| Repository | Lines before | Lines after | Change |
|---|---|---|---|
| API, `src/` | 51,050 | 61,429 | +20% |
| Web, without its library copy | 53,531 | 63,787 | +19% |

Kept at 1,000, the limit would allow less code per session than MD-009 meant, and every session pays a fixed start.

## Decision

A checkpoint is about **1,200 changed lines** across its repositories. Everything else in MD-009 decision 1 stays: doc comments counted; tests, generated files and migrations not counted; a larger one split by surface or action, never by layer.

It is the same amount of code as before, not a larger checkpoint.

## What changes

| File | Change |
|---|---|
| `METHOD.md` | Section 6.3, the checkpoint's budget; version 1.11 and its change log row |
| `.claude/skills/plan-unit/SKILL.md` | The Size step and its check |
| `.claude/skills/build-increment/SKILL.md` | The stop-and-split line |
| `projects/TEMPLATE/delivery/units/unit.template.md` | The Length row, the Increments guide and the Size guide |
| `decisions/index.md` | This decision's row |

A plan estimated before this decision counted unformatted lines. Its estimates are read about 20% higher, against the new limit, so its checkpoints stay as they are.

## Alternatives rejected

- **Keep 1,000:** checkpoints would shrink by a sixth, for no reason in the code.
- **A limit in tokens:** closer to what a session pays, but a plan can't estimate it and a person can't check it.
