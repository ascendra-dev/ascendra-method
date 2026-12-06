# Build Increment: worklog mode

Read only when the project's `CLAUDE.md` has a Worklog mode section (METHOD.md section 10). The code is built the same either way; what changes is where the record goes. Each step below adds to or replaces the step of the same number in `SKILL.md` (or the section of `close.md`).

## Step 2: Writing mode

`git config user.name` is one of the project's people in its Worklog mode section, and `worklogs/hold.md` names who holds the hold.

- **Direct:** the hold is yours. Record in the plan, as `SKILL.md` says.
- **Worklog:** otherwise. Record in your own worklog, as Step 9 below says.

| Check | If it fails |
|---|---|
| Your git user is one of the project's people | > "Your git user, {NAME}, isn't one of `{CODE}`'s people in worklog mode, so I don't know whose worklog to write." |
| For the close: the hold is yours, because promotion changes several current documents | > "The close promotes into Requirements, Architecture, Standards and Experience, so it needs the hold. Take it first (`worklogs/hold.md`)." |

Plan approved, Something to build and Earlier checkpoints built also count every worklog's unapplied Status and Built entries on this plan.

## Step 3: Read

After the brief: every worklog's unapplied entries on this plan (Built, Status, Change, Finding). With the plan, they are its current state: an earlier Built block may still be an entry, the increment's Go may be in a Status entry, and a Change entry may already correct a block this checkpoint uses. Where an entry in another person's worklog disagrees with the plan, say so in Step 4.

## Step 4: The go and plan changes

- **In worklog mode** the go is a **Status** entry in your worklog ("Go: {date}, {who}", Refs the increment); a later checkpoint finds it there.
- **A plan change** is a **Change** entry in your worklog (an asked one with the PO's agreement in its body), written before building, and the build follows it. One that alters another person's current work is marked Urgent.

## Step 9: Record

The same content as entries in your own worklog, in the shape of `projects/TEMPLATE/worklogs/worklog.template.md`, each with the plan's version and the project commit you read as "Based on":

- a **Built** entry with the Built block exactly as it would go into the plan ("Planned → Built", and "Approved → In progress" if so);
- a **Finding** entry per C3 addition;
- a **Change** entry per C2 addition.

Leave the build index to the sync. Never edit the plan, the build index or the decision log in worklog mode. Commit the worklog with the checkpoint's code, so the other person sees its Built entry once the branch is pushed.

## Step 10: Report

The increment's report is assembled from your Built entries. Its Changed line reads: entries {IDs} in `worklogs/{name}.md`.
