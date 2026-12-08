# mini-me:done

Mark open todos as completed in [todos.md](../data/todos.md).

## Triggers

- `mini-me:done` / `mini-me:done: <ref or text>`
- `done: <ref or text>` / `done <ref>`
- `mark … done` / `I finished …` / `that's done` (when clearly about a todo)

For **done for today / this week**, **all done**, or **end the day / week**, use [end.md](end.md) instead (sync + carry forward). Do **not** mark every todo complete on “all done”.

## Mark complete

1. Change `- [ ]` → `- [x]` on matching lines. Keep other metadata. Do not delete the line.
2. Set **`done: YYYY-MM-DD`** (the day the work finished). Prefer, in order:
   - User-stated completion date if they gave one
   - PR: date from `mergedAt` (merged) or `closedAt` if available; else today
   - Jira: **always** take the issue’s resolution / closed date from Jira (see Mode 3) — **never** default to today when that date is available
   - Manual with no date → **today**
3. Set colour/status for completed PR todos: **🟢 `status: merged`** when the PR was merged; otherwise drop in-progress/needs-input colour (or leave a plain done line). See [todo.md](todo.md) Status colours.
4. If `done:` already exists, leave it unless the user overrides.
5. When confirming to the user, echo weekday + date (e.g. `done: Fri 2026-12-04`); store ISO in `data/todos.md`.
6. Append/update today’s `### Worked on` in `data/focus.md` with the item and `· done: <weekday date> · <reason>` (strikethrough on site). A Jira closed last week still gets `- [x]` + the real `done:` date, but must **not** appear under today’s Worked on unless the work/close happened today.
7. If the marked todo is in **today’s Top 5**, update that focus line (`outcome: done · …`, status) per [focus.md](focus.md) “Keep today’s Top 5 in sync with todos”, rebuild the site, and show the update in chat + site.

If a linked PR is still **OPEN** during a sync, do **not** mark done — refresh 🟡 / 🔴 per [todo.md](todo.md) (CI + reviews). Still sync Top 5 if colours/metadata changed.
## Modes

### 1. Manual (user said it's done)

1. Read `data/todos.md` open items (`- [ ]`).
2. Match the user's ref against action text, `title:`, `link:`, Jira keys, or PR/issue URLs (case-insensitive substring / key equality).
3. If **one** clear match → mark it done and confirm.
4. If **several** matches → list them briefly and ask which (unless the user said "all of these" / every match is obviously intended).
5. If **none** → say so; do not invent a todo just to mark it done.

### 2. Linked PR / GitHub issue closed or merged

When the user runs bare `mini-me:done` / `done` **or** asks to sync completions, scan open todos whose `link:` contains a GitHub PR or issue:

```bash
gh pr view <N> --repo <owner>/<repo> --json state,mergedAt,closedAt,title,url
# or
gh issue view <N> --repo <owner>/<repo> --json state,closedAt,title,url
```

Mark done when:

- PR `state` is `MERGED` or `CLOSED` — use `mergedAt` or `closedAt` for `done:`
- Issue `state` is `CLOSED` — use `closedAt` for `done:`

### 3. Jira closed

For open todos with a Jira key in `link:` / `jira:` / the bullet, call `getJiraIssue` with `view: "full"` (see [todo.md](todo.md) Atlassian section).

Mark done when status is a done-category / closed-like name, e.g. (case-insensitive): `Closed`, `Done`, `Resolved`, `Verified`, `Release Pending`, or `fields.status.statusCategory.key == "done"`.

**`done:` date from Jira (required):** use the calendar day of the first available field, in this order (UTC→local date OK; store ISO):

1. `fields.resolutiondate`
2. `fields.statuscategorychangedate` (when statusCategory is already `done`)
3. Changelog: latest transition **into** a done-category status → that change’s timestamp
4. Only if none of the above exist → **today**, and note in the reply that Jira had no resolution date

Do **not** use bare `fields.updated` unless it is the only timestamp and you verified the issue entered Done on that day (updated bumps on comments/edits). Prefer resolution / status-category change / changelog.

### 4. Combined scan

Bare `mini-me:done` with no argument:

1. Run PR/issue + Jira checks on all open linked todos.
2. Mark every auto-detected completion.
3. Summarize what was marked (and any check failures). If nothing newly done, say so.

## Output

Brief list of marked items (project + action + `done: <weekday YYYY-MM-DD>` + why: manual / PR merged / Jira Closed / …). No lecture.

Example stored line:

```markdown
- [x] Check the status | title: … | link: https://github.com/…/pull/91 | due: 2026-12-05 | done: 2026-12-04
```

## Do not

- Un-complete items (`[x]` → `[ ]`) unless the user explicitly asks to reopen.
- Mark todos done from Slack/mail/Prow links alone (no completion signal).
- Rewrite unrelated todos or strip metadata.
