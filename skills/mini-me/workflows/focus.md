# mini-me:focus (how's my day / week)

Surface the **top 5** open todos for **today** or **this week**. Same ranking rules; mode only changes the time window.

## Triggers

**Day mode (today):**

- `how's my day` / `hows my day` / `how is my day`
- `how does my day look` / `what's up today` / `whats up today`
- `today` / `focus today` / `what should I work on today`
- `mini-me:day` / `mini-me day`

**Tomorrow mode** (separate from day — target = tomorrow):

- `how's tomorrow` / `how is tomorrow` / `hows tomorrow`
- `focus tomorrow` / `what should I work on tomorrow`
- `mini-me:tomorrow` / `mini-me tomorrow`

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
| Tomorrow | `start:` after **tomorrow** → skip from focus | `**Tomorrow's focus** (Sat 2026-12-05)` |
| Week | `start:` after **week_end** (Friday) → skip from focus | `**This week's focus** (Mon … → Fri …)` |

Work week = **Monday–Friday** ([dates.md](dates.md)): `week_start` = Monday, `week_end` = **Friday**.

## Source

0. **Always sync PRs + Jiras first** — run [todo.md](todo.md) “Sync open PRs → todos”, “Sync merged PRs → done” (windows below), **and** “Sync assigned Jiras → todos”. Update `data/todos.md` before ranking. Briefly note added/updated/merged/skipped / newly assigned Jiras (with deadlines) in the reply if anything changed.
1. Read [todos.md](../data/todos.md). Only open items: `- [ ]` (ignore `- [x]` / `- [X]`) for Top 5 ranking.
   Parse metadata after `|`: `due:`, `start:`, `priority:`, `status:`, `title:`, `link:`, `jira:`, `sprint:`, `review:`, `merge:`, `delta:`, `done:`, project section. Display dates per [dates.md](dates.md) (weekday + ISO in replies). Ensure open todos have `sprint:` (recompute from due/done/start/today via [sprints.md](../data/sprints.md) when missing).
2. Read [meetings.md](../data/meetings.md) for this week’s agendas (see Meetings below).

## Open PRs + Merged PRs + Assigned Jiras (day **and** week — required)

On **every** `how's my day` / `mini-me:day` **and** `how's my week` / `mini-me:week` (not required for tomorrow unless asked):

### Windows

| Mode | Open PRs | Merged PRs |
|------|----------|------------|
| Day | All currently open in-scope `@me` PRs | Merged **today** (`merged-at` today) |
| Week | All currently open in-scope `@me` PRs | Merged **this Mon→today** (Mon→Fri on a Friday / end-week) |

### Open PRs

1. After sync, collect **all** open todos with a GitHub PR `link:` (`…/pull/N`) — in-scope project repos (same as sync). Include PRs not in Top 5.
2. Write `### Open PRs` (day → `data/focus.md`; week → **chat** + note on site via rebuild; optionally echo under today’s section if today already has a day snapshot):
   - One bullet per open PR, project-prefixed.
   - Keep `link:`, emoji/`status:`, `review:`, `merge:`, `delta:` when present.
   - Sort: non-empty `delta:` first, then 🔴 before 🟡, then file order.
3. Chat: full list (not counts only). Tally e.g. `Open PRs (12) · 3 changed since last sync`.
4. Call out `delta:` in plain language (changes requested, rebase/behind, approvals, newly opened).
5. Zero open → still include the section with `No open PRs in project repos`.

### Merged PRs

1. From merged sync + todos with 🟢 `status: merged` / `- [x]` and PR `link:` whose `done:` / `mergedAt` falls in the mode window.
2. Write `### Merged PRs`:
   - 🟢 project-prefixed bullets with `link:` + `done: YYYY-MM-DD` (and title).
   - Newest merge first.
3. Chat: full list. Tally e.g. `Merged PRs (2) · today` or `Merged PRs (5) · Mon–Thu this week`.
4. Newly marked merges also go under day’s `### Worked on` as `· done: <weekday date> · PR merged` when the merge day is **today**.
5. None in window → still include `### Merged PRs` with `No PRs merged today` / `No PRs merged this week`.

### Assigned Jiras

1. After Jira sync, collect open in-scope assigned issues (`jira:` + browse `link:`, including PR todos that carry `jira:` when still assigned — prefer listing once).
2. Apply [todo.md](todo.md) **Parent Jira rollup** before writing the section:
   - Parent **Closed/Done** → **one bullet for the parent only** (do not list children).
   - Parent **open** → parent bullet with **`jira-status:`** and **`complete: N%`** (children done/total).
   - No parent → list the issue itself.
3. Write `### Assigned Jiras` (day → `data/focus.md`; week → **chat** + refresh today’s section when present):
   - Project-prefixed: `title:` / summary, `jira:`, `link:`, **`due:` when present**, **`sprint:`**, plus `jira-status:` / `complete:` when rolled up.
   - Sort: `delta: assigned` (new this sync) first, then earliest `due:` (no-due last).
4. Chat: full rolled-up list. Tally e.g. `Assigned Jiras (5) · 2 newly assigned` (count **listed** parents/issues after rollup). **Always call out new assignments** with deadline, sprint, and parent status/% when applicable.
5. Zero → still include the section with `No open Jiras assigned in project keys`.

Do **not** invent PR or Jira state. Refresh from GitHub + Jira during the mandatory sync.

## Day vs tomorrow (do not mix)

| Invocation | Target day | Carry from |
|------------|------------|------------|
| `how's my day` / `mini-me:day` / … | **Today only** | Yesterday’s incomplete Top 5 (if any) → today |
| `how's tomorrow` / `how is tomorrow` / `focus tomorrow` / `mini-me:tomorrow` | **Tomorrow only** | **Today’s** incomplete Top 5 → tomorrow |

Never write a tomorrow-dated section when the user asked for **today**, and never treat tomorrow’s plan as “my day”.

### Carry

1. Source section = prior day for today-target, or **today’s** section for tomorrow-target. Refreshing the same target → that section’s incomplete Top 5.
2. Keep Top 5 items still open in `data/todos.md` without `outcome: done`.
3. Match via `link:` / `issue:` / `jira:` / title.
4. **Do not change `due:`** on carry — leave existing dues (including overdue). Copy the exact `due:` from `todos.md` into the Top 5 line (or omit if absent). Never substitute the target day. Only add items to the target day’s Top 5 / focus log.
5. Preserve carry order.


### Fill Top 5

1. Carried items first (up to 5).
2. Fill remaining slots from Ranking (actionable open todos), excluding carried.
3. Tag carries with `carried: from <Weekday YYYY-MM-DD>`.
4. If nothing to carry, Top 5 is entirely from Ranking.

## Ranking

Only **actionable** items (pass the mode's start cutoff) compete for fill slots / full Top 5:

1. **Due date** (primary), earliest first:
   - Parse `due: YYYY-MM-DD`; resolve relative tokens against the **target day** when unambiguous.
   - Overdue before due-on-target / due-this-week before later dues.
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

Take enough items to fill **5** total with carry (or all if fewer).

### No due dates

If no actionable open todo has `due:`:

1. Say there are **no due-date todos** (for today / this week).
2. Show top 5 by priority among actionable items.
3. Invite picking from the full list if they prefer.

### Start reminders

- **Day:** `start:` today or earlier (ready); note upcoming starts after today.
- **Tomorrow:** `start:` tomorrow or earlier (ready); note starts after tomorrow.
- **Week:** `start:` within this Mon–Fri week; note ready vs later-in-week.

Not used for due ranking.

## Meetings

Read [meeting-schedule.md](../data/meeting-schedule.md) and [meetings.md](../data/meetings.md) (see [meeting.md](meeting.md)).

After the todo focus block:

1. **Today’s / this week’s meetings** (from the schedule):
   - **Day:** meetings that fall on today’s weekday and are “on” for today’s date (respect biweekly / every-3-weeks anchors). Fridays → “No meetings”.
   - **Week:** list by weekday Mon–Thu (skip Fri), noting which cadence instances fall in this Mon–Fri week.
2. **Agendas:** nest open bullets **under that meeting’s line** in `### Meetings today` / `### Meetings this week` (indented `-` under the meeting). Do **not** use a separate `### Meeting agendas` section.
   - **Day:** only people/meetings **scheduled on the target day**.
   - **Week:** agendas for meetings that occur this Mon–Thu week.
3. **`sync: todos` people:** fetch Progress / Planned from todos per [meeting.md](meeting.md). On **day** mode when today is that person’s meeting weekday, refresh `| source: todo` / `| source: done` lines in `data/meetings.md` before display; otherwise do not surface that person’s agenda in day focus.
4. If nothing scheduled and no agendas for today: one line “No meetings / agendas”.

## Output

### Day / tomorrow — persist then site

1. Ensure `data/focus.md` exists (copy from [templates/focus.md](../templates/focus.md) if missing).
2. Run **carry + fill** (above). **Do not** change `due:` on todos — only write the target day’s Top 5 into the focus log.
3. Write the snapshot into [focus.md](../data/focus.md):
   - If a `## <Weekday YYYY-MM-DD>` section for the **target day** already exists → **replace** that whole section (do not duplicate). Keep older days (including a still-open prior day) intact.
   - Otherwise **prepend** the new section immediately after `<!-- entries below … -->` (newest day first).
4. Rebuild the site per [site.md](site.md) and open Home (prefer `http://127.0.0.1:8765/`). **Also paste the day’s focus in chat:** Top 5, **Open PRs**, **Merged PRs**, **Assigned Jiras** (new ones + deadlines), start reminders, meetings (agendas nested), plus carried/fill/PR/Jira-sync notes — same content the site shows for that day.

### Week mode — chat + site refresh

Do **not** write a separate week snapshot into `data/focus.md` (the generator only renders day sections). Still run open + merged PR sync **and** assigned-Jira sync, rebuild the site, open Home, and put in **chat:** week Top 5, **Open PRs** (full), **Merged PRs this week** (full), **Assigned Jiras** (full; call out new + deadlines), meetings summary — not counts only. If today’s day section exists, refresh its `### Open PRs` / `### Merged PRs` / `### Assigned Jiras` (merged **today** only in the day file; week merged list is chat-primary).

### Keep today’s Top 5 in sync with todos

Whenever **any** command updates an open or completed todo in `data/todos.md` (add, status/colour, `due:`, `done:`, title/link/jira merge, PR sync, …):

1. Open **today’s** `## <Weekday YYYY-MM-DD>` section in `data/focus.md` (if missing, skip — no focus day yet).
2. If that todo is in today’s `### Top 5` (match `link:` / `issue:` / `jira:` / title):
   - Refresh that numbered line from the todo: status/emoji fields, `due:`, `title:`, `link:`, `issue:`, `jira:`, priority, and `outcome: done · …` when the todo is `- [x]` with `done:` today (or the real Jira/PR done date if shown).
   - Preserve `carried: from …` on the line if it was already there.
   - Do **not** invent a new Top 5 membership or reorder unless running a full day/tomorrow focus pass.
3. Also append/update today’s `### Worked on` with what changed (e.g. `· addressed review comments`, or `· done: <weekday date> · <reason>` for completions — strikethrough on site).
4. Rebuild the site ([site.md](site.md)) and show the updated Top 5 / Worked on in chat + site per dual-output rules.

Applies after [todo.md](todo.md), [done.md](done.md), PR sync, and any other todo edit — not only `how's my day`.

### Content rules

- Short, scannable. Always **weekday + date** on human-facing dates.
- **Do** update `data/todos.md` for the mandatory open-PR + assigned-Jira sync (step 0). Update `data/meetings.md` for sync-todos people on their meeting weekday (or when asked to prep/sync).
- Omit absent metadata.
- If zero open todos and no agendas: still write/replace today’s section (empty state) + site; suggest `mini-me:todo: …` or `Name: topic`.

### Day section format (`data/focus.md`)

```markdown
## Tue 2026-12-08

status: open

### Top 5 — by due → priority

1. **<Project>** — <action summary> | due: 2026-12-08 | … | link: … | carried: from Mon 2026-12-07
2. **<Project>** — <new fill> | due: … | priority: … | title: … | link: …

### Open PRs

- 🔴 **<Project>** — <PR title> | link: … | status: needs-input | review: CHANGES_REQUESTED | merge: DIRTY | delta: review→CHANGES_REQUESTED; rebase needed
- 🟡 **<Project>** — <PR title> | link: … | status: in-progress | review: APPROVED | merge: CLEAN | delta: approved
- 🟡 **<Project>** — <PR title> | link: … | status: in-progress | review: REVIEW_REQUIRED | merge: BEHIND | delta: behind base

### Merged PRs

- 🟢 **<Project>** — <PR title> | link: … | status: merged | done: 2026-12-08
- *(or)* No PRs merged today

### Assigned Jiras

- **<Project>** — <summary> | jira: KEY-123 | link: https://<site>/browse/KEY-123 | due: 2026-12-19 | sprint: 298 | jira-status: In Progress | complete: 40% | delta: assigned
- **<Project>** — <summary> | jira: KEY-456 | link: https://<site>/browse/KEY-456 | due: 2026-12-12 | sprint: 298 | jira-status: Planning | complete: 0%
- *(or)* No open Jiras assigned in project keys

### Start reminders

- …

### Worked on

- **<Project>** — <item> · addressed review comments | link: …
- **<Project>** — <item> · done: Tue 2026-12-08 · PR merged | link: …
- **<Project>** — <item> · done: Tue 2026-12-08 · manual

### Meetings today

- CORENET team meeting (weekly)
- Aniket (weekly 1:1 · sync: todos)
  - Demo mini-me | link: …
  - …
```

- `status: open` until [end.md](end.md) closes the day (`status: ended`).
- `### Open PRs` + `### Merged PRs` + `### Assigned Jiras` are required on day snapshots after sync (and in week chat).
- `### Worked on` lists everything progressed that day; `· done:` lines render strikethrough on the site.
- Numbered top-5 lines must keep enough `link:` / `jira:` / title to match todos when end updates outcomes.
- Carried lines include `carried: from <Weekday YYYY-MM-DD>`.
- **No dues:** first line under Top 5 note `No due-date todos (…)` then list by priority (after carry).
- Week view (chat / temporary): header `Mon … → Fri …`, todo block, Open PRs, Merged PRs this week, Assigned Jiras, **Meetings this week** with agendas nested under each meeting (not stored as a week section in the log).
