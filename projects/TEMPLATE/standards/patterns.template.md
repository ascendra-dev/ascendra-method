# Patterns: [Project code]

> **Guide.** Living (METHOD.md section 6). Settled, reusable recipes, so a plan reuses one by ID (`PAT-007`) instead of designing it again. A pattern is extracted the second time the design shows it, by the unit that builds it first; that unit's close moves it to **Exists**.
>
> **Lives in** is the path only, exact to the folder (and its main export), once the pattern exists; what was built when, and why, stays in the decision that names it.
>
> A pattern says how something is **built**. How it looks and behaves is a design rule (`DR`), which the pattern names. Things that look like patterns but aren't (one-offs, library parts used as they are) go in the last section, so they aren't proposed again.

| Field | Value |
|---|---|
| Version | [1.0] |

## Patterns

| ID | Pattern | Kind | Status | Solves | Recipe | Lives in | Design rule | Used by |
|---|---|---|---|---|---|---|---|---|
| PAT-001 | [Name] | [Screen part / flow / convention / foundation] | [Exists / Half exists / Extract in B04 / Named] | [The problem, one line] | [The parts and how they fit, in a few lines] | [Folder and main export, once it exists] | [DR-NNN, or —] | [Units] |

## Not patterns

| What | Why not |
|---|---|
| [Thing] | [Used once / the library part as it is / covered by PAT-NNN] |

## Open questions

| Question | Decided by |
|---|---|
| [Question about a pattern's shape] | [The unit that needs it] |

---

## Change log

> **Guide.** The latest row only: earlier versions are in git, and each change's reasons in the decision it names.

| Version | Date | Change | Decision |
|---|---|---|---|
| [1.0] | [YYYY-MM-DD] | [What changed] | [DEC-NNN] |
