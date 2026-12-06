# Build Increment: the close

Read only for `B{UU}.X`. The close runs the final checks, merges the unit's branch and deploys when the PO says so, promotes what the unit settled into the current documents and freezes the plan (METHOD.md section 8.4). It follows `SKILL.md`'s Steps 1, 4 and 10 as they stand; this file replaces Steps 2, 3, 6, 8 and 9. Steps 5 and 7 don't apply: the close builds nothing new.

## Gate check

`SKILL.md`'s gates Writing mode, Plan exists, Plan approved, Units it depends on closed and Clean start (on `b{UU}`), and:

| Check | How | If it fails |
|---|---|---|
| Every checkpoint built | Every checkpoint in B0 is `Built` | > "{IDS} aren't built. Build them first." |
| Every increment accepted | Every increment's "Accepted by the PO" line is filled | > "Increment {IDS} isn't accepted yet. The PO reads its report and runs its acceptance steps on `b{UU}` first." |

On any failure, show the message and wait.

## Read

1. `projects/{CODE}/CLAUDE.md`, as `SKILL.md` Step 3 item 1.
2. The plan in full.
3. `delivery/index.md`.
4. Each document a C2 row targets.

## Verify

The demo as a browser test, the browser tests of every closed unit, the financial checks, through the test runner. A Known failure is reported in one line, not investigated. Then stop:

> "B{UU} passes its demo and the regression of {N} closed units. Every increment's pull request is merged into `b{UU}`. Shall I open the pull request merging `b{UU}` into the main line, and deploy to staging once you've merged it?"

Merge and deploy only as the PO says. The close's manual steps (settings, seeds, provider changes) are listed for the PO in order, each confirmed before the next.

## Promote and freeze

After the PO confirms the deploy:

1. **Apply every C2 row** to its target, in place (METHOD.md section 8.4), each with a row in that document's change log:
   - A business rule clarified, corrected or first settled → `requirements/requirements.md`, with a new `RULE` (or `VAL`) where it had none.
   - An architecture decision, a module, an event, a consistency row → `architecture/architecture.md`.
   - A foundation proved or found wanting → Architecture §2.
   - A convention → `standards/conventions.md`, in the section of the repository it belongs to (a change to a module's shape, in its modules section); a pattern extracted → `standards/patterns.md`, its status `Exists`, "Lives in" its folder and main export. The change logs of these two keep only their latest row.
   - A design change → the screen map, design rules or sample data.
   - Capabilities delivered → `delivery/index.md` coverage rows set to Built.
2. **Findings:** each C3 row aimed at a later unit is checked to be in that unit's plan or the build index.
3. **Known failures:** each row of the project's Known failures table whose fix merged in this unit is removed.
4. **Freeze the plan:** fill Part C's Built block and sign-off; set its Status to `Closed` and its index row to `Closed` with the date. From now on it is frozen: a later correction lives in the current documents.
5. **Decision log:** one `DEC` entry for the close, listing what was promoted where.

If a C2 row turns out wrong or conflicts with a current document, ask the PO before applying it.

## Report

`SKILL.md`'s increment report, headed `UNIT CLOSED: {CODE} B{UU}`, with a `Promoted:` line (N rows, to which documents) in place of Acceptance, and the demo and regression results under Tests. Next: the PO signs off; the next unit is planned or built as the build index says.
