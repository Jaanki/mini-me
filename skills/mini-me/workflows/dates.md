# Date helpers (mini-me)

Shared rules for `due:` / display / work week. Linked from todo, end, focus, meeting.

## Work week

**Monday–Friday** is the working week. Focus “week”, meeting week headers, and scheduling use:

- `week_start` = Monday
- `week_end` = **Friday** (not Sunday)

Saturday and Sunday are outside the work week.

## Weekends are holidays

**Saturday and Sunday are non-working days.**

Whenever you would **store or rewrite** a `due:` on Sat or Sun:

1. Move it to the **preceding Friday** (ISO `YYYY-MM-DD`).
2. **Notify the user** in the same reply, e.g.  
   `Note: due fell on Sat 2026-12-05 (holiday) → moved to Fri 2026-12-04.`

Apply this after resolving relative phrases (`tomorrow`, `next Monday`, etc.) and after taking Jira `duedate` if that is the value you would store as `due:`. Also apply when [end.md](end.md) rewrites carry-forward `due:` values.

Do **not** change `due:` during focus carry ([focus.md](focus.md) — dues stay as-is). Do **not** auto-shift `start:` unless the user asks (start can land on a weekend as a reminder).

## Display

Human-facing dates: **weekday + ISO** (`Fri 2026-12-04`). Store ISO only in `data/todos.md`.

## Calendar quarters

| Quarter | Months |
|---------|--------|
| Q1 | Jan–Mar |
| Q2 | Apr–Jun |
| Q3 | Jul–Sep |
| Q4 | Oct–Dec |

For [qc.md](qc.md): **last quarter** = the calendar quarter fully before today’s quarter; **next quarter** = the calendar quarter after today’s. Label as `Q3 2026`, etc., with inclusive date ranges (e.g. Q4 2026 = 2026-10-01 → 2026-12-31).
