# mini-me:end (end the day / week)

Close out today or this week: sync PR/Jira completions, then roll still-open linked work to **tomorrow** or **next week**.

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

After computing the target, if it falls on **Sat/Sun**, move `due:` to the **preceding Friday** and **notify** the user (see [dates.md](dates.md)).

## Workflow

1. Read [todos.md](../data/todos.md). Consider only open items (`- [ ]`).
2. **Always sync open PRs into todos** — run [todo.md](todo.md) “Sync open PRs → todos” (add missing PRs, skip forks, 🟡/🔴 + `jira:`). Mandatory on every end day/week.
3. **Sync linked work** — for every open todo with a GitHub PR/issue and/or Jira key in `link:` / `jira:` / bullet, check status using the same rules as [done.md](done.md) (modes 2–3):
   - Merged PR → `- [x]`, 🟢 `status: merged`, `done:` from `mergedAt` / `closedAt` (not “today” unless that is the merge day).
   - Closed GH issue → `- [x]`, `done:` from `closedAt`.
   - Done Jira → `- [x]`, `done:` from Jira **resolution / status-category change / changelog** per [done.md](done.md) Mode 3 — **check the Jira date**; do not stamp today if Jira closed earlier.
   - Still-open PR → refresh 🟡 `in-progress` or 🔴 `needs-input`.
4. **Carry forward** — for each remaining open todo that has a PR, GH issue, or Jira link and was **not** marked done in step 3:
   - Set or replace **`due:`** with the carry-forward target (tomorrow / next Monday), then apply [dates.md](dates.md) weekend shift if needed.
   - Keep `start:`, `priority:`, `title:`, `link:`, etc. If `start:` is after the new `due:`, leave `start:` as-is (do not invent consistency fixes unless start is clearly in the past relative to the new plan — prefer only updating `due:`).
   - Do **not** duplicate the bullet; update in place.
5. Open todos **without** PR/Jira/GH-issue links: leave unchanged (unless the user explicitly asked to roll everything).
6. Confirm with two short lists (also used to update the focus log and site):
   - **Worked on** — everything touched that day (progress notes + completions). Completions use `· done: <weekday date> · <reason>` (rendered with strikethrough). Still-open work uses a short activity note (e.g. `· addressed review comments`). Jiras/PRs closed on an earlier date still get `- [x]` in `todos.md` with the real `done:` date, but are **not** listed under today’s Worked on unless work happened today.
   - **Carried to tomorrow / next week** — project, action, new `due: <weekday date>`, link
   - If a check failed (gh/Jira error), note it and leave that item open without guessing.

7. **Update [focus.md](../data/focus.md)** so the day’s (or week’s) snapshot reflects outcomes — see below. Then rebuild the site.

## Update `data/focus.md`

### End day

1. Find `## <Weekday YYYY-MM-DD>` for **today**. If missing, create a minimal section for today (header + Top 5 pulled from current open linked todos that were acted on) then continue.
2. Set `status: ended`.
3. For each numbered item under `### Top 5`:
   - Match to a todo via `link:` / `jira:` / title.
   - Append or replace an `outcome:` field:
     - Done → `outcome: done · <weekday date> · <reason>`
     - Carried → `outcome: carried · due: <weekday date>`
     - Still open (not carried) → `outcome: open · <status emoji/text if known>`
4. Add or replace trailing subsections for the day:

```markdown
### Worked on

- **<Project>** — … · addressed review comments | link: …
- **<Project>** — … · done: Fri 2026-12-04 · PR merged

### Carried to <weekday date>

- **<Project>** — … · due: Mon 2026-12-07 · link: …
```

`### Worked on` = all items progressed that calendar day. Lines with `· done:` / `done:` render **strikethrough** on the site; in-progress work does not. Omit if empty. Do not delete older days’ sections. (Legacy `### Completed` headings are treated as Worked on by the generator.)

### End week

Same idea for each **day section** in the current Mon–Fri week that still has `status: open`, or add one `## Week Mon … → Fri …` wrap-up block after the marker with Completed / Carried for the week if day sections are missing. Prefer updating each day’s Top 5 outcomes when those sections exist.

## Output

1. After updating `data/focus.md` (and `data/todos.md` with `done:` dates), rebuild the site ([site.md](site.md)).
2. Open Home (prefer `http://127.0.0.1:8765/`) — Top 5 + **Worked on today** + carried.
3. **Chat:** show the same Worked on list and Carried list (and failed checks if any) — not counts-only. Site and chat both get the report.

## Do not

- Delete todos or strip metadata.
- Mark Slack/Prow-only links done from this flow.
- Carry items that just got completed.
- Change `[x]` items in `todos.md` except via the sync rules above.
- Wipe historical days from `data/focus.md`.
- Hide the report from chat (dual output: chat + site).
