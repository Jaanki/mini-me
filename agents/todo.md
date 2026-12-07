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
gh pr view <N> --repo <owner>/<repo> --json title,url,state,reviewDecision,statusCheckRollup,mergeStateStatus
gh pr checks <N> --repo <owner>/<repo> --required
```

Store `title:`. Set coloured `status:` per below.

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

For each in-scope PR: set 🟡/🔴, `title:`, `link:`, optional `jira:`; add or update open bullets. No “Merge” action text.

```markdown
- [ ] 🟡 status: in-progress | title: <PR title> | link: <url> | jira: <KEY>
```

## Workflow

1. Parse action after `mini-me:todo:`. Empty → ask.
2. Extract start / due / links / Jira / GitHub (see prior skill rules); apply [dates.md](dates.md) weekend shift on `due:`.
3. Enrich via Jira MCP and/or `gh`; set colours and `jira:`.
4. Categorise using `data/projects.md` (name, aliases, repos, jiras). Else **Misc**.
5. Append to `data/todos.md` after the entries marker. `status:` + emoji first when present.
6. Confirm briefly with weekday+date for human-facing dates.

## Format in data/todos.md

```markdown
- [ ] 🟡 status: in-progress | title: <heading> | link: <pr-url> | jira: <KEY> | due: …
- [ ] 🔴 status: needs-input | title: <heading> | link: <pr-url>
- [x] 🟢 status: merged | title: <heading> | link: <pr-url> | done: YYYY-MM-DD
- [ ] <action summary> | due: YYYY-MM-DD
```

## Do not

- Hardcode org names, Jira projects, or Atlassian site IDs — read `data/projects.md` / MCP resources.
- Default action text to “Merge”.
- Track fork-hosted PRs.
- Invent metadata.
- Mark done here — use [done.md](done.md).
