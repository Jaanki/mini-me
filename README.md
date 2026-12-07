# mini-me

Cursor skill: personal brain dump for todos, meetings, memories, and quarterly check-ins.

## What it does

- **Todos** — capture items; categorise by project; track open GitHub PRs (🟢 merged / 🟡 in-progress / 🔴 needs-input)
- **Focus** — `how's my day` / `how's my week` (top 5 by due → priority + meetings)
- **Meetings** — `Name: topic` agendas; `today's meeting` prep; optional 1:1 todo sync (`sync: todos`)
- **Done / end** — mark complete; end day/week rolls open linked work forward
- **Remember** — store/query notes (links, places, code hints)
- **QC** — last-quarter achievements + next-quarter priorities

## Layout

- `SKILL.md` — router / setup
- `agents/` — generic workflows (no personal data)
- `templates/` — starter files to copy into `data/`
- `data/` — local runtime (gitignored; your projects, schedule, todos)

## Setup

- Copy templates: `mkdir -p data && cp templates/*.md data/`
- Edit `data/projects.md` (repos, Jira keys, aliases)
- Edit `data/meeting-schedule.md` (meetings; mark 1:1s with `sync: todos` if needed)
- Rename people in `data/meetings.md` to match your schedule
- Use in Cursor via `/mini-me` or `mini-me:<subcommand>`

## Requirements

- Cursor with this skill installed
- Optional: `gh` (PR sync / status colours)
- Optional: Atlassian MCP (Jira enrich)

## Privacy

- Publish `SKILL.md`, `agents/`, `templates/`, this README
- Keep filled `data/` private (ignored by git)
