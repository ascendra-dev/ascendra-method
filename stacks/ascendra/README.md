# Stack Profile: Ascendra

The standards shared by every project built on the Ascendra stack (METHOD.md section 11). A project names this profile in its `CLAUDE.md`; its own choices and deviations are in its `standards/conventions.md`. A convention proven in a second project is proposed here by a method decision.

## The stack

| Layer | Choice | Its own documentation |
|---|---|---|
| API | NestJS, Drizzle, PostgreSQL | — |
| Web | Next.js with `ascendra-ui` | `../ascendra-ui/docs/ui-reference.md` (components, props), `../ascendra-ui/docs/showcase-reference.md` (patterns, templates), the showcase pages in `../ascendra-ui/app/showcase/` |
| Shared modules | `ascendra-commons`, taken by hand or kept as a copy (build reference, Shared modules) | `../ascendra-commons/` (module catalogue, `MODULE-STANDARD.md`, each module's `README.md`) |
| Language | TypeScript throughout | — |

The library's own documents are read where they live, never copied here.

## The profile

| File | Holds | Read by |
|---|---|---|
| [`build-reference.md`](build-reference.md) | The rules a project builds to: the API's (Rules 1 to 9: errors, 400 and 422, success, lists, methods, query parameters, headers, optimistic concurrency, exports), the web's, shared modules, and validation messages for the plan | `/plan-unit` in full; `/build-increment` by section, through the brief |
| [`ui/usage-rules.md`](ui/usage-rules.md) | How `ascendra-ui` is used, learned in projects (`AUI-NNN`) | `/plan-unit` (a unit with screens), `/build-increment` |
| [`canvas.md`](canvas.md) | Drawing with the real components on a design canvas | Design work; no command yet |
| [`testing-page.md`](testing-page.md) | The local-only manual test page in the web app (METHOD.md §8.5) | Building that page; no command |

## The test runner

Each code repository has one command, `npm run check -- {scope}`, a script in the repository (`scripts/check.ts`, or `scripts/check.mts` run by Node where the repository has no `tsx`), so the build runs a scope in one call and reads a short result (METHOD.md section 8.3, MD-006). The project's `CLAUDE.md` names it in its Test runner table.

| Scope | Runs |
|---|---|
| `static` | Type check, lint, and the boundary check where the repository has one |
| `unit [paths…]` | Vitest's unit project; only the files or folders given, when given |
| `db [paths…]` | Vitest's database project, against the local database; only the paths given, when given |
| `browser [specs…]` | Playwright's local projects; only the specs given, when given. Never run without specs at a checkpoint |
| `all` | Every scope above, every file: an increment's last checkpoint and the close, in the background |
| `--failed` | Added to any scope: reruns only the tests that failed in the last run |

What it prints: one line per suite with its counts (passed, failed, skipped) and time; then, for each failure, the test's name, file and first 15 lines of its error. Nothing else: the full output goes to a gitignored `.check/last.log`, and the failures to `.check/last-failed.json`, which `--failed` reads. It exits non-zero when anything failed.

The runner is built in each code repository on its own branch from the main line, merged by the PO with `--no-ff`.

## What a plan takes from this profile

**Considered for every unit** (added to the method's list in the unit template's A1):

- A large list from the server: `DataTableQuery`, its saved queries and server half
- A small list loaded whole: `DataTable`
- A commons module taken, or a copy changed (build reference, Shared modules)
- Row security on a new or changed table
- An optimistic-concurrency `version` on a record people change (contract Rule 8)
- An idempotency key on a command (contract Rule 7)
