# mini-me:todo

Handle `mini-me:todo: <action item>` (also accept `mini-me todo:` / bare action after the skill is already loaded).

## Files

| File | Role |
|------|------|
| [projects.md](../data/projects.md) | Project catalog + aliases (from [templates/projects.md](../templates/projects.md)) |
| [todos.md](../data/todos.md) | Persistent todo list |

If `data/projects.md` or `data/todos.md` is missing, copy from `templates/` and ask the user to fill projects.

## Atlassian

Resolve `cloudId` via `getAccessibleAtlassianResources` (do not hardcode a site). Use `getJiraIssue` with `view: "full"` when a Jira key is present.

### Field mapping (typical Jira)

| Want | Where |
|------|--------|
| title | `fields.summary` |
| due | `fields.duedate` (`YYYY-MM-DD`) |
| priority | `fields.priority.name` |
| severity | custom Severity field if present (name varies by site) |
| sprint (Jira name) | Sprint custom field if present (`state: active` preferred) — **informational only** |
| parent | `fields.parent.key` (or Epic Link custom field when that is how the site links stories) |
| jira-status | `fields.status.name` |
| complete | computed % — see **Parent Jira rollup** below |

Always also set local **`sprint: <N>`** from the calendar in [dates.md](dates.md) / [sprints.md](../data/sprints.md) (due → done → start → today). Do not replace the calendar number with a mismatched Jira sprint name.

Omit empty fields. If the MCP call fails, still save the todo with `jira:` / `link:` and note the failure briefly.

### Parent Jira rollup (focus / end / QC lists)

Applies whenever **listing** Jiras on focus, end, or QC (Assigned Jiras, done inventories, priority Jira bullets) — not only assigned sync.

1. For each issue, resolve **parent** (`fields.parent.key` / Epic Link). Issues with no parent list as themselves.
2. **Group** issues that share a parent.
3. Fetch the parent (`getJiraIssue`, `view: "full"` or `"evidence"`).
4. **Parent Closed / Done** (`statusCategory` done or Closed/Done/Resolved/… per [done.md](done.md) Mode 3):
   - **List only the parent** (one bullet). Do **not** enumerate children / sub-tasks / CVE clones under it in that list.
   - Chat/site: parent key + summary + `jira-status:` + `done:` when known. Omit per-child lines.
5. **Parent still open**:
   - **List the parent** (preferred) with:
     - `jira-status: <status.name>`
     - `complete: <N>%` — children done ÷ children total (see below)
   - Optionally note `children: <done>/<total>` in `notes:` — do not dump every child unless the user asks.
6. **Completion %** (integer 0–100):
   - Children via JQL: `parent = <KEY>` (and Epic Link = KEY if that field is used on the site).
   - `done` = child `statusCategory` is `done` (or Closed/Done/Resolved/…).
   - `complete: N%` = `round(100 * done / total)` when `total > 0`.
   - No children → omit `complete:` (or `complete: 0%` only if you explicitly checked and found zero children — prefer omit).
   - Closed parent → listing is parent-only; `%` optional (`complete: 100%` OK when children all done / parent done).
7. **Todos:** actionable assigned **children** may still live in `todos.md` for Top 5 work. **Lists** (Assigned Jiras / QC Jira sections) always apply this rollup. When syncing a new child whose **parent is closed**, prefer a single completed/open parent bullet over adding every sibling.

```markdown
- **CORENET** — Rebase Kube version to 1.37 … | jira: CORENET-7450 | link: … | jira-status: Closed | complete: 100%
- **CORENET** — Rebase Kube version to 1.38 … | jira: CORENET-7792 | link: … | jira-status: Planning | complete: 0% | due: …
```

## GitHub (PRs & issues)

```bash
gh pr view <N> --repo <owner>/<repo> --json title,url,state,reviewDecision,statusCheckRollup,mergeStateStatus,closingIssuesReferences,body,reviews,reviewRequests
gh pr checks <N> --repo <owner>/<repo> --required
```

Store `title:`. Set coloured `status:` per below. Also store review / merge metadata (and `delta:` on sync) per **PR status fields**.

### PR ↔ issue = one todo

If a GitHub **PR** and **issue** are linked (either direction), store **one** open bullet — never two.

**Discover links:**

- PR → issue: `closingIssuesReferences` from `gh pr view`; also `Fixes` / `Closes` / `Resolves` `#N` (or full issue URLs) in the PR body/title.
- Issue → PR: open PRs that reference the issue the same way; or an existing todo already has matching `issue:` / `link:`.

**Store:**

| Field | Value |
|-------|--------|
| `link:` | PR URL (preferred when both exist) |
| `issue:` | Issue URL |

```markdown
- [ ] 🔴 status: needs-input | title: <PR or issue title> | link: https://github.com/<org>/<repo>/pull/N | issue: https://github.com/<org>/<repo>/issues/M
```

**Dedupe on sync / add:** if an open todo already has the same PR `link:` or same `issue:` URL (or number in that repo), **merge** into that bullet (keep richer title/status/due; set both `link:` and `issue:`). Delete the duplicate bullet. Do not invent issue links.

### Status colours (markdown)

| Emoji | `status:` | Meaning |
|-------|-----------|---------|
| 🟢 | `merged` | PR merged (`- [x]` + `done:`) |
| 🟡 | `in-progress` | Open PR, no blocking input needed |
| 🔴 | `needs-input` | Required CI failing and/or `CHANGES_REQUESTED` / review needs author |

**🔴 when:**

- `gh pr checks … --required` lists a **fail** (ignore `no required checks reported…` — that is not red)
- Optional-only failures (`UNSTABLE`) → **not** red
- `reviewDecision` is `CHANGES_REQUESTED`
- `mergeStateStatus` is `DIRTY` (conflicts / rebase needed)

Otherwise open → 🟡. Merged → 🟢 via [done.md](done.md).

### PR status fields

On every PR view / sync, store (omit when empty / unknown):

| Field | Source | Values to store |
|-------|--------|-----------------|
| `review:` | `reviewDecision` | `APPROVED` · `CHANGES_REQUESTED` · `REVIEW_REQUIRED` · `NONE` |
| `merge:` | `mergeStateStatus` | `CLEAN` · `DIRTY` · `BEHIND` · `BLOCKED` · `DRAFT` · `UNSTABLE` · `HAS_HOOKS` · `UNKNOWN` · … |
| `delta:` | computed vs previous todo line | short change list (see Sync) |

**Human labels (chat / Open PRs):**

| Condition | Say |
|-----------|-----|
| `review: CHANGES_REQUESTED` | reviews requested / changes requested |
| `review: APPROVED` | approved |
| `review: REVIEW_REQUIRED` | awaiting review |
| `merge: DIRTY` | rebase needed (conflicts) |
| `merge: BEHIND` | behind base (update/rebase) |
| `reviewRequests` non-empty | reviews requested (from `<logins>`) |

Do not invent approvals — only store what GitHub returns.

### Link Jira ↔ PR

**PR → Jira:** from title, body, and head commit subject only. Build the key pattern from `jiras:` entries in `data/projects.md` (e.g. projects `PROJ`, `OTHER` → `\b((?:PROJ|OTHER)-[0-9]+)\b`). Reject version false-positives (`PROJ-5.0`). Prefer title / `Fixes` / `Closes` / `Jira` lines. Store `jira: KEY-123`.

**Jira → PR:** `gh search prs --author=@me --state=open "<KEY>"` then attach in-scope PR `link:` when found.

Do not invent links.

## Sync open PRs → todos

**Always run** on focus (day/week) and end (day/week). Also: `sync open prs` / `refresh pr status`.

```bash
gh search prs --author=@me --state=open --limit 50 --json url,title,repository
```

**Scope:** repos matching `data/projects.md` only.

**Skip forks:** personal forks and any PR whose repository is a fork. Head-on-fork into upstream (URL on upstream org) is in scope.

For each in-scope PR:

1. `gh pr view` with the JSON fields above (include `reviews`, `reviewRequests`).
2. Read the **existing** open todo (if any) for that `link:` — note prior `status:`, `review:`, `merge:`.
3. Set 🟡/🔴, `title:`, `link:`, `review:`, `merge:`, optional `jira:` / `issue:`, and **`sprint:`** from [sprints.md](../data/sprints.md) (due → done → start → today).
4. Compute **`delta:`** (replace prior delta; omit if nothing changed and not newly added):

   | Change | `delta:` fragment |
   |--------|-------------------|
   | New open PR not in todos | `opened` |
   | `review:` changed | `review→APPROVED` / `review→CHANGES_REQUESTED` / … |
   | First time `APPROVED` | `approved` (ok with `review→APPROVED`) |
   | `merge:` → `DIRTY` | `rebase needed` |
   | `merge:` → `BEHIND` | `behind base` |
   | `merge:` left `DIRTY`/`BEHIND` → `CLEAN` | `conflicts cleared` / `caught up` |
   | `status:` 🟡→🔴 or 🔴→🟡 | `status→needs-input` / `status→in-progress` |
   | New pending `reviewRequests` | `reviews requested` |

   Join fragments with `; ` (e.g. `delta: review→CHANGES_REQUESTED; rebase needed`).
5. Add or update open bullets (merge with linked-issue todos per **PR ↔ issue** above). No “Merge” action text.
6. After updates, sync any matching lines in **today’s Top 5** ([focus.md](focus.md)). On day/week focus and end, also write **Open PRs** / **Merged PRs** ([focus.md](focus.md)).

```markdown
- [ ] 🟡 status: in-progress | title: <PR title> | link: <url> | review: REVIEW_REQUIRED | merge: CLEAN | issue: <issue-url> | jira: <KEY>
- [ ] 🔴 status: needs-input | title: <PR title> | link: <url> | review: CHANGES_REQUESTED | merge: DIRTY | delta: review→CHANGES_REQUESTED; rebase needed
```

## Sync merged PRs → done

**Always run** on focus (day/week) and end (day/week), after (or with) open-PR sync. Also when end day/week asks to move merges to done.

**Windows:**

| Mode | `merged:` search window |
|------|-------------------------|
| Day / end day | **Today** (`YYYY-MM-DD..YYYY-MM-DD`) |
| Week / end week | This work week **Mon→today** (or Mon→Fri on end week) |

```bash
gh search prs --author=@me --merged --merged-at="<start>..<end>" --limit 50 --json url,title,repository,closedAt
# confirm each hit:
gh pr view <N> --repo <owner>/<repo> --json state,mergedAt,closedAt,title,url
```

**Scope / skip forks:** same as open-PR sync (`data/projects.md` only; skip personal forks).

For each in-scope merged PR:

1. Find open todo with matching `link:` (or linked `issue:`) → mark **done** per [done.md](done.md): `- [x]`, 🟢 `status: merged`, `done:` from `mergedAt` (ISO day), clear stale `delta:` / in-progress `review:`/`merge:` or leave as historical.
2. If no todo exists yet, **add** a completed bullet under the right project (title + `link:` + 🟢 `status: merged` + `done:`) so Merged PRs / Worked on can cite it — do not invent dues.
3. Collect the list for focus **`### Merged PRs`** (day or week chat) and for end **Worked on** (`· done: <weekday date> · PR merged`).

```markdown
- [x] 🟢 status: merged | title: <PR title> | link: <url> | done: YYYY-MM-DD
```

If none merged in the window: still emit `### Merged PRs` with `No PRs merged <today / this week>` when focus/end requires that section.

## Sync assigned Jiras → todos

**Always run** on focus (day/week) and end (day/week), after (or with) PR sync. Also: `sync jiras` / `refresh jira status` / `sync assigned jiras`.

Resolve `cloudId` via `getAccessibleAtlassianResources`. Build the project list from every `jiras:` entry in `data/projects.md` (e.g. `CORENET`, `ACM`, `OCPBUGS`). Do **not** hardcode site IDs or project keys.

```
assignee = currentUser() AND resolution = EMPTY AND project in (<keys from projects.md>)
```

Use `searchJiraIssuesUsingJql` (fields: summary, duedate, priority, status, issuetype; enough to map per **Field mapping**). Cap reasonably (e.g. 50); if truncated, note it in chat.

Browse URL: `{site}/browse/{KEY}` from the Atlassian resource URL (not invented hosts).

For each hit:

1. Dedupe against open todos with the same `jira:` key (or browse `link:`). Prefer one bullet — merge into an existing PR todo that already has that `jira:` rather than adding a second line.
2. **New** (no open todo yet) → add under the matching project section:
   - `title:` from summary
   - `jira: KEY` + `link:` browse URL
   - **`due:` from `fields.duedate`** when present — apply [dates.md](dates.md) weekend shift; **always list the deadline** in chat / `### Assigned Jiras`
   - If Jira has no duedate → omit `due:` and say `no due date` when calling out the new item
   - `priority:` when present and not Undefined/None
   - `sprint: <N>` from [sprints.md](../data/sprints.md) (due → done → start → today)
   - `delta: assigned`
3. **Existing** open todo with that `jira:`:
   - Refresh `title:` from summary when useful
   - **`due:` rules (hard):**
     - If the todo **already has** `due:` → **leave it unchanged** (do not overwrite from Jira)
     - If the todo has **no** `due:` and Jira has `duedate` → set `due:` (weekend-shifted) so the deadline is stored — this is fill, not a rewrite
   - Refresh `sprint:` from the calendar when due/start/done/today basis changes or `sprint:` is missing
   - Clear stale `delta: assigned` on later syncs unless newly seen this run
4. Categorise via `data/projects.md` (`jiras:` / name). Else **Misc**.

**Closed / done while assigned sync runs:** for every **remaining** open todo that has `jira:` / a Jira browse `link:` and did **not** appear in the open-assigned search, call `getJiraIssue` (`view: "full"`) and mark done per [done.md](done.md) Mode 3 when Closed/Done. Do not invent completions.

```markdown
- [ ] title: <summary> | jira: KEY-123 | link: https://<site>/browse/KEY-123 | due: YYYY-MM-DD | sprint: 298 | delta: assigned
- [ ] 🟡 status: in-progress | title: <PR title> | link: <pr-url> | jira: KEY-123 | due: YYYY-MM-DD | sprint: 298
```

On focus/end, emit **`### Assigned Jiras`** ([focus.md](focus.md)): apply **Parent Jira rollup** to the open in-scope assigned set (project-prefixed). Sort: `delta: assigned` first, then earliest `due:` (no-due last). For open parents include `jira-status:` + `complete: N%`. Chat must call out **new** assignments with weekday+date deadline (or `no due date`), `sprint:`, and parent status/% when rolled up.

## Workflow

1. Parse action after `mini-me:todo:`. Empty → ask.
2. Extract start / due / links / Jira / GitHub (see prior skill rules); apply [dates.md](dates.md) weekend shift on `due:`.
3. Enrich via Jira MCP and/or `gh`; set colours and `jira:`.
4. Set **`sprint: <N>`** per [dates.md](dates.md) / [sprints.md](../data/sprints.md) (due → done → start → today; interpolate/extrapolate from the anchor).
5. Categorise using `data/projects.md` (name, aliases, repos, jiras). Else **Misc**.
6. Append to `data/todos.md` after the entries marker. `status:` + emoji first when present.
7. If this todo (or an updated existing one) is already in **today’s Top 5**, refresh that focus line per [focus.md](focus.md) “Keep today’s Top 5 in sync with todos”, then rebuild the site.
8. Confirm in chat (+ site if focus changed) with weekday+date for human-facing dates.

## Format in data/todos.md

```markdown
- [ ] 🟡 status: in-progress | title: <heading> | link: <pr-url> | review: REVIEW_REQUIRED | merge: CLEAN | jira: <KEY> | due: … | sprint: 298
- [ ] 🔴 status: needs-input | title: <heading> | link: <pr-url> | review: CHANGES_REQUESTED | merge: DIRTY | delta: rebase needed | issue: <issue-url> | sprint: 298
- [x] 🟢 status: merged | title: <heading> | link: <pr-url> | done: YYYY-MM-DD | sprint: 298
- [ ] <action summary> | due: YYYY-MM-DD | sprint: 298
```

In HTML / chat: show **PR#N** and **issue#M** as separate hyperlinks (from `link:` / `issue:`), not raw URLs as the only label.

## Do not

- Hardcode org names, Jira projects, or Atlassian site IDs — read `data/projects.md` / MCP resources.
- Default action text to “Merge”.
- Track fork-hosted PRs.
- Invent metadata (including inventing `due:` when Jira has no `duedate`).
- Overwrite an existing todo `due:` during assigned-Jira sync (fill only when missing).
- Mark done here — use [done.md](done.md) (except the closed-Jira pass inside **Sync assigned Jiras**).
