# mini-me:focus (how's my day / week)

Surface the **top 5** open todos for **today** or **this week**. Same ranking rules; mode only changes the time window.

## Triggers

**Day mode:**

- `how's my day` / `hows my day` / `how is my day`
- `how does my day look` / `what's up today` / `whats up today`
- `today` / `focus today` / `what should I work on today`
- `mini-me:day` / `mini-me day`

**Week mode:**

- `how's my week` / `hows my week` / `how is my week`
- `how does my week look` / `what's up this week` / `whats up this week`
- `this week` / `focus this week` / `what should I work on this week`
- `week` / `mini-me:week` / `mini-me week`

If both day and week appear, prefer the one named more specifically; bare `week` → week mode.

## Window

| Mode | Actionable cutoff | Header |
|------|-------------------|--------|
| Day | `start:` after **today** → skip from focus | `**Today's focus** (Fri 2026-12-04)` |
| Week | `start:` after **week_end** (Friday) → skip from focus | `**This week's focus** (Mon … → Fri …)` |

Work week = **Monday–Friday** ([dates.md](dates.md)): `week_start` = Monday, `week_end` = **Friday**.

## Source

0. **Always sync open PRs first** — run [todo.md](todo.md) “Sync open PRs → todos” (add missing `@me` open PRs, skip forks, refresh 🟡/🔴 + `jira:` links). Update `data/todos.md` before ranking. Briefly note added/updated/skipped in the reply if anything changed.
1. Read [todos.md](../data/todos.md). Only open items: `- [ ]` (ignore `- [x]` / `- [X]`).
   Parse metadata after `|`: `due:`, `start:`, `priority:`, `status:`, `title:`, `link:`, `jira:`, project section. Display dates per [dates.md](dates.md) (weekday + ISO in replies).
2. Read [meetings.md](../data/meetings.md) for this week’s agendas (see Meetings below).

## Ranking

Only **actionable** items (pass the mode's start cutoff) compete for the top 5:

1. **Due date** (primary), earliest first:
   - Parse `due: YYYY-MM-DD`; resolve relative tokens against today when unambiguous.
   - Overdue before due-today / due-this-week before later dues.
   - Items **with** a due date rank above those **without**.
   - `start:` never counts as a due date.
2. **Priority** (secondary):

   | Rank | Matches (case-insensitive) |
   |------|----------------------------|
   | 0 (highest) | highest, critical, urgent, high |
   | 1 | major, medium, moderate |
   | 2 | normal, low, minor, undefined |
   | 3 (lowest) | missing priority |

3. Stable tie-break: file order.

Take the **first 5** (or all if fewer).

### No due dates

If no actionable open todo has `due:`:

1. Say there are **no due-date todos** (for today / this week).
2. Show top 5 by priority among actionable items.
3. Invite picking from the full list if they prefer.

### Start reminders

- **Day:** `start:` today or earlier (ready); note upcoming starts after today.
- **Week:** `start:` within this Mon–Fri week; note ready vs later-in-week.

Not used for due ranking.

## Meetings

Read [meeting-schedule.md](../data/meeting-schedule.md) and [meetings.md](../data/meetings.md) (see [meeting.md](meeting.md)).

After the todo focus block:

1. **Today’s / this week’s meetings** (from the schedule):
   - **Day:** meetings that fall on today’s weekday and are “on” for today’s date (respect biweekly / every-3-weeks anchors). Fridays → “No meetings”.
   - **Week:** list by weekday Mon–Thu (skip Fri), noting which cadence instances fall in this Mon–Fri week.
2. **Agendas:**
   - **Day:** only people/meetings **scheduled today** (step 1). Show their open `- [ ]` bullets from [meetings.md](../data/meetings.md). **Do not** list agendas for other days (no “Other agendas”). If today’s meetings have no open bullets, omit the agendas subsection.
   - **Week:** show all open agendas for meetings that occur this Mon–Thu week.
3. **`sync: todos` people:** fetch Progress / Planned from todos per [meeting.md](meeting.md). On **day** mode when today is that person’s meeting weekday, refresh `| source: todo` / `| source: done` lines in `data/meetings.md` before display; otherwise do not surface that person’s agenda in day focus.
4. If nothing scheduled and no agendas for today: one line “No meetings / agendas”.

## Output

### Day mode — persist then HTML

1. Ensure `data/focus.md` exists (copy from [templates/focus.md](../templates/focus.md) if missing).
2. Build today’s snapshot (format below) and **write it into** [focus.md](../data/focus.md):
   - If a `## <Weekday YYYY-MM-DD>` section for **today** already exists → **replace** that whole section (do not duplicate).
   - Otherwise **prepend** the new section immediately after `<!-- entries below … -->` (newest day first).
3. Convert **`data/focus.md` → `data/focus.html`** per [html-page.md](html-page.md): dated focus section(s) first (`Focus — <Weekday YYYY-MM-DD>`), then a live **Todos** section from `data/todos.md` (open items by project). Open the HTML; chat stays a one-liner (+ PR-sync notes).

### Week mode — HTML only

Do **not** write week snapshots into `data/focus.md`. Render a dated week focus header + top 5/meetings, then the same live **Todos** block, to `data/focus.html` per [html-page.md](html-page.md). Open it; one-liner in chat.

### Content rules

- Short, scannable. Always **weekday + date** on human-facing dates.
- **Do** update `data/todos.md` for the mandatory open-PR sync (step 0). Update `data/meetings.md` for sync-todos people on their meeting weekday (or when asked to prep/sync).
- Omit absent metadata.
- If zero open todos and no agendas: still write/replace today’s section (empty state) + HTML; suggest `mini-me:todo: …` or `Name: topic`.

### Day section format (`data/focus.md`)

```markdown
## Mon 2026-12-08

status: open

### Top 5 — by due → priority

1. **<Project>** — <action summary> | due: … | priority: … | title: … | link: … | jira: …
2. …

### Start reminders

- …

### Meetings today

- …

### Meeting agendas

#### <Name>

- …
```

- `status: open` until [end.md](end.md) closes the day (`status: ended`).
- Numbered top-5 lines must keep enough `link:` / `jira:` / title to match todos when end updates outcomes.
- **No dues:** first line under Top 5 note `No due-date todos (today)` then list by priority.
- Week HTML sections: header `Mon … → Fri …`, todo block, **Meetings this week** + **Meeting agendas** (not stored in the log).
