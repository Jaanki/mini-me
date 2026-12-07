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
  Monday–Friday.
argument-hint: "[subcommand] [args]"
---

# mini-me

Personal brain dump. Parse `mini-me:<subcommand>: …` (colon after subcommand optional) and dispatch. On Claude Code, `/mini-me` with `$ARGUMENTS` is the same router.

## Setup (first time / public clone)

1. Copy user-editable templates into runtime data (paths are relative to this skill directory):

```bash
mkdir -p data
cp templates/projects.md templates/meeting-schedule.md templates/meetings.md \
   templates/todos.md templates/memory.md templates/focus.md data/
```

2. Edit **`data/projects.md`** (repos, Jira keys, aliases) and **`data/meeting-schedule.md`** (your meetings; mark 1:1s with `sync: todos` if they should pull from the todo list).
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
| `mini-me:todo: sync prs` / `refresh pr status` | Sync `@me` open PRs (skip forks); 🟡/🔴 + `jira:`. Follow [workflows/todo.md](workflows/todo.md). |
| `Name: <topic>` | Agenda bullet under that person/meeting in [data/meetings.md](data/meetings.md). Follow [workflows/meeting.md](workflows/meeting.md). |
| `today's meeting` | Prep/show today’s agendas in [data/meetings.md](data/meetings.md). Follow [workflows/meeting.md](workflows/meeting.md). |
| `mini-me:day` / `how's my day` | Sync PRs; **today’s** Top 5 (carry from yesterday if any; dues unchanged), write today’s section, rebuild site. Follow [workflows/focus.md](workflows/focus.md). |
| `mini-me:tomorrow` / `how's tomorrow` | Carry **today’s** unfinished Top 5 into tomorrow’s focus list (dues unchanged), fill by priority. Follow [workflows/focus.md](workflows/focus.md). |
| `mini-me:week` | Week Top 5 in chat + site rebuild (day log unchanged). Follow [workflows/focus.md](workflows/focus.md). |
| `mini-me:done` / `done: <ref>` | Mark todos done. Follow [workflows/done.md](workflows/done.md). |
| `mini-me:end:day` / `done for today` / `all done` | Sync PRs, mark merged done, roll linked todos to tomorrow; update `data/focus.md`, rebuild site. Follow [workflows/end.md](workflows/end.md). |
| `mini-me:end:week` / `done for this week` | Same sync; roll to next Monday; update focus log + site. Follow [workflows/end.md](workflows/end.md). |
| `mini-me:site` / `rebuild site` | Regenerate `data/site/` from all `data/*.md` and open the home page. Follow [workflows/site.md](workflows/site.md). |
| `mini-me:remember: <info>` | Store a memory. Follow [workflows/remember.md](workflows/remember.md). |
| `mini-me:remember? <query>` / `recall …` | Look up memories. Follow [workflows/remember.md](workflows/remember.md). |
| `mini-me:QC` / `QC` / `quarter check` | Last-quarter achievements + next-quarter priorities. Follow [workflows/qc.md](workflows/qc.md). |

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

Shared helpers: [workflows/dates.md](workflows/dates.md), [workflows/site.md](workflows/site.md).

## On bare `/mini-me` or `mini-me` with no subcommand

List subcommands; if `data/projects.md` is missing, point at Setup above. If `$ARGUMENTS` is set (Claude Code slash command), treat it as the subcommand line.
