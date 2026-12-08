# Templates

User-specific starting points. **Copy into `../data/`** before first use (do not commit real secrets).

| Template | → data file |
|----------|-------------|
| `projects.md` | Your contribution targets (repos, Jira keys, aliases) |
| `meeting-schedule.md` | Recurring meetings + who gets `sync: todos` |
| `meetings.md` | Weekly agendas |
| `todos.md` | Todo list (PR sync writes here) |
| `memory.md` | Remember/recall store |
| `focus.md` | Daily focus log (`how's my day` prepends; end updates outcomes) |

```bash
cp templates/*.md data/
# then edit data/projects.md and data/meeting-schedule.md
cd .. && python3 site/serve.py   # http://127.0.0.1:8765/ — rebuilds on refresh
# or one-shot: python3 site/generate.py && open data/site/index.html
```

Generated pages live under `data/site/` (see `workflows/site.md`). Prefer the live server so browser refresh regenerates from `data/*.md`.

Keep personal filled-in files under `data/` private if you publish this skill.
