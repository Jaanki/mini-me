# mini-me:QC (quarter check)

Answer exactly **two** questions:

1. What did I achieve in the **last** quarter?
2. What are my priorities for the **next** quarter?

## Triggers

- `mini-me:QC` / `mini-me:qc` / `QC` / `qc`
- `quarter check` / `quarterly check` / `quarter review`
- `what did I achieve last quarter` / `priorities for next quarter` (when both or either in a QC sense)

## Quarters

Use calendar quarters from [dates.md](dates.md). State the ranges in the reply (weekday optional; prefer `Q3 2026 (2026-07-01 → 2026-09-30)`).

Example (today Mon 2026-12-07 → in Q4 2026):

- Last = **Q3 2026**
- Next = **Q1 2027**

## Workflow

1. Resolve today → last quarter + next quarter windows.
2. **Light sync (recommended):** run [todo.md](todo.md) “Sync open PRs → todos” so open-PR priorities are current (skip forks). Do not run full end-day carry-forward.
3. Gather evidence (do not invent):

### Achievements (last quarter)

From [data/todos.md](../data/todos.md):

- Completed items `- [x]` with `done:` inside the last-quarter date range
- Especially 🟢 `status: merged` with `done:` in range

From GitHub (in-scope project repos only, same scope as todo sync):

```bash
gh search prs --author=@me --merged "<last-quarter-start>..<last-quarter-end>" --limit 50 --json url,title,repository,closedAt
```

Keep PRs matching [data/projects.md](../data/projects.md); skip forks. Dedup against todos.

From [data/meetings.md](../data/meetings.md) / memory (optional): **Progress** bullets for `sync: todos` people, or memories clearly about last-quarter outcomes — only if dated or obviously relevant; don’t force.

Group by project (from `data/projects.md`). Prefer short bullets: title + link/jira when present.

If almost empty: say so and suggest richer tracking (mark todos done, sync PRs) — still answer with whatever exists.

### Priorities (next quarter)

From `data/todos.md` open items (`- [ ]`):

1. 🔴 `needs-input` (unblock first)
2. 🟡 / open PRs still in flight
3. Items with `due:` or `start:` in the **next** quarter window
4. High `priority:` items without a date
5. Forward-looking work (e.g. unit-test lane, release/CVE themes) already on the list

Cap the list (~8–12); group by project. Include `jira:` / `link:` when present.

Optional: open Jiras assigned to the user in projects from `data/projects.md` with due in next quarter (Atlassian search) — only if quick; don’t block the reply on it.

4. **Do not** rewrite history into `data/todos.md` for QC unless the user asks to save the summary (then append a dated note under [data/memory.md](../data/memory.md) with tags `note, qc`).

## Output

```markdown
**QC** — as of Mon 2026-12-07

### 1. Achievements — last quarter (Q3 2026: 2026-07-01 → 2026-09-30)
**<Project>**
- …
*(or: No completed todos/merged PRs recorded for that window.)*

### 2. Priorities — next quarter (Q1 2027: 2027-01-01 → 2027-03-31)
**Unblock (🔴)**
- …
**In flight / planned**
- …
```

Keep it scannable. No lecture. Cite links/jiras inline.

## Do not

- Invent achievements or priorities not backed by todos / gh / meetings / memory.
- Use Sat–Sun work-week rules for quarter bounds (quarters are calendar dates).
- Dump the entire todo file — summarize and prioritize.
