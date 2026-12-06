# Conventions: [Project code]

> **Guide.** Living (METHOD.md section 6). How code is written in this project, beyond the stack profile's build reference: the project's own choices and its deviations from the profile. The build reference is not repeated here. Each convention is one line, with the decision that set it; its reasons stay in that decision. A unit's close promotes a convention settled in its plan. A convention proven in a second project is proposed for the stack profile.
>
> **Sections:** one for what holds everywhere, then one per code repository, named as a checkpoint's Size line names it (`API`, `Web`). A repository's module structure, where it has one, is its own section (`API: modules`), read only when a checkpoint adds a module. The build reads only the sections of the repositories a checkpoint changes, so a line sits in the one section that needs it. Headings stay stable and unique.
>
> **Which module is which** (its role, layer, group, tables) is the Architecture's; this document says what a role, a step or a contract may do, naming modules only as examples.

| Field | Value |
|---|---|
| Stack profile | [`stacks/{name}/`] |
| Version | [1.0] |

## Everywhere

### Naming

- [Convention] ([DEC-NNN])

### Time, money and numbers

- [Convention] ([DEC-NNN])

### Testing

- [Convention] ([DEC-NNN])

### Deviations from the stack profile

| Profile says | This project | Why |
|---|---|---|
| [Rule] | [What it does instead] | [DEC-NNN] |

## [Repository]

### [Topic: errors and responses, data and migrations, logging, …]

- [Convention] ([DEC-NNN])

## [Repository]: modules

> **Guide.** Only where the repository has a module structure: its layout, roles, files and folders, names, who may use what, how modules reach each other, and the checker that enforces it.

### [Topic]

- [Convention] ([DEC-NNN])

---

## Change log

> **Guide.** The latest row only: earlier versions are in git, and each change's reasons in the decision it names.

| Version | Date | Change | Decision |
|---|---|---|---|
| [1.0] | [YYYY-MM-DD] | [What changed] | [DEC-NNN] |
