# HTML page output (focus / end)

**focus** and **end** always deliver via a **self-contained HTML page**. Chat gets a one-line summary + path — not the full markdown dump.

## Files

| Source | HTML |
|--------|------|
| [focus.md](../data/focus.md) (day log) | `data/focus.html` |
| Week focus (ephemeral; not stored in the log) | `data/focus.html` (overwrite for that run) |
| End wrap-up lists | `data/end.html` |

Paths under gitignored `data/`.

## After writing

```bash
open data/focus.html   # or data/end.html
# Linux: xdg-open …
```

If open fails, give the absolute path.

## `data/focus.md` → `data/focus.html`

**Day focus** and **end** regenerate HTML from the focus log **plus** current [todos.md](../data/todos.md):

1. Read all day sections (newest first).
2. **Dated focus block(s)** — each `## <Weekday YYYY-MM-DD>` becomes a section whose heading is that date (e.g. `Focus — Mon 2026-12-07`), with `status` badge (`open` / `ended`), Top 5 (show `outcome:` when present), Start reminders, Meetings, Agendas, Completed / Carried when present. The date is required in the heading (not only in a subtitle).
3. Visually emphasize the **first** (newest) day; older focus days stay readable below (slightly muted is fine).
4. **Todos (below focus)** — after the focus day block(s), render a separate **Todos** section from `data/todos.md` at generation time:
   - Group by project heading (`## CORENET`, etc.).
   - List **open** items (`- [ ]`) with status emoji, title/summary, due/start, and clickable links.
   - Omit done (`- [x]`) unless the user asks to include them.
   - This todos block is **live** (current file), not snapshotted into historical day sections.
5. Links — clickable `<a target="_blank" rel="noopener">`. For a todo with both PR and issue: one list item; label **`PR#N`** → `link:` and **`issue#M`** → `issue:` (e.g. `PR#1538` · `issue#1537`). Same for focus Top 5 meta lines.
**Week focus** does not use the log: dated week header (`Focus — Mon … → Fri …`), ranked top 5 + meetings, then the same live **Todos** section underneath.

## `data/end.html`

Standalone wrap-up for the end run only (Completed / Carried). Still regenerate `data/focus.html` from the updated log in the same end run.

## Page rules

1. **One file** — inline `<style>` only; no external CSS/JS/font CDNs.
2. **Real data only** — omit empty sections (no placeholders).
3. **Scannable** — weekday + ISO dates ([dates.md](dates.md)).
4. **Chat** — one short line pointing at the opened file; do not re-paste the full report.

## Suggested structure

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>…</title>
  <style>
    :root {
      --bg: #f6f4ef;
      --ink: #1c1917;
      --muted: #78716c;
      --line: #e7e5e4;
      --accent: #0f766e;
      --card: #fffcf7;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font: 15px/1.45 "IBM Plex Sans", "Segoe UI", sans-serif;
      color: var(--ink);
      background:
        radial-gradient(900px 420px at 10% -10%, #d9f0ec 0%, transparent 55%),
        radial-gradient(700px 380px at 100% 0%, #f0e7d8 0%, transparent 50%),
        var(--bg);
      min-height: 100vh;
    }
    main {
      max-width: 44rem;
      margin: 0 auto;
      padding: 2.25rem 1.25rem 3rem;
    }
    h1 {
      font: 600 1.65rem/1.2 "IBM Plex Serif", Georgia, serif;
      margin: 0 0 0.35rem;
      letter-spacing: -0.02em;
    }
    .sub { color: var(--muted); margin: 0 0 1.75rem; font-size: 0.95rem; }
    .day + .day { margin-top: 2.5rem; padding-top: 1.5rem; border-top: 1px solid var(--line); }
    .day:not(:first-of-type) { opacity: 0.82; }
    .badge {
      display: inline-block;
      font-size: 0.72rem;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: var(--accent);
      border: 1px solid var(--line);
      border-radius: 999px;
      padding: 0.15rem 0.55rem;
      margin-left: 0.4rem;
      vertical-align: middle;
    }
    h2 {
      font-size: 0.78rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--muted);
      margin: 1.75rem 0 0.65rem;
      border-bottom: 1px solid var(--line);
      padding-bottom: 0.35rem;
    }
    ol, ul { margin: 0; padding: 0; list-style: none; }
    li.item {
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 0.85rem 1rem;
      margin: 0 0 0.55rem;
    }
    .rank {
      color: var(--accent);
      font-weight: 600;
      font-variant-numeric: tabular-nums;
      margin-right: 0.4rem;
    }
    .meta { color: var(--muted); font-size: 0.86rem; margin-top: 0.3rem; }
    a { color: var(--accent); }
    .meeting-name { font-weight: 600; margin: 0.75rem 0 0.35rem; }
    .agenda li {
      border-left: 2px solid var(--line);
      padding: 0.25rem 0 0.25rem 0.75rem;
      margin: 0;
    }
  </style>
</head>
<body>
  <main>
    <!-- dated focus day blocks from data/focus.md (or week snapshot) -->
    <!-- then Todos from data/todos.md, grouped by project -->
  </main>
</body>
</html>
```

Keep the same palette so focus / end feel like one product.
