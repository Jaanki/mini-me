# mini-me

Personal brain dump for todos, meetings, memories, and quarterly check-ins.

Works as a **Cursor skill** and a **Claude Code plugin** (same repo).

## What it does

- **Todos** — capture items; categorise by project; track open GitHub PRs (🟢 merged / 🟡 in-progress / 🔴 needs-input)
- **Focus** — `how's my day` / `how's my week` (top 5 by due → priority + meetings)
  - **Day:** prepend/replace today’s snapshot in `data/focus.md`, then open dated `data/focus.html` (focus + full open todos below)
  - **Week:** render dated `data/focus.html` only (not written into the day log); todos listed below focus
- **Meetings** — `Name: topic` agendas; `today's meeting` prep; optional 1:1 todo sync (`sync: todos`)
- **Done / end** — mark complete; end day/week rolls open linked work forward, updates that day’s outcomes in `data/focus.md`, refreshes HTML (`focus.html` + `end.html`)
- **Remember** — store/query notes (links, places, code hints)
- **QC** — last-quarter achievements + next-quarter priorities

## Layout

```
.claude-plugin/plugin.json   # Claude Code plugin manifest
skills/mini-me/
  SKILL.md                   # Router (Cursor + Claude)
  workflows/                 # Subcommand workflows (+ html-page.md)
  templates/                 # Starter files → copy into data/
  data/                      # Local runtime (gitignored)
    focus.md                 # Daily focus log (newest first)
    focus.html / end.html    # Generated pages (opened in browser)
```

## Setup

```bash
cd skills/mini-me
mkdir -p data
cp templates/*.md data/
```

Then edit `data/projects.md` and `data/meeting-schedule.md`, and rename people in `data/meetings.md`.

## Install

### Cursor

```bash
ln -s /path/to/mini-me/skills/mini-me ~/.cursor/skills/mini-me
```

Use `/mini-me` or `mini-me:<subcommand>`.

### Claude Code (plugin)

From the repo root:

```bash
claude --plugin-dir /path/to/mini-me
```

Or install via `/plugin` once published. Then use `/mini-me` (arguments are the subcommand line).

### Claude Code (personal skill)

```bash
ln -s /path/to/mini-me/skills/mini-me ~/.claude/skills/mini-me
```

## Requirements

- Cursor and/or Claude Code
- Optional: `gh` (PR sync / status colours)
- Optional: Atlassian MCP (Jira enrich)

## Privacy

- Publish `.claude-plugin/`, `skills/mini-me/` (except `data/`), this README
- Keep filled `data/` private (gitignored) — includes the focus log and generated HTML
