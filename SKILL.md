---
name: mini-me
description: >-
  Personal assistant that organises thoughts, TODOs, meeting agendas, progress,
  contributions, and memories. Invoke with mini-me:<subcommand> (todo, day, week,
  done, end, remember, QC) or Name: topic for meeting notes. Use when the user
  says mini-me, how's my day/week, QC, quarter check, today's meeting, Person:
  talking point, remember/recall, done for today/week, or wants to capture or
  complete personal todos/meetings/agendas. Work week is Monday–Friday.
---

# mini-me

Personal brain dump. Parse `mini-me:<subcommand>: …` (colon after subcommand optional) and dispatch.

## Setup (first time / public clone)

1. Copy user-editable templates into runtime data:

```bash
mkdir -p data
cp templates/projects.md templates/meeting-schedule.md templates/meetings.md \
   templates/todos.md templates/memory.md data/
```

2. Edit **`data/projects.md`** (repos, Jira keys, aliases) and **`data/meeting-schedule.md`** (your meetings; mark 1:1s with `sync: todos` if they should pull from the todo list).
3. Rename people in **`data/meetings.md`** to match your schedule.

Do **not** commit filled `data/` if it contains private work. Ship **`templates/`** + **`agents/`** + this file publicly.

## Layout

| Folder | Contents |
|--------|----------|
| [agents/](agents/) | Generic workflows (no personal names/sites) |
| [templates/](templates/) | Starter files that need user input |
| [data/](data/) | Runtime data (local; copy from templates) |

## Subcommands

| Invocation | Action |
|------------|--------|
| `mini-me:todo: <action item>` | Add a todo; categorise via [data/projects.md](data/projects.md). PR todos use 🟢/🟡/🔴. Follow [agents/todo.md](agents/todo.md). |
| `mini-me:todo: sync prs` / `refresh pr status` | Sync `@me` open PRs (skip forks); 🟡/🔴 + `jira:`. Follow [agents/todo.md](agents/todo.md). |
| `Name: <topic>` | Agenda bullet under that person/meeting in [data/meetings.md](data/meetings.md). Follow [agents/meeting.md](agents/meeting.md). |
| `today's meeting` | Prep/show today’s agendas in [data/meetings.md](data/meetings.md). Follow [agents/meeting.md](agents/meeting.md). |
| `mini-me:day` / `mini-me:week` | Sync open PRs, then top 5 todos + meetings + agendas. Follow [agents/focus.md](agents/focus.md). |
| `mini-me:done` / `done: <ref>` | Mark todos done. Follow [agents/done.md](agents/done.md). |
| `mini-me:end:day` / `done for today` / `all done` | Sync PRs, mark merged done, roll open linked todos to tomorrow. Follow [agents/end.md](agents/end.md). |
| `mini-me:end:week` / `done for this week` | Same sync; roll to next Monday. Follow [agents/end.md](agents/end.md). |
| `mini-me:remember: <info>` | Store a memory. Follow [agents/remember.md](agents/remember.md). |
| `mini-me:remember? <query>` / `recall …` | Look up memories. Follow [agents/remember.md](agents/remember.md). |
| `mini-me:QC` / `QC` / `quarter check` | Last-quarter achievements + next-quarter priorities. Follow [agents/qc.md](agents/qc.md). |

Unknown subcommand → list the table above and ask what they meant.

## Data vs templates

| Runtime (`data/`) | Template |
|-------------------|----------|
| [data/projects.md](data/projects.md) | [templates/projects.md](templates/projects.md) |
| [data/meeting-schedule.md](data/meeting-schedule.md) | [templates/meeting-schedule.md](templates/meeting-schedule.md) |
| [data/meetings.md](data/meetings.md) | [templates/meetings.md](templates/meetings.md) |
| [data/todos.md](data/todos.md) | [templates/todos.md](templates/todos.md) |
| [data/memory.md](data/memory.md) | [templates/memory.md](templates/memory.md) |

Shared helpers: [agents/dates.md](agents/dates.md).

## On bare `/mini-me` or `mini-me` with no subcommand

List subcommands; if `data/projects.md` is missing, point at Setup above.
