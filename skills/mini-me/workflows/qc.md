# mini-me:QC (quarter check)

Run a quarterly check-in from todos / gh / meetings / memory. Persist the write-up under [data/qc.md](../data/qc.md) and show it in **chat + site**.

## Triggers

- `mini-me:QC` / `mini-me:qc` / `QC` / `qc`
- `quarter check` / `quarterly check` / `quarter review`
- `Q4 QC` / `QC for Q4` (or Q1/Q2/Q3) — use that quarter’s form below

## Quarters

Use calendar quarters from [dates.md](dates.md). State ranges in the reply (e.g. `Q4 2026 (2026-10-01 → 2026-12-31)`).

### Named Qn QC (primary rule)

**`Q4 QC` / `QC for Q4`** (same pattern for Q1–Q3):

| Form label | Window |
|------------|--------|
| **Past quarter** (proud / look-back) | The **named** quarter — e.g. **Q4 2026** |
| **Next quarter** (priorities) | The **following** quarter — e.g. **Q1 2027** |

So **Q4 QC** = past **Q4**, next **Q1** (not “previous calendar quarter = Q3”).

Default bare `QC` / `quarter check` with no quarter named: treat as QC for the **current** calendar quarter (same past = this Qn, next = Qn+1).

## Q4 form questions (use these when in Q4 / user asks Q4 QC)

Answer **all four** (map company wording “last / this” → past / next as above):

1. **What accomplishments are you most proud of last quarter?** → fill for **past quarter (Q4)**. Reflect not only on **WHAT** you’ve accomplished but also on **HOW** you’ve accomplished it.
2. **What are your top priorities for this quarter?** → fill for **next quarter (Q1)**.
3. **What is the most enjoyable / least enjoyable part of your job**, or what **gives you energy / takes your energy away**?
4. **What support do you need to be successful?** How can your manager help you?

## Workflow

1. Resolve named/current Qn → **past** = that Qn, **next** = Qn+1 (and label the QC, e.g. `Q4 2026 check-in`).
2. **Light sync (recommended):** [todo.md](todo.md) “Sync open PRs → todos” (skip forks). No end-day carry-forward.
3. Gather evidence (do **not** invent):

### Q1 — Proud accomplishments (past quarter) — WHAT + HOW

Past-quarter look-back has **two buckets** (both required):

**A. Closed / done in the past quarter**

From [data/todos.md](../data/todos.md): `- [x]` with `done:` in the **past** quarter; especially 🟢 merged.

From GitHub (in-scope repos only):

```bash
gh search prs --author=@me --merged "<past-quarter-start>..<past-quarter-end>" --limit 50 --json url,title,repository,closedAt
```

Skip forks; match [data/projects.md](../data/projects.md); dedup against todos.

**B. Started and/or still in-progress in the past quarter**

From open todos (`- [ ]`) that belong to the past quarter:

- `start:` in the past quarter, **or**
- `status: in-progress` / `needs-input` / open PR with activity in that window, **or**
- explicit Worked-on / notes showing work started that quarter

List them under a clear subheading (e.g. **Started / in progress (carry to next quarter)**). Include title + link/jira/issue. These are still accomplishments/progress for the past quarter — not only closed work.

Optional: [data/meetings.md](../data/meetings.md) Progress / [data/memory.md](../data/memory.md) if clearly about that window.

Group by project. For each theme, note **WHAT** (outcome + link) and **HOW** (process: automation, analysis, collaboration, skill-building) when evidence supports it.

**Jira inventories (done or open):** always apply [todo.md](todo.md) **Parent Jira rollup**:
- Parent **Closed/Done** → list **only the parent** (do not enumerate every child/CVE/sub-task under it).
- Parent **open** → list the parent with **`jira-status:`** and **`complete: N%`** (children done/total).
- No parent → list the issue itself.

If mid-quarter and stamps are sparse, say so; do **not** substitute a different calendar quarter’s work as “past” without labeling it clearly as context only.

### Q2 — Top priorities (next quarter)

**Carry first:** every **started / in-progress** item from §1 bucket B that is still open → list in next-quarter priorities with `carried: from Qn` (the past quarter label). Do not drop them.

Then fill from remaining open todos (`- [ ]`):

1. 🔴 `needs-input` (not already carried)
2. 🟡 / open PRs
3. `due:` / `start:` that land in **next** quarter
4. High `priority:` without a date
5. Forward-looking themes already on the list

Cap ~8–12 themes (carried items may expand the list; group tightly). Keep `link:` / `jira:` / `issue:` + **titles**. For Jira-backed items, apply **Parent Jira rollup** (closed parent → parent only; open parent → status + `%` complete).

### Q3 — Enjoyable / least enjoyable (energy)

Only from logged evidence (Worked on, meetings talking points, memory notes, recurring friction themes such as CI policy / review loops / release-skill incidents). Do **not** invent feelings. Phrase as “From what you’ve logged: …”.

### Q4 — Support / manager help

Derive from 🔴 blockers, org/policy notes in meetings, explicit asks you’ve logged (e.g. peer prioritisation), and 1:1 topics — still evidence-backed.

4. **Write** the full answer to [data/qc.md](../data/qc.md):
   - Ensure file exists (copy from [templates/qc.md](../templates/qc.md) if missing).
   - **Prepend** a new `## Q4 2026 check-in — <Weekday YYYY-MM-DD>` (or the named quarter) section after `<!-- entries below … -->` (newest first). Do not delete older QC sections.
5. Rebuild the site ([site.md](site.md)) so `qc.html` updates; dual-output the same body in **chat**.

## Output shape (`data/qc.md` section)

```markdown
## Q4 2026 check-in — Tue 2026-12-15

Past quarter: Q4 2026 (2026-10-01 → 2026-12-31)  
Next quarter: Q1 2027 (2027-01-01 → 2027-03-31)

### 1. Proud accomplishments (past quarter = Q4) — WHAT + HOW

#### Closed / done in Q4
…

#### Started / in progress in Q4 (carry to Q1)
…

### 2. Top priorities (next quarter = Q1)

Carried from Q4 started/in-progress (still open):
…

### 3. Enjoyable / least enjoyable (energy)
…

### 4. Support needed / how manager can help
…
```

Keep it scannable. Cite links/jiras inline.

**Always include the heading (title/summary)** for every Jira, PR, and GitHub issue — not bare keys or URLs. Prefer `title: … | link: …` / `jira: KEY — <summary> | link: …` / `#N — <title> | link: …`. Pull titles from `todos.md` (`title:`), `gh pr/issue view`, or Jira summary; never invent.

## Do not

- Invent achievements, priorities, feelings, or support asks not backed by data.
- Treat **Q4 QC** as past=Q3 / priorities=Q4 — past is the **named** quarter; priorities are the **next** quarter.
- Use weekend due-shift rules for quarter bounds (quarters are calendar dates).
- Dump the entire todo file.
- List every child/CVE/sub-task under a **closed** parent — list the parent only ([todo.md](todo.md) Parent Jira rollup).
- Overwrite prior QC sections in `data/qc.md`.
