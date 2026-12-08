# mini-me

Personal brain dump for todos, meetings, memories, and quarterly check-ins.

Works as a **Cursor skill** and a **Claude Code plugin**. Work week: **Monday–Friday**.

`data/*.md` is the source of truth. `python3 site/serve.py` serves `http://127.0.0.1:8765/` and **rebuilds on every browser refresh**. Or one-shot: `python3 site/generate.py` → `data/site/`.

## Features

| Area | Behavior |
|------|----------|
| **Todos** | Project categorisation; PR sync (🟢/🟡/🔴); PR↔issue as one item with **PR#** / **issue#** links; optional Jira |
| **Focus today** | `how's my day` — today’s Top 5; carry unfinished from yesterday (dues unchanged); today’s meetings with agendas nested under each meeting |
| **Focus tomorrow** | `how's tomorrow` — carry today’s unfinished Top 5 into tomorrow’s list; fill by priority; dues unchanged |
| **Meetings** | `Name: topic`; `today's meeting`; optional `sync: todos` 1:1s |
| **Done / end** | Mark done; end day/week syncs PRs, rolls linked work, updates focus log |
| **Site** | Home (Top 5 + Worked on today), Focus, Todos, Meetings, Schedule, Projects, Memory |
| **Remember / QC** | Notes store; quarterly check-in |

## Layout

```
.claude-plugin/plugin.json
skills/mini-me/
  SKILL.md                 # Router
  workflows/               # todo, focus, end, site, meeting, …
  templates/               # Copy into data/ on setup
  site/generate.py         # Markdown → HTML
  site/serve.py            # Local server; rebuild on refresh
  site/assets/style.css
  data/                    # gitignored
    *.md
    site/                  # Generated website
```

## Setup

```bash
cd skills/mini-me
mkdir -p data && cp templates/*.md data/
# edit data/projects.md, data/meeting-schedule.md, data/meetings.md
python3 site/serve.py      # then open http://127.0.0.1:8765/
```

## Install

**Cursor:** `ln -s /path/to/mini-me/skills/mini-me ~/.cursor/skills/mini-me`  
Then `/mini-me` or `mini-me:<subcommand>`.

**Claude Code plugin:** `claude --plugin-dir /path/to/mini-me`  
**Claude personal skill:** `ln -s …/skills/mini-me ~/.claude/skills/mini-me`

## Commands

| Invoke | Result |
|--------|--------|
| `mini-me:todo: …` / `sync prs` | Add todo / refresh PRs |
| `how's my day` / `mini-me:day` | Today’s focus + site |
| `how's tomorrow` / `mini-me:tomorrow` | Tomorrow’s focus + site |
| `how's my week` / `mini-me:week` | Week focus + site |
| `Name: topic` / `today's meeting` | Agendas |
| `done: …` / `end:day` / `end:week` | Complete / close day or week |
| `mini-me:site` | Start/open live site (rebuilds on refresh) |

Command results appear in **chat and** on the site (Top 5, Completed, Carried, agendas — not chat one-liners only).
| `remember` / `recall` / `QC` | Memory / quarter check |

## Requirements

- Cursor and/or Claude Code
- Python 3 (stdlib) for the site generator
- Optional: `gh`, Atlassian MCP

## Privacy

Ship `.claude-plugin/`, `skills/mini-me/` (except `data/`), and this README. Keep filled `data/` (including `data/site/`) private — it is gitignored.
