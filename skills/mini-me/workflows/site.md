# mini-me:site (static website from data/)

Build a local multi-page site from every runtime markdown file under `data/`.

## Triggers

- `mini-me:site` / `rebuild site` / `build site` / `open mini-me site`
- **Always** after any write to `data/*.md` (todo, done, focus, end, meeting, remember, …)
- Write `data/*` **without waiting for user approval**; then rebuild with
  **default** sandbox perms (do **not** request `required_permissions: ["all"]`
  just for `data/` — that triggers approval cards)

## Prefer the live server (rebuild on browser refresh)

From the skill directory (`skills/mini-me`):

```bash
python3 site/serve.py          # http://127.0.0.1:8765/
open http://127.0.0.1:8765/
```

Each HTML navigation / refresh re-runs `generate.py` from `data/*.md`, then serves `data/site/`. Keep the server running while you use the site. `--port N` if 8765 is taken.

If a server is already up, just open the URL (do not start a second copy).

## One-shot generate (no server)

```bash
python3 site/generate.py
open data/site/index.html
```

| Page | Source |
|------|--------|
| `index.html` | Home: today’s Top 5, Open PRs (deltas), Merged PRs (today), Assigned Jiras (deadlines), Worked on today (strikethrough when done), quick links |
| `focus.html` | `focus.md` (agendas nested under each meeting) |
| `todos.html` | `todos.md` |
| `meetings.html` | `meetings.md` |
| `schedule.html` | `meeting-schedule.md` |
| `projects.html` | `projects.md` |
| `memory.html` | `memory.md` |
| `qc.html` | `qc.md` (quarter check-ins) |
CSS from `site/assets/` (copied into `data/site/assets/`). Prefer `http://127.0.0.1:8765/` over `file://` so refresh rebuilds.

## Rules

1. Prefer the generator / server — do not hand-write data pages.
2. **Dual output:** put the command’s result in **chat** (full scannable body: Top 5, Worked on, Carried, agendas, etc.) **and** on the site. Then open the site URL/path. Chat must not be a one-liner that withholds what the site shows.
3. Do not commit `data/site/` (personal).
