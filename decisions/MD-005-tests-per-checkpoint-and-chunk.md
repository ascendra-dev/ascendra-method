# MD-005: The unit's tests per checkpoint, the full suites once per chunk

| Field | Value |
|---|---|
| Date | 2026-11-28 |
| Decided by | PO |
| Status | Agreed by the PO, 2026-11-28 |

## Why

Building ASCENDRA-PAY-004A's B-SECURITY.2, the AI ran every suite of both repositories after each checkpoint: more than `/build-chunk` asks, and several minutes a checkpoint as the suites grow (the browser tests alone about 4.5 minutes). The command asks less, the checkpoint's tests and the unit's, but nothing between that and the close's regression runs the other units' tests. A break in another unit's tests could go unseen for several chunks, and a flaky test is first met at the close.

## Decision

1. **After each checkpoint, the unit's tests only.** The checkpoint's own tests, then every earlier test of the unit, as `/build-chunk` already says: in each repository the checkpoint touched, the unit, database and browser tests the unit wrote. Other units' tests aren't run at a checkpoint.

2. **At a chunk's last checkpoint, the full suites once, in the background.** Every suite of each repository the chunk touched (unit, database, and every unit's browser tests), started in the background while the AI runs the chunk's acceptance steps and writes the report. A failure is fixed in the code before the report, unless the test fails the same on the commit before the chunk: then it is reported as found, not fixed, and named in the report's "Needs the PO".

3. **The close is unchanged:** the demo, the regression of every closed unit, the financial checks.

## Changes

- `/build-chunk` Step 6: item 2 says which tests a checkpoint runs (decision 1); item 6 adds the full suites in the background, and how a failure is handled (decision 2).
- `/build-chunk` Step 10, the chunk report: the Tests line names the full run.
- No change to METHOD.md's text; a change-log row only.
