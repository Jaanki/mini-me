# Sprints

Copy to `data/sprints.md` on first setup. Set your team’s anchor sprint, then
agents interpolate / extrapolate with the 21-day (3-week Mon→Mon) formula.

## Anchor (authoritative)

| Field | Value |
|-------|--------|
| number | **298** |
| start | **Mon 2026-11-30** (always a Monday) |
| work end | **Fri 2026-12-18** (always a Friday; 3rd week) |
| next start | **Mon 2026-12-21** |

## Rules

- Every sprint is **3 weeks**: starts **Monday**, work ends **Friday** of week 3.
- Period length = **21** calendar days (Monday → next sprint’s Monday).

```text
sprint(d) = <anchor_number> + floor( (d - <anchor_start>) / 21 days )
start(n)  = <anchor_start> + (n - <anchor_number>) * 21 days
end(n)    = start(n) + 18 days   # Friday
```

## Assigning `sprint:` on a todo

Pick the first present date: `due:` → `done:` → `start:` → **today**.
Store `sprint: <N>` (integer only).
