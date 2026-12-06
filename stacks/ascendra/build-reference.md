# Build Reference: Ascendra stack

The rules every project on this stack builds to, beyond what the model does by default. A project's own choices and deviations are in its `standards/conventions.md`. Plans cite the API's rules by number ("Rule 8"); the sections are read by the repository a checkpoint changes.

## API

### Rule 1: errors are flat

```json
{ "statusCode": 422, "error": "Unprocessable Entity", "message": "A staff member with email 'x@y.com' already exists", "code": "STAFF_EMAIL_ALREADY_EXISTS", "path": "/api/v1/staff" }
```

- `statusCode` is the real status; `error` its standard reason phrase; `message` a string, or a `string[]` only when several fields fail at once; `code` a stable identifier, `null` unless the error is a business-rule refusal (Rule 2); `path` the request's path.
- Never a `success: false` envelope, never nested under `error`. A client branches on `code`, never on `message`.

### Rule 2: 400 is a malformed request, 422 a refused one

A 400 is thrown by request validation before any business logic. A 422 is a well-formed request the current state refuses (a duplicate, a cap reached), thrown through one typed exception, the only one that sets `code` (in NestJS, `BusinessRuleViolationException`).

### Rule 3: success has no envelope

The resource's own shape at the right 2xx status; never `{ success: true, data }`.

### Rule 4: lists

- **Page-based, the default:** `{ "data": [...], "meta": { "page": 1, "perPage": 20, "total": 143, "totalPages": 8 } }`, these names exactly; `totalPages` computed by the server.
- **Cursor-based, only with a reason** recorded in the project's conventions (a count too expensive, rows shifting under inserts): `{ "data": [...], "meta": { "nextCursor": "…" } }`; the cursor opaque, passed back as `cursor`, absent on the last page; no totals.
- **A bare array** only for a collection small by nature (enum-like lookups, dropdown options, one record's short history), never for one that grows with use. In doubt, page-based.

### Rule 5: methods

`GET` reads, with no body. `POST` creates, or changes a state: every status changes only through `POST /:id/{action}`, never a `PATCH` on a status field. `PATCH` changes other fields. No `DELETE` for anything with business meaning: removal is a `POST` action; a project may allow `DELETE` for a trivial resource in its conventions.

### Rule 6: query parameters

- Paging: `page` (from 1, default 1), `perPage` (default 20, at most 100); for a cursor list, `cursor` and `limit` (the same default and maximum) instead.
- Sorting: `orderBy`, comma-separated keys in priority order, ascending unless `:desc` follows (`orderBy=issuedAt:desc,amount`). An unknown or repeated key is a 400; the server may cap the number of keys.
- Filtering: one parameter per filterable column, exact match unless the route documents a range or partial match.

### Rule 7: headers

| Header | Direction | Rule |
|---|---|---|
| `Content-Type: application/json` | Request | Always |
| `Authorization: Bearer <token>` | Request | How the token is issued is the project's choice |
| `X-Request-Id` | Both | Reused when sent, made otherwise; always echoed on the response, success or error, as a header |
| `Idempotency-Key` | Request | The client always sends one on `POST`, `PATCH` and `PUT`; the server honours it only where it matters: a money-moving or non-repeat-safe endpoint does, a low-stakes one may ignore it; the project names which |

### Rule 8: optimistic concurrency

For a table with a `version` column: a single record's `GET` returns `ETag: "3"`; a list returns each row's `version` in the body. Every `PATCH` or `POST` action on it sends `If-Match` with the version last read, always as a header. A mismatch answers 409 with `code: "STALE_VERSION"` and changes nothing; a match applies the change and adds one to `version`. 409 is used for this alone.

### Rule 9: CSV exports

- A sibling route with `.csv` (`GET /audit/events.csv`), taking the list's filter parameters and no paging parameters; every matching row, up to the endpoint's row cap, then truncated, never refused.
- The body is the file (`text/csv`, header row first). Headers: `Content-Disposition: attachment; filename="<name>.csv"`, `X-Export-Row-Count`, `X-Export-Truncated` (`true` or `false`), `X-Export-Limit`, and `Access-Control-Expose-Headers` naming those four.
- The count and truncation are found before streaming (`COUNT(*)` with `LIMIT cap + 1`), and the result set is pinned at the request's start where it can be. An error before streaming has Rule 1's shape.

## Web

- **Errors:** a screen reads only an error's `code` and `message`; data a refusal needs comes from a query the screen already makes, never from the error. A 400 lists the API's messages in the form's alert (the form checks the same rules first); a 422 shows by its code, under its field or in the form's alert.
- **The library:** `ascendra-ui`'s generated docs (`../ascendra-ui/docs/ui-reference.md`, `showcase-reference.md`) are an index to find a component; its props are read in the project's copy of the library, with the project's logged changes; `ui/usage-rules.md` holds the rules for using it.
- **Every page** is one of the four recipes (AUI-033); every field has a `FieldHint` (AUI-002); every searchable cell a `DataTableHighlight` (AUI-026); every date or time `formatDateTime` (AUI-034).
- **Code style:** a `.map()` whose items need computing before the JSX shapes its data into a local variable above the `return`, and a child mixing text with a ternary becomes one string there; never extract a component only for that. Leave it inline when hoisting makes it longer.

## Shared modules

`ascendra-commons` applies only on NestJS with Drizzle on PostgreSQL (or Supabase); for any other backend it doesn't apply. Each module is its own decision, on a need the project's Requirements or Architecture names now; declining one is normal. A module is taken at a recorded commit, either by hand into the project's own module shape and owned from then on, or kept as a copy whose every change is logged with the commons commit, the change and the reason. The project's Architecture §2 says which, for each module. The library's catalogue and each module's `README.md` are read in `../ascendra-commons/`.

## For the plan

**Validation messages**, which a plan copies into each field's rules:

1. A message names the field as its label reads ("Legal name is required", "Email is invalid"), never a bare "Required" or "Invalid".
2. Within one field, the required check comes first, then format, then length: `z.string().min(1, "Email is required").email("Email is invalid").max(320, "Email must be 320 characters or fewer")`. An optional field has no required check.
3. Every check has its own message; none falls back to the library's default.
