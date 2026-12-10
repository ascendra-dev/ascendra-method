---
name: build-increment
description: Builds the next checkpoint of an increment of an approved unit plan, verified, recorded and committed, then stops; or the unit's close. One checkpoint per session.
argument-hint: "{CODE} {INCREMENT, e.g. B03.1, or B03.X for the close} [--check-tests]"
disable-model-invocation: true
---

# Build Increment

Builds the next checkpoint of one increment of an approved unit plan: verifies it, records it and commits it, then stops (METHOD.md section 8.3, MD-006). One checkpoint per session: the PO clears the session and runs the command again for the next. Everything a later checkpoint needs is on disk (the plan, the earlier Built blocks, the commits); nothing is carried in the conversation. A checkpoint is one behaviour a reviewer can see work, from the surface down to the database, with its own tests: small enough for the developer to review as one commit, and an increment small enough to review as one pull request.

It runs in the plan's order, after `/plan-unit` has written the plan and the PO and the developer have approved it. It reads the plan and the code, not the wider documents: the plan already carries every fact and decision. A gap with one clear answer in the conventions, patterns or code it decides itself and lists; a gap that changes the design, scope, Requirements, Architecture, money or security behaviour, or needs a dependency, a secret or a product answer, it asks. It produces code on the increment's branch, one commit per checkpoint with its Built block. It never pushes or merges.

- **The close** (`B{UU}.X`): read [`close.md`](close.md) and follow it in place of Steps 2 to 10 below; it says which of them still apply.
- **Worklog mode** (the project's `CLAUDE.md` has a Worklog mode section): read [`worklog-mode.md`](worklog-mode.md) after Step 1; it says what changes at each step. Read neither file otherwise.

A plan written before MD-006 says "chunk" for an increment and "Design parity" for the Artboards line; it is built the same way.

---

## Arguments received

`$ARGUMENTS`

---

## Step 1: Parse arguments

Required: a project code and an increment ID. Optional: `--check-tests`.

- **Project code:** the folder under `projects/`.
- **Increment ID:** from the unit's plan (`B03.2`). The command builds its first checkpoint not yet built. A checkpoint ID (`B03.2.3`) names one checkpoint, to rebuild it. `B03.X` is the close.
- **`--check-tests`:** after the tests pass, break the code on purpose to prove they can fail (Step 7). Always done for a checkpoint with a money command, given or not.

If anything is missing, ask for all of it in one message:

> "To build I need:
> 1. **Project code:** the folder under `projects/`
> 2. **Increment ID:** from the unit's plan (e.g. `B03.2`, or `B03.X` for the close); `delivery/index.md` lists the plans"

Wait for the PO's response.

---

## Step 2: Gate check

| Check | How | If it fails |
|---|---|---|
| Writing mode | **Direct:** the project's `CLAUDE.md` has no Worklog mode section. Otherwise `worklog-mode.md` decides | — |
| Plan exists | `delivery/units/b{UU}-*.md` exists | > "There's no plan for B{UU} in `delivery/units/`. Run `/plan-unit {CODE} {UU}` first." |
| Plan approved | Its Status is `Approved` or `In progress` | > "B{UU}'s plan is still {STATUS}. The PO and the developer approve it first." |
| Increment exists | The ID is an increment row in the plan's B0 (or a checkpoint row, for a rebuild) | > "{ID} isn't in B{UU}'s plan." |
| Something to build | The increment has a checkpoint whose Status is `Planned`; for a named checkpoint, its Status is `Planned` | > "Every checkpoint of {ID} is built. Its report is in the Built blocks; next is the PO's acceptance, then `/build-increment {CODE} {NEXT}`." For a named built checkpoint: > "{ID} is already Built. Rebuilding it replaces its Built block. Rebuild it?" |
| Earlier checkpoints built | Every checkpoint above it in B0 is `Built` | > "{ID} comes after {IDS}, which aren't built. Build them first, or tell me to continue anyway." |
| Earlier increment merged | For an increment's first checkpoint: the previous increment is merged into the unit's branch | > "Increment {PREVIOUS} isn't merged into `b{UU}` yet, so this increment wouldn't start from it. Continue anyway?" |
| Units it depends on closed | Every unit in the plan's Depends on is `Closed` in `delivery/index.md` | > "B{UU} depends on {UNITS}, which aren't closed. Continue anyway?" |
| Clean start | Each code repository the checkpoint touches is on the increment's branch (or the unit's branch, for an increment's first checkpoint) with no uncommitted changes | > "{REPO} has uncommitted changes on {BRANCH}. The previous checkpoint's commit comes first, so this one stands on its own." |
| Plan still matches the code | Commits since the plan's Code base commit, other than this unit's own, change no module, table, endpoint or shared part Part A names | > "Since the plan was reconciled, {COMMITS} changed {WHAT}, which the plan relies on in {SECTIONS}. My recommendation: [the plan change / no change, because …]. Go on?" |

On any failure, show the message and wait.

---

## Step 3: Read

Record the start time now; it goes in the Built block. Read, in this order, and nothing a step below doesn't name:

1. `projects/{CODE}/CLAUDE.md`: project rules, its stack profile, its row for `/build-increment`, the test runner's command in each code repository, and the Known failures table.
2. **The brief:** `python3 scripts/brief.py {CODE} {ID}`, read once (MD-008). It prints the plan's parts (the header, Part A without A1 and the Why columns, the checkpoint's section, the increment's Go line, B0, the earlier Built blocks of the increment, C2 and C3) and the standards they cite: the patterns' rows, the contract rules, the design rules; with the conventions' Everywhere section and their section, and the build reference's, for each repository the checkpoint's Size line names. **The checkpoint's blocks are binding, and so is Part A.** If it ends with "not found", read those same parts of the plan and those standards one by one instead, and say so in the Built block.
3. **When the checkpoint adds a module:** the conventions' modules section for its repository (`API: modules`).
4. **When the checkpoint copies or changes a shared module:** the log of changes to copied code that Architecture §2 names, so no changed copy is copied again, and the build reference's Shared modules section.
5. **For a checkpoint with screens:** each artboard its Artboards line names, from its source, found by its exact title as the design runbook (`runbooks/design.md`) says; the stack profile's `ui/usage-rules.md`; the UI library's generated docs only to find a component, its props in the project's copy of the library, and its showcase only to find a specific pattern.
6. **The code it builds on:** the file its Follows line names, first; the files the earlier Built blocks list; the modules and screens it changes.

Don't read the sources, Requirements, the Charter, the screen map or the decision log. The plan carries what they decided; anything the build needs that isn't in the plan is a plan gap (Step 4).

---

## Step 4: Check before building

Work out three things for the checkpoint:

1. **Needs first:** what it relies on (earlier code, a running database, the seed, a provider account), and whether each is met. Check it yourself where you can; mark it "PO to confirm" where you can't.
2. **Needed from the PO:** secrets, accounts or a choice, each with exactly where it goes and what it looks like.
3. **Plan gaps:** anything the blocks and Part A don't state, anything wrong against the code, anything that would take the checkpoint past its Size or change its scope. Sort each one:
   - **Asked:** it changes the design, the scope, Requirements, Architecture, money or security behaviour, or needs a dependency, a secret or a product answer; or more than one answer is reasonable. Give the plan change you recommend.
   - **Decided myself:** everything else with one clear answer in the conventions, the patterns, the plan's own decisions or the existing code. Decide it, follow it, and list it with its one-line reason; it goes in the Built block.

**At an increment's first checkpoint** (its heading has no Go line), show all three in one message and wait for the PO's go, which covers the whole increment:

> "Before building increment {INCREMENT} ({N} checkpoints), starting with {ID} ({goal}):
>
> **Needs first:** [each: met / not met / PO to confirm]
> **Needed from you:** [each and where it goes, or 'nothing']
> **Asked:** [each with the change I recommend, or 'nothing']
> **Decided myself:** [each with its reason, or 'nothing']
>
> Shall I build the increment?"

On the go, write it under the increment's heading in the plan: `**Go:** {date}, {who}`.

**At a later checkpoint** (the Go line is there), go straight on to Step 5 when nothing is asked, nothing is needed from the PO and every need is met; the decided gaps are listed in its Built block. Otherwise stop and ask as above, for this checkpoint only.

Ask in plain chat, never through a selection widget; a choice that needs its own answer is asked on its own, with a recommendation. Write no code for an asked gap until the PO answers.

**A plan change**, agreed or decided, is made in the plan itself (METHOD.md section 8.2): the block corrected in place, a choice added or changed in A14 with its why, a design difference added to A12, and one line in the header's Versions naming them. A change that also alters a current document (Requirements, the design, Architecture) is always asked; it gets a C2 row, or, if it can't wait for the close, a `DEC` entry and the document changed now.

**Secrets** go in a gitignored `.env` in the code repository, never in chat if avoidable, never in a committed file. Give the PO the keys to add, blank. When the PO says it's ready, check each key is set and isn't a placeholder, without printing any value.

---

## Step 5: Build

**Branches:** the unit's branch, `b{UU}` (`b03`), created from the main line at the unit's first checkpoint, in each repository the unit touches; and one per increment, `b{UU}.{n}-{slug}` (`b03.1-see-the-staff`), created at the increment's first checkpoint from the unit's branch. An increment's pull request targets the unit's branch; the unit's branch merges into the main line at the close. Code from any other unmerged branch is used only where the plan's A13 lists it.

Build what the checkpoint's blocks say, and nothing more.

- **The plan's words are the specification:** text, IDs, rule codes, messages, types and query keys exactly as written.
- **Follows:** the code takes the shape of the file the checkpoint's Follows line names, where the blocks don't say otherwise.
- **IDs in code:** each surface's root carries its surface ID as its test ID; a client function is named after its action, a query key after its query ID; each rule's refusal uses its code; tests are named as the plan names them.
- **Folders:** every file in the folder of the module that owns it, by the plan's module block, shaped as the conventions' modules section says. A new module is registered in the project's boundary check with its role, layer, table prefixes and the group it leads.
- **Effects** travel as A9 and the conventions say: no module calls audit or notification directly; what must commit with the change happens inside the transaction; what follows it is sent after the commit.
- **This checkpoint only.** Code for a later checkpoint isn't written now, even when it's obvious. If this one can't work without it, stop and ask.
- **Stay within Part A:** modules, calls between them, tables and patterns as Part A decides. If the checkpoint can't be built that way, stop and propose the plan change.
- **Shared modules:** take a module only as the build reference's Shared modules section and Architecture §2 say, only the parts named. A change to a copy is the smallest that works, logged in the log of changes to copied code that Architecture §2 names. Never copy again a module the log lists.
- **Screens:** build each surface from the artboard source its Artboards line names and the plan's text: its composition, text and states, with the real API in place of sample data. A library part used in the artboard is used here, whole, at its defaults. A part the plan extracts is built once, where A11 says. A link to a screen not built yet is left out. A deferred part shows exactly what A2 says. Errors show as A0 and the response tables say.
- **Seed:** A10's records for this checkpoint, through the modules' contracts, never by inserting rows.
- **Small choices** the plan doesn't state and no reviewer would question (a private helper's name, a file split) are yours; they go in the commit message, not the Built block. A gap found while building is sorted as Step 4 says: decided and listed, or asked before going on.
- **Size:** if the change grows well past the checkpoint's Size line, or past about 1,000 changed lines across its repositories (MD-009), stop and propose a split.
- **Terms:** use the domain's terms in names, as the plan does.

---

## Step 6: Verify

Every gate runs, in this order. A failed gate is fixed in the code, not the test, before the next runs. Change a test only when the test is wrong, and say so in the Built block.

**How tests run.** Through the test runner the project's `CLAUDE.md` names for each code repository, with the scope below; it prints the counts and each failure's first lines. Read every failure from one run, fix them in one pass, then rerun only those that failed; run the scope again in full only once they pass. A failure that matches a row of the project's Known failures table is reported in one line with its row, not investigated. A background run is waited for by its notice, never polled.

1. **Static:** type check, lint, and the boundary check, in each repository touched.
2. **Tests, this checkpoint's scope:** every test the checkpoint names, against the real thing (the real database as the app's own role, not a mock) unless the plan says otherwise; at least one fails without this change: confirm it. Then, in each repository the checkpoint touched, the unit's unit and database tests, and the browser tests of the surfaces the checkpoint touched. Never a full browser run, and never other units' tests, at a checkpoint (MD-005, MD-006).
3. **Financial checks:** for a money command, every check its block lists.
4. **Design parity, in source (screens):** for each surface, compare the built code with its artboard source: the same library parts, at their defaults; the plan's text, exactly; every state the Artboards line names. Fix what differs; a difference you keep goes in the Built block with its reason, and must be in A12 or proposed for it. Render and take screenshots only when the PO or a tester has reported a difference on this surface, or when the checkpoint extracts a shared part: then render the artboard and the built surface at the same size, with the plan's seed and clock, and compare both.
5. **Developer's check:** run its steps yourself where you can and record the result. The developer runs them again with the commit.
6. **An increment's last checkpoint:** start every suite of each repository the increment touched (unit, database, and every unit's browser tests) through the test runner, once, in the background; meanwhile run the increment's acceptance steps on the running product and record the result (MD-005). A failure in the full run is fixed in the code before the report, unless it is a Known failure, or the test fails the same on the commit before the increment: then it is reported as found, not fixed, under "Needs the PO". List the commits the increment's pull request into `b{UU}` will hold.

If a gate can't pass without breaking something the plan made binding, stop:

> "{GATE} can't pass without [what would break]. My recommendation: [option]. How do you want to handle it?"

---

## Step 7: Check the tests can fail

For a checkpoint with a money command, and any run with `--check-tests`; otherwise skip it, and the Built block says "Tests not checked by breaking the code."

For each break the money command block lists, or each rule the checkpoint enforces (at most three):

1. Back up the file, then break the rule in the code.
2. Run the tests with a short timeout; record which failed.
3. Restore the file from the backup and confirm it matches byte for byte.

Every break must make at least one test fail. If one doesn't, a test is missing: add it and say so. After the last break, run the checkpoint's scope again and confirm everything passes.

---

## Step 8: The close

For `B{UU}.X` only, in [`close.md`](close.md).

---

## Step 9: Record

Record the end time. In the plan:

1. under the checkpoint, its Built block, at most ten lines, as the template gives:
   - the result in one sentence, with the date and time taken;
   - **Size:** the changed lines by repository, counted as the estimate is (no tests, generated files or migrations), beside the estimate;
   - files, by area;
   - **Decided myself:** one line per item with its reason, at most five; more are summed in one line ("and 4 naming choices"), with their details in the commit message; or "none";
   - **Differences from the plan:** only the plan changes (a block corrected, an A14 or A12 entry), or "none";
   - **Tests:** counts and where they ran; parity in source; breaks caught if Step 7 ran; a failure and its cause only when it stays open;
   - the commit per repository;
2. the checkpoint's Status `Built`, in its section and in B0; the plan's Status `In progress` if it was `Approved`;
3. new findings appended to C3, new promotions to C2;
4. the unit's row in `delivery/index.md`: checkpoints built.

**Commit the checkpoint** on the increment's branch in each repository it touched, one commit with its message, after every gate passed: the PO's go for the increment is the instruction. The commit message holds the small choices and any "Decided myself" details the Built block summed. Never push. The project's documents (the plan, the build index) are committed only when the PO asks.

Then stop. Building on in the same session isn't offered.

---

## Step 10: Report

**After a checkpoint that isn't the increment's last:**

> "{ID} built: {goal}. {N} tests pass; decided myself: {N}; commit {SHA}. Clear the session (`/clear`), then run `/build-increment {CODE} {INCREMENT}` again for {NEXT_ID}."

**After the increment's last checkpoint**, the report, assembled from the increment's Built blocks on disk, not from memory:

```
INCREMENT BUILT: {CODE} {INCREMENT}
─────────────────────────────────────────
Goal:           {what a reviewer can now see working}
Checkpoints:    {IDs}, each one commit on {repo} b{UU}.{n}-{slug} (not pushed)
Tests:          each checkpoint's scope passed; each new test fails without it;
                the full suites, once: {N} passed / {failures: known, or
                failing before the increment too}
Parity:         {in source: no differences / N kept, listed / no screens}
Tests checked:  {yes, N breaks caught / no}
Decided myself: {every item, by checkpoint, from the Built blocks / none}
Plan changes:   {asked and agreed, decided, or none}
Acceptance:     {the increment's steps, run: result}
Time taken:     {minutes, summed from the Built blocks}
Changed:        the plan, delivery/index.md (not committed)
Needs the PO:   {anything left open, or none}
─────────────────────────────────────────
Next: the builder pushes the increment's branch, opens its pull request
into b{UU} and merges it once CI passes. The PO accepts the increment when
it suits: reads "Decided myself" and the differences, runs the acceptance
steps on b{UU}, and fills the increment's "Accepted by the PO" line;
anything found is a fix branch into b{UU}. Then clear the session and run
/build-increment {CODE} {NEXT_INCREMENT}
```

**When stopped** before the checkpoint is built (a question, a failure): say what is open and what the next run resumes from.
