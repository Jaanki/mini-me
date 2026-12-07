# mini-me:meeting

Capture talking points under a person or team meeting and keep agendas for the current week.

## Files

| File | Role |
|------|------|
| [meetings.md](../data/meetings.md) | This week’s agendas (people + team meetings) |
| [meeting-schedule.md](../data/meeting-schedule.md) | Recurring Mon–Fri cadence |

If `data/` files are missing, copy from [templates/](../templates/) first.

## Triggers

- `Name: <topic>` — e.g. `Alex: discuss rollout plan`
- `mini-me:meeting: Name: <topic>` / `meeting: Name: <topic>`
- `agenda for Name: <topic>` / `add to Name meeting: <topic>`
- **Today’s agenda:** `today's meeting` / `todays meeting` / `today’s meetings` / `mini-me:meeting: today` / `prep today's meetings`

Do **not** treat project todos (`mini-me:todo:`) or `remember:` as meetings. If the leading token matches a `##` section in `data/meetings.md` **or** looks like a person/meeting name before `:` (and is not a URL/Jira/todo command), use this workflow.

## Week header

On first write (or if the Week line is missing/stale past **Friday**), set:

```markdown
Week: Mon YYYY-MM-DD → Fri YYYY-MM-DD
```

using the current **Mon–Fri** work week ([dates.md](dates.md)). Do not wipe other sections when refreshing the week line unless the user asks for a clean week.

Named people/meetings on the schedule should have a `## Name` section ready for agenda bullets.

## Store workflow

1. Parse **Name** (before the first `:`) and **topic** (after). Trim. If topic empty, ask for it.
2. Normalize the section title: keep the user’s capitalization when creating; match existing headings case-insensitively.
3. Choose the subsection (see templates below). Default: `### Agenda`.
4. In `data/meetings.md`, after `<!-- entries below`…`-->`:
   - Ensure `## <Name>` exists.
   - Ensure the target `###` subsection exists.
   - Append: `- [ ] <Topic>` (sentence case OK); do not invent extra bullets.
5. Confirm briefly: person/meeting + subsection + bullet.

## Per-person templates

### 1:1 with todo sync (`sync: todos`)

If `data/meeting-schedule.md` marks a person with **`sync: todos`**, or their `##` section already has these headings, maintain:

| Subsection | Use for |
|------------|---------|
| `### Progress since last time` | Updates since the previous 1:1 |
| `### Planned for next week` | Plans for the coming week |
| `### Other talking points` | Anything else |

Routing for `Name: …` (replace Name with that person):

- `Name progress: …` / `Name: progress: …` / `Name since last time: …` → **Progress since last time**
- `Name next week: …` / `Name: plan: …` / `Name planned: …` → **Planned for next week**
- `Name: discuss: …` / `Name other: …` → **Other talking points**
- Infer when clear: past-tense / “done” / “shipped” → Progress; “will” / “next week” / “planning” → Planned; else → Other
- If ambiguous, ask which bucket (or default to Other)

### Sync Progress / Planned from todos

For each **`sync: todos`** person:

**Last 1:1 cutoff:** previous occurrence of their meeting weekday before today (if today is that weekday, use seven days ago). Work week Mon–Fri ([dates.md](dates.md)).

| Subsection | Auto sources |
|------------|--------------|
| **Progress since last time** | Completed todos (`- [x]` with `done:` on/after cutoff). Summarize: project + action (+ date + link/title). |
| **Planned for next week** | Open todos with `due:` / `start:` in **next** Mon–Fri week; plus forward-looking high-priority items. Rank like focus. Cap ~8. |
| **Other talking points** | Manual only |

Merge with manual bullets; dedup by link/title/action. When writing sync lines into `data/meetings.md`, use `| source: todo` or `| source: done` so refresh can replace those only.

**Triggers:** `Name: sync` / `prep Name` / `Name agenda from todos`; on focus **day** mode when today is that person’s meeting weekday, refresh auto lines before display.

### Default (everyone else)

```markdown
## Name

### Agenda

- [ ] …
```

## Today’s meeting (agenda in meetings.md)

1. Resolve **today**. Read the schedule; list meetings that are **on** today (cadence + anchors). If the schedule says no meetings that day → say so.
2. For each meeting today, ensure `## <Name>` in `data/meetings.md` (1:1 sync template vs `### Agenda`).
3. For each **`sync: todos`** person meeting today: run todo/done sync into Progress / Planned.
4. Confirm and **show today’s agendas**.

Covered items → `- [x]` in `data/meetings.md`. Follow-ups to track → `mini-me:todo:`.

## Done in a meeting

`discussed with Name: …` / `Name agenda done: …` → mark matching `- [ ]` → `- [x]`.

## Do not

- Put meeting topics in `data/todos.md` unless the user also asks for a todo.
- Use a separate meeting-notes file — agendas live in `data/meetings.md`.
- Create duplicate identical open bullets under the same section.
- Rewrite unrelated agendas.
- Flatten a sync-todos person’s three subsections into a single Agenda.
- Invent meetings on days the schedule marks empty (unless the user names one).
