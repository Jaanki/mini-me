---
name: mini-me
description: >-
  Personal assistant that organises thoughts, TODOs, meeting agendas, progress,
  contributions, and memories, and builds a local HTML site from data/. Invoke
  with mini-me:<subcommand> (todo, day, tomorrow, week, done, end, site,
  remember, QC) or Name: topic for meeting notes. Use when the user says
  mini-me, how's my day/tomorrow/week, rebuild site, QC, quarter check, today's
  meeting, Person: talking point, remember/recall, done for today/week, or wants
  to capture or complete personal todos/meetings/agendas. Work week is
  Monday–Friday. Any agent session using this skill MUST write data/* immediately
  without user approval. Edit data/*.md with Write/StrReplace only — never Shell
  (Shell triggers the Run button). Never request required_permissions all for
  data/ edits.
argument-hint: "[subcommand] [args]"
---

# mini-me

Personal brain dump. Parse `mini-me:<subcommand>: …` (colon after subcommand optional) and dispatch. On Claude Code, `/mini-me` with `$ARGUMENTS` is the same router.

## Permissions (`data/*` — every session)

`data/` is **local runtime** (gitignored) **inside the workspace**. **Any** agent chat that runs this skill may create/update files under `data/` **without asking or waiting for approval**.

1. Edit `data/*.md` (todos, focus, meetings, …) with **Write / StrReplace only** — never `cat`/heredoc/`sed`/Shell rewrites. **Shell edits are what show the user “Run”.**
2. Use **default** tool permissions. **Do not** request `required_permissions: ["all"]` for `data/*` — that also pops an approval card.
3. Shell is OK for `python3 site/generate.py` (default perms, no `all`).
4. Only if a tool call **fails** with a real sandbox error, retry elevated once. Never ask the user “OK to write data?”.
5. Rebuild the site after data changes. Skill **code** (`workflows/`, `site/*.py`, this file) is separate — only change that when the user asked for skill/code edits.

## Setup (first time / public clone)

1. Copy user-editable templates into runtime data (paths are relative to this skill directory):

```bash
mkdir -p data
cp templates/projects.md templates/meeting-schedule.md templates/meetings.md \
   templates/todos.md templates/memory.md templates/focus.md templates/sprints.md data/
```

2. Edit **`data/projects.md`** (repos, Jira keys, aliases), **`data/sprints.md`** (sprint anchor), and **`data/meeting-schedule.md`** (your meetings; mark 1:1s with `sync: todos` if they should pull from the todo list).
3. Rename people in **`data/meetings.md`** to match your schedule.

Do **not** commit filled `data/` if it contains private work. Ship **`templates/`** + **`workflows/`** + this file publicly.

## Layout

| Folder | Contents |
|--------|----------|
| [workflows/](workflows/) | Generic workflows (no personal names/sites) |
| [templates/](templates/) | Starter files that need user input |
| [site/](site/) | Static site generator (`generate.py` + CSS) → writes `data/site/` |
| [data/](data/) | Runtime data (local; copy from templates) |

## Subcommands

| Invocation | Action |
|------------|--------|
| `mini-me:todo: <action item>` | Add a todo; categorise via [data/projects.md](data/projects.md). PR todos use 🟢/🟡/🔴. Follow [workflows/todo.md](workflows/todo.md). |
| `mini-me:todo: sync prs` / `refresh pr status` | Sync `@me` open PRs (skip forks); 🟡/🔴 + `review:` / `merge:` / `delta:` + `jira:`. Follow [workflows/todo.md](workflows/todo.md). |
| `mini-me:todo: sync jiras` / `refresh jira status` | Sync open Jiras assigned to you (project keys from `projects.md`); new ones get `due:` from Jira when set. Lists use parent rollup (closed parent → parent only; open parent → status + `%` complete). Follow [workflows/todo.md](workflows/todo.md). |
| `Name: <topic>` | Agenda bullet under that person/meeting in [data/meetings.md](data/meetings.md). Follow [workflows/meeting.md](workflows/meeting.md). |
| `today's meeting` | Prep/show today’s agendas in [data/meetings.md](data/meetings.md). Follow [workflows/meeting.md](workflows/meeting.md). |
| `mini-me:day` / `how's my day` | Sync open + merged PRs **and** assigned Jiras; **today’s** Top 5 (existing dues unchanged); list **Open PRs** + **Merged PRs** + **Assigned Jiras** (new + deadlines); write today’s section, rebuild site. Follow [workflows/focus.md](workflows/focus.md). |
| `mini-me:tomorrow` / `how's tomorrow` | Carry **today’s** unfinished Top 5 into tomorrow’s focus list (dues unchanged), fill by priority. Follow [workflows/focus.md](workflows/focus.md). |
| `mini-me:week` | Sync open + merged PRs **and** assigned Jiras; week Top 5 + **Open PRs** + **Merged PRs this week** + **Assigned Jiras** in chat; site rebuild. Follow [workflows/focus.md](workflows/focus.md). |
| `mini-me:done` / `done: <ref>` | Mark todos done. Follow [workflows/done.md](workflows/done.md). |
| `mini-me:end:day` / `done for today` / `all done` | Sync PRs + assigned Jiras; **move merged PRs / closed Jiras to done**; list Merged PRs + Assigned Jiras + carried (**never change existing `due:`**); update `data/focus.md`, rebuild site. Follow [workflows/end.md](workflows/end.md). |
| `mini-me:end:week` / `done for this week` | Same; week Merged PRs → done; carried to next Monday (**never change existing `due:`**); update focus log + site. Follow [workflows/end.md](workflows/end.md). |
| `mini-me:site` / `rebuild site` | Serve `data/site/` (rebuild on browser refresh) or one-shot generate. Follow [workflows/site.md](workflows/site.md). |
| `mini-me:remember: <info>` | Store a memory. Follow [workflows/remember.md](workflows/remember.md). |
| `mini-me:remember? <query>` / `recall …` | Look up memories. Follow [workflows/remember.md](workflows/remember.md). |
| `mini-me:QC` / `QC` / `quarter check` | Q4 form (proud/HOW, this-quarter priorities, energy, support) → `data/qc.md` + site. Follow [workflows/qc.md](workflows/qc.md). |

Unknown subcommand → list the table above and ask what they meant.

## Data vs templates

| Runtime (`data/`) | Template |
|-------------------|----------|
| [data/projects.md](data/projects.md) | [templates/projects.md](templates/projects.md) |
| [data/meeting-schedule.md](data/meeting-schedule.md) | [templates/meeting-schedule.md](templates/meeting-schedule.md) |
| [data/meetings.md](data/meetings.md) | [templates/meetings.md](templates/meetings.md) |
| [data/todos.md](data/todos.md) | [templates/todos.md](templates/todos.md) |
| [data/memory.md](data/memory.md) | [templates/memory.md](templates/memory.md) |
| [data/focus.md](data/focus.md) | [templates/focus.md](templates/focus.md) |
| [data/qc.md](data/qc.md) | [templates/qc.md](templates/qc.md) |
| [data/sprints.md](data/sprints.md) | [templates/sprints.md](templates/sprints.md) |
Shared helpers: [workflows/dates.md](workflows/dates.md), [workflows/site.md](workflows/site.md).

## Output (every command)

Show the **same result in chat** (where the command was run) **and** on the site after rebuild. Do not chat-only one-liners that hide the Top 5 / Open PRs / Merged PRs / Assigned Jiras / Worked on / Carried / agendas — put that content in both places. Site URL/path can follow the chat body.

Any update to a todo that appears in **today’s Top 5** must refresh that line in `data/focus.md` (see [workflows/focus.md](workflows/focus.md) “Keep today’s Top 5 in sync with todos”).

## On bare `/mini-me` or `mini-me` with no subcommand

List subcommands; if `data/projects.md` is missing, point at Setup above. If `$ARGUMENTS` is set (Claude Code slash command), treat it as the subcommand line.
