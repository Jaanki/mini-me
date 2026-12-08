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
| sprint | Sprint custom field if present (`state: active` preferred) |

Omit empty fields. If the MCP call fails, still save the todo with `jira:` / `link:` and note the failure briefly.

## GitHub (PRs & issues)

```bash
gh pr view <N> --repo <owner>/<repo> --json title,url,state,reviewDecision,statusCheckRollup,mergeStateStatus,closingIssuesReferences,body
gh pr checks <N> --repo <owner>/<repo> --required
```

Store `title:`. Set coloured `status:` per below.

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

Otherwise open → 🟡. Merged → 🟢 via [done.md](done.md).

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

For each in-scope PR: set 🟡/🔴, `title:`, `link:`, optional `jira:` / `issue:`; add or update open bullets (merge with linked-issue todos per **PR ↔ issue** above). No “Merge” action text. After updates, sync any matching lines in **today’s Top 5** ([focus.md](focus.md)).

```markdown
- [ ] 🟡 status: in-progress | title: <PR title> | link: <url> | issue: <issue-url> | jira: <KEY>
```

## Workflow

1. Parse action after `mini-me:todo:`. Empty → ask.
2. Extract start / due / links / Jira / GitHub (see prior skill rules); apply [dates.md](dates.md) weekend shift on `due:`.
3. Enrich via Jira MCP and/or `gh`; set colours and `jira:`.
4. Categorise using `data/projects.md` (name, aliases, repos, jiras). Else **Misc**.
5. Append to `data/todos.md` after the entries marker. `status:` + emoji first when present.
6. If this todo (or an updated existing one) is already in **today’s Top 5**, refresh that focus line per [focus.md](focus.md) “Keep today’s Top 5 in sync with todos”, then rebuild the site.
7. Confirm in chat (+ site if focus changed) with weekday+date for human-facing dates.

## Format in data/todos.md

```markdown
- [ ] 🟡 status: in-progress | title: <heading> | link: <pr-url> | jira: <KEY> | due: …
- [ ] 🔴 status: needs-input | title: <heading> | link: <pr-url> | issue: <issue-url>
- [x] 🟢 status: merged | title: <heading> | link: <pr-url> | done: YYYY-MM-DD
- [ ] <action summary> | due: YYYY-MM-DD
```

In HTML / chat: show **PR#N** and **issue#M** as separate hyperlinks (from `link:` / `issue:`), not raw URLs as the only label.

## Do not

- Hardcode org names, Jira projects, or Atlassian site IDs — read `data/projects.md` / MCP resources.
- Default action text to “Merge”.
- Track fork-hosted PRs.
- Invent metadata.
- Mark done here — use [done.md](done.md).
