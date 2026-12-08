# Date helpers (mini-me)

Shared rules for `due:` / display / work week / sprints. Linked from todo, end, focus, meeting.

## Work week

**Monday–Friday** is the working week. Focus “week”, meeting week headers, and scheduling use:

- `week_start` = Monday
- `week_end` = **Friday** (not Sunday)

Saturday and Sunday are outside the work week.

## Sprints

Canonical anchor + formula live in [data/sprints.md](../data/sprints.md) (template: [templates/sprints.md](../templates/sprints.md)).

**Defaults (override only by editing `data/sprints.md`):**

| | |
|--|--|
| Anchor | Sprint **298** · Mon **2026-11-30** → Fri **2026-12-18** |
| Length | **3 weeks**; starts Monday, work ends Friday |
| Period | **21** days (Monday → next Monday) |

```text
sprint(d) = 298 + floor( (d - 2026-11-30) / 21 days )
```

Interpolate / extrapolate any past or future date from that anchor (do not maintain a handwritten full table). On each todo add / refresh `sprint: <N>` using the first present of `due:` → `done:` → `start:` → today.

## Never change existing dues

**Hard rule (all mini-me workflows):** never change, replace, bump, roll, or
clear an existing `due:` unless the user **explicitly** asked to change that
due. End-of-day / end-of-week / focus carry must leave dues alone. Do not invent
a `due:` for an item that has none unless the user asked to set one.

## Weekends are holidays

**Saturday and Sunday are non-working days.**

Whenever you would **newly store** a `due:` that falls on Sat or Sun (only when
the user is setting/adding a due, or explicitly changing one):

1. Move it to the **preceding Friday** (ISO `YYYY-MM-DD`).
2. **Notify the user** in the same reply, e.g.  
   `Note: due fell on Sat 2026-12-05 (holiday) → moved to Fri 2026-12-04.`

Apply this only after resolving relative phrases (`tomorrow`, `next Monday`,
etc.), taking a **user-requested** Jira `duedate` refresh into a **new** due,
or **assigned-Jira sync** creating a todo / filling a missing `due:` from
`fields.duedate`. **Never** weekend-shift or otherwise rewrite a due that is
already stored. Assigned-Jira sync must **not** overwrite an existing `due:`.

Do **not** auto-shift `start:` unless the user asks (start can land on a weekend as a reminder).

## Display

Human-facing dates: **weekday + ISO** (`Fri 2026-12-04`). Store ISO only in `data/todos.md`.

## Calendar quarters

| Quarter | Months |
|---------|--------|
| Q1 | Jan–Mar |
| Q2 | Apr–Jun |
| Q3 | Jul–Sep |
| Q4 | Oct–Dec |

For [qc.md](qc.md): a named **Qn QC** means **past quarter = Qn** (proud / look-back) and **next quarter = Qn+1** (priorities). Example: **Q4 QC** → past **Q4**, next **Q1** of the following year. Label as `Q4 2026`, etc., with inclusive date ranges (e.g. Q4 2026 = 2026-10-01 → 2026-12-31; Q1 2027 = 2027-01-01 → 2027-03-31).
