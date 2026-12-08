# mini-me:end (end the day / week)

Close out today or this week: sync PRs + assigned Jiras (new assignments with deadlines), sync completions, then list still-open linked work as carried to **tomorrow** or **next week** (**never** rewrite existing `due:`).

## Triggers

**End day** (pick day mode):

- `end the day` / `end day` / `mini-me:end:day`
- `done for today` / `done today` / `all done` / `finished for today` / `wrap up today`

**End week** (pick week mode):

- `end the week` / `end week` / `mini-me:end:week`
- `done for this week` / `done for the week` / `finished for the week` / `wrap up this week`

Do **not** treat bare `done` / `mini-me:done` as end-day/week — that stays [done.md](done.md).

## Dates

Use **today** from the system clock. Show weekday + date in the reply; store ISO `YYYY-MM-DD` in `data/todos.md`. Follow [dates.md](dates.md) for weekends.

| Mode | Carry-forward target |
|------|----------------------|
| End day | **Tomorrow** (today + 1 calendar day) |
| End week | **Next Monday** (Monday after this work week’s Friday) |

Carry-forward **target** (tomorrow / next Monday) is only for the focus “Carried to …” label and planning language. It must **never** rewrite todo `due:` values (see [dates.md](dates.md) **Never change existing dues**).

## Workflow

1. Read [todos.md](../data/todos.md). Consider only open items (`- [ ]`).
2. **Always sync open PRs into todos** — run [todo.md](todo.md) “Sync open PRs → todos” (add missing PRs, skip forks, 🟡/🔴 + `review:` / `merge:` / `jira:`). Mandatory on every end day/week.
3. **Always sync merged PRs → done** — run [todo.md](todo.md) “Sync merged PRs → done” for the mode window (**today** on end day; **Mon→Fri** this week on end week). Mark matching open todos `- [x]` + 🟢 `status: merged` + `done:` from `mergedAt`. Add a completed todo if an in-scope merge has no bullet yet.
4. **Always sync assigned Jiras** — run [todo.md](todo.md) “Sync assigned Jiras → todos”. Add **new** issues assigned to you (with `due:` from Jira when set); fill missing `due:` only when the todo has none; **never** overwrite an existing `due:`. Mark closed assigned issues done per that section / [done.md](done.md) Mode 3. Call out newly assigned items + deadlines in chat.
5. **Sync linked work** — for every **remaining** open todo with a GitHub PR/issue and/or Jira key in `link:` / `jira:` / bullet, check status using the same rules as [done.md](done.md) (modes 2–3):
   - Merged PR (caught here if search missed it) → `- [x]`, 🟢 `status: merged`, `done:` from `mergedAt` / `closedAt` (not “today” unless that is the merge day).
   - Closed GH issue → `- [x]`, `done:` from `closedAt`.
   - Done Jira → `- [x]`, `done:` from Jira **resolution / status-category change / changelog** per [done.md](done.md) Mode 3 — **check the Jira date**; do not stamp today if Jira closed earlier.
   - Still-open PR → refresh 🟡 `in-progress` or 🔴 `needs-input` (+ `review:` / `merge:`).
6. **Carry forward (list only)** — for each remaining open todo that has a PR, GH issue, or Jira link and was **not** marked done in steps 3–5:
   - **Do not** set, replace, bump, or clear **existing** `due:` values. Leave every already-stored `due:` exactly as-is (including overdue).
   - Exception only via step 4: **new** Jira todos (or open todos that had **no** `due:`) may receive `due:` from Jira `duedate` — that is not rewriting an existing due.
   - Keep `start:`, `priority:`, `title:`, `link:`, etc. unchanged aside from status/colour / Jira sync refresh in steps 4–5.
   - Do **not** duplicate the bullet.
7. Open todos **without** PR/Jira/GH-issue links: leave unchanged (unless the user explicitly asked to roll everything — still without changing `due:` unless they asked to change dues).
8. Confirm with lists (also used to update the focus log and site):
   - **Merged PRs** — every PR moved to done in this end run (and any other merges in the mode window). Full list in chat + focus `### Merged PRs`. Lead with tally e.g. `Merged PRs (3) · moved to done`.
   - **Assigned Jiras** — after sync, apply [todo.md](todo.md) **Parent Jira rollup** (closed parent → parent only; open parent → `jira-status:` + `complete: N%`). Highlight **new** with deadlines. Full rolled-up list in chat + focus `### Assigned Jiras`.
   - **Worked on** — everything touched that day (progress notes + completions). Completions use `· done: <weekday date> · <reason>` (use `· PR merged` for merges). Still-open work uses a short activity note. Jiras/PRs closed on an earlier date still get `- [x]` in `todos.md` with the real `done:` date, but are **not** listed under today’s Worked on unless work happened today (week end: list week merges under Merged PRs / week wrap-up).
   - **Carried to tomorrow / next week** — project, action, **existing** `due:` if any (unchanged), link — never a newly invented due except the step-4 Jira fill rules above
   - If a check failed (gh/Jira error), note it and leave that item open without guessing.

9. **Update [focus.md](../data/focus.md)** so the day’s (or week’s) snapshot reflects outcomes — see below. Then rebuild the site.

## Update `data/focus.md`

### End day

1. Find `## <Weekday YYYY-MM-DD>` for **today**. If missing, create a minimal section for today (header + Top 5 pulled from current open linked todos that were acted on) then continue.
2. Set `status: ended`.
3. For each numbered item under `### Top 5`:
   - Match to a todo via `link:` / `jira:` / title.
   - Append or replace an `outcome:` field:
     - Done → `outcome: done · <weekday date> · <reason>`
     - Carried → `outcome: carried` (optionally `· existing due: <weekday date>` if the todo already had `due:` — never a rewritten due)
     - Still open (not carried) → `outcome: open · <status emoji/text if known>`
4. Refresh `### Open PRs` (still-open after sync), `### Merged PRs` (today’s merges / moved-to-done), and `### Assigned Jiras` (parent rollup: closed parent → parent only; open parent → `jira-status:` + `complete: N%`; deadlines; new ones with `delta: assigned`). Prefer `### Merged PRs` / `### Assigned Jiras` **before** Worked on when present.
5. Add or replace trailing subsections for the day:

```markdown
### Open PRs

- 🔴 **<Project>** — … | link: … | status: needs-input | …

### Merged PRs

- 🟢 **<Project>** — … | link: … | status: merged | done: 2026-12-04

### Assigned Jiras

- **<Project>** — … | jira: KEY-123 | link: … | due: 2026-12-19 | sprint: 298 | jira-status: In Progress | complete: 40% | delta: assigned

### Worked on

- **<Project>** — … · addressed review comments | link: …
- **<Project>** — … · done: Fri 2026-12-04 · PR merged | link: …

### Carried to <weekday date>

- **<Project>** — … · due: Fri 2026-12-04 · link: …
```

In `### Carried to …`, echo the todo’s **unchanged** `due:` when present; omit `due:` if the todo has none. The heading date is only the next-day / next-Monday label, not a new due.

`### Merged PRs` = PRs merged today (and any marked done in this end run with `done:` today). `No PRs merged today` if empty.
`### Worked on` = all items progressed that calendar day. Lines with `· done:` / `done:` render **strikethrough** on the site; in-progress work does not. Omit if empty. Do not delete older days’ sections. (Legacy `### Completed` headings are treated as Worked on by the generator.)

### End week

Same idea for each **day section** in the current Mon–Fri week that still has `status: open`, or add one `## Week Mon … → Fri …` wrap-up block after the marker with **Merged PRs** (all merges Mon–Fri) / Completed / Carried for the week if day sections are missing. Prefer updating each day’s Top 5 outcomes when those sections exist. **Chat must list every PR merged this week and confirm each was moved to done** in `todos.md`.

## Output

1. After updating `data/focus.md` (and `data/todos.md` with `done:` dates), rebuild the site ([site.md](site.md)).
2. Open Home (prefer `http://127.0.0.1:8765/`) — Top 5 + Open/Merged PRs + **Worked on today** + carried.
3. **Chat:** **Merged PRs** (moved to done) first, then Worked on, then Carried (and failed checks if any) — not counts-only. Site and chat both get the report.

## Do not

- Delete todos or strip metadata.
- Mark Slack/Prow-only links done from this flow.
- Carry items that just got completed.
- **Change, bump, roll, or invent `due:`** on any todo (carry is list-only).
- Change `[x]` items in `todos.md` except via the sync rules above.
- Wipe historical days from `data/focus.md`.
- Hide the report from chat (dual output: chat + site).
