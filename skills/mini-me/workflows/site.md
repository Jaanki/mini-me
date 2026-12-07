# mini-me:site (static website from data/)

Build a local multi-page site from every runtime markdown file under `data/`.

## Triggers

- `mini-me:site` / `rebuild site` / `build site` / `open mini-me site`
- **Always** after any write to `data/*.md` (todo, done, focus, end, meeting, remember, …)

## Generate

From the skill directory (`skills/mini-me`):

```bash
python3 site/generate.py
open data/site/index.html   # or the page you just changed
```

| Page | Source |
|------|--------|
| `index.html` | Home: today’s Top 5, Completed today (not already in Top 5), quick links |
| `focus.html` | `focus.md` (agendas nested under each meeting) |
| `todos.html` | `todos.md` |
| `meetings.html` | `meetings.md` |
| `schedule.html` | `meeting-schedule.md` |
| `projects.html` | `projects.md` |
| `memory.html` | `memory.md` |

CSS from `site/assets/` (copied into `data/site/assets/`). Open pages under `data/site/` only — not loose copies under `data/`.

## Rules

1. Prefer the generator — do not hand-write data pages.
2. Chat: one line + path opened.
3. Do not commit `data/site/` (personal).
