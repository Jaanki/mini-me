#!/usr/bin/env python3
"""Generate mini-me static site from data/*.md into data/site/."""

from __future__ import annotations

import html
import re
import shutil
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = DATA / "site"
ASSETS_SRC = Path(__file__).resolve().parent / "assets"

NAV = [
    ("index.html", "Home"),
    ("focus.html", "Focus"),
    ("todos.html", "Todos"),
    ("meetings.html", "Meetings"),
    ("schedule.html", "Schedule"),
    ("projects.html", "Projects"),
    ("memory.html", "Memory"),
    ("qc.html", "QC"),
]

META_KEYS = (
    "status",
    "title",
    "link",
    "issue",
    "jira",
    "due",
    "start",
    "priority",
    "done",
    "outcome",
    "source",
    "notes",
    "review",
    "merge",
    "delta",
    "stages",
    "tags",
    "saved",
    "body",
    "carried",
)
META_RE = re.compile(r"\b(" + "|".join(META_KEYS) + r"):\s*")
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PROJECT_EM = re.compile(r"\*\*(.+?)\*\*\s*—\s*(.*)$")


def esc(s: str) -> str:
    return html.escape(s or "", quote=True)


def read(name: str) -> str:
    path = DATA / name
    return path.read_text(encoding="utf-8") if path.exists() else ""


def after_marker(text: str) -> str:
    m = re.search(r"<!-- entries below.*?-->", text, re.S)
    return text[m.end() :] if m else text


def split_meta(line: str) -> tuple[str, dict[str, str]]:
    """Split 'summary | key: val | …' into summary + meta."""
    if " | " not in line and not META_RE.search(line):
        return line.strip(), {}
    parts = [p.strip() for p in line.split("|")]
    summary = parts[0].strip()
    meta: dict[str, str] = {}
    for part in parts[1:]:
        if ":" in part:
            k, _, v = part.partition(":")
            meta[k.strip().lower()] = v.strip()
    return summary, meta


def parse_checkbox(line: str) -> tuple[bool | None, str]:
    m = re.match(r"^-\s+\[([ xX])\]\s+(.*)$", line.strip())
    if not m:
        return None, line.strip()
    return m.group(1).lower() == "x", m.group(2).strip()


def weekday_iso(iso: str) -> str:
    try:
        return f"{date.fromisoformat(iso).strftime('%a')} {iso}"
    except ValueError:
        return iso


def linkify_urls(text: str) -> str:
    bits: list[str] = []
    for piece in re.split(r"(https://[^\s]+)", text):
        if piece.startswith("http"):
            bits.append(
                f'<a href="{esc(piece)}" target="_blank" rel="noopener">{esc(piece)}</a>'
            )
        else:
            bits.append(esc(piece))
    return "".join(bits)


def gh_label(url: str, kind: str) -> str | None:
    m = re.search(rf"github\.com/[^/]+/[^/]+/{kind}/(\d+)", url)
    if not m:
        return None
    label = f"PR#{m.group(1)}" if kind == "pull" else f"issue#{m.group(1)}"
    return f'<a href="{esc(url)}" target="_blank" rel="noopener">{esc(label)}</a>'


def href_chip(url: str, label: str | None = None) -> str:
    if label:
        text = label
    elif url.startswith("/"):
        text = Path(url).name
    else:
        text = "link"
    if url.startswith("/"):
        return f'<a href="file://{esc(url)}">{esc(text)}</a>'
    return f'<a href="{esc(url)}" target="_blank" rel="noopener">{esc(text)}</a>'


def link_chips(meta: dict[str, str]) -> str:
    bits: list[str] = []
    jira = meta.get("jira", "")
    jira_href = (
        jira
        if jira.startswith("http")
        else (f"https://issues.redhat.com/browse/{jira}" if jira else "")
    )
    for raw in re.split(r",\s*", meta.get("link", "")) if meta.get("link") else []:
        raw = raw.strip()
        if not raw or (jira_href and raw.rstrip("/") == jira_href.rstrip("/")):
            continue
        chip = gh_label(raw, "pull") or gh_label(raw, "issues")
        bits.append(chip or href_chip(raw))
    issue = meta.get("issue", "")
    if issue:
        bits.append(
            gh_label(issue, "issues")
            or (
                href_chip(issue, "issue")
                if issue.startswith("http")
                else esc(issue)
            )
        )
    if jira:
        label = jira if not jira.startswith("http") else jira.rsplit("/", 1)[-1]
        bits.append(href_chip(jira_href, label))
    return " · ".join(bits)


def status_emoji(meta: dict[str, str], summary: str) -> str:
    for em in ("🟢", "🟡", "🔴"):
        if summary.startswith(em) or meta.get("status", "").startswith(em):
            return em
    st = meta.get("status", "").lower()
    return {"merged": "🟢", "needs-input": "🔴", "in-progress": "🟡"}.get(st, "")


def clean_summary(summary: str, meta: dict[str, str]) -> str:
    s = re.sub(r"^[🟢🟡🔴]\s*", "", summary)
    s = re.sub(r"^status:\s*\S+\s*", "", s, flags=re.I).strip()
    if meta.get("title") and (not s or s.lower().startswith("status") or "title:" in s.lower()):
        return meta["title"]
    return s or meta.get("title") or "Item"


def item_meta_line(meta: dict[str, str], today: date | None = None) -> str:
    bits: list[str] = []
    if meta.get("status"):
        bits.append(esc(meta["status"]))
    for key in (
        "review",
        "merge",
        "delta",
        "due",
        "start",
        "done",
        "sprint",
        "jira-status",
        "complete",
        "priority",
        "outcome",
        "carried",
    ):
        if key not in meta:
            continue
        val = meta[key]
        if key == "carried":
            bits.append(f"carried: {esc(val)}")
            continue
        if key == "delta":
            bits.append(f'<span class="delta">Δ {esc(val)}</span>')
            continue
        if key == "sprint":
            bits.append(f"sprint: {esc(val)}")
            continue
        if key == "jira-status":
            bits.append(f"jira-status: {esc(val)}")
            continue
        if key == "complete":
            bits.append(f"complete: {esc(val)}")
            continue
        display = weekday_iso(val) if ISO_DATE.match(val) else val
        if key == "due" and today and ISO_DATE.match(val):
            try:
                if date.fromisoformat(val) < today:
                    bits.append(f'<span class="overdue">due: {esc(display)} (overdue)</span>')
                    continue
            except ValueError:
                pass
        bits.append(f"{key}: {esc(display)}")
    chips = link_chips(meta)
    if chips:
        bits.append(chips)
    return " · ".join(bits)


def page(title: str, current: str, body: str, subtitle: str = "") -> str:
    nav = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if href == current else ""}>{esc(label)}</a>'
        for href, label in NAV
    )
    sub = f'<p class="sub">{esc(subtitle)}</p>' if subtitle else ""
    generated = datetime.now().strftime("%a %Y-%m-%d %H:%M")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(title)} · mini-me</title>
  <link rel="stylesheet" href="assets/style.css" />
</head>
<body>
  <div class="shell">
    <aside class="nav">
      <a class="brand" href="index.html">mini-me</a>
      <nav class="site">{nav}</nav>
    </aside>
    <div class="content">
      <main>
        <h1>{esc(title)}</h1>
        {sub}
        {body}
      </main>
      <footer class="site">Generated {esc(generated)} from data/*.md</footer>
    </div>
  </div>
</body>
</html>
"""


# --- identity / dedupe -------------------------------------------------------


def add_identity_keys(keys: set[str], *, title: str = "", project: str = "", meta: dict | None = None) -> None:
    meta = meta or {}
    # Prefer link/jira identity; fall back to project+title (not bare title alone).
    for raw in re.split(r",\s*", meta.get("link", "")) if meta.get("link") else []:
        raw = raw.strip().rstrip("/")
        if raw:
            keys.add(f"link:{raw}")
    if meta.get("issue"):
        keys.add(f"link:{meta['issue'].rstrip('/')}")
    if meta.get("jira"):
        keys.add(f"jira:{meta['jira'].upper()}")
    if title:
        keys.add(f"text:{(project + ' ' + title).strip().lower()}")


def identity_match(keys: set[str], *, title: str = "", project: str = "", meta: dict | None = None) -> bool:
    meta = meta or {}
    probe: set[str] = set()
    add_identity_keys(probe, title=title, project=project, meta=meta)
    return bool(probe & keys)


# --- todos -------------------------------------------------------------------


def parse_todos(text: str) -> list[tuple[str, list[dict]]]:
    body = after_marker(text)
    sections: list[tuple[str, list[dict]]] = []
    current, items = "Misc", []
    for line in body.splitlines():
        if line.startswith("## "):
            if items or current != "Misc" or sections:
                sections.append((current, items))
            current, items = line[3:].strip(), []
            continue
        done, rest = parse_checkbox(line)
        if done is None:
            continue
        summary, meta = split_meta(rest)
        title = clean_summary(summary, meta)
        if "title" in meta and title.lower().startswith("status"):
            title = meta["title"]
        items.append(
            {
                "done": done,
                "title": title,
                "meta": meta,
                "emoji": status_emoji(meta, summary),
                "project": current,
            }
        )
    sections.append((current, items))
    return [(n, i) for n, i in sections if i or n != "Misc"]


def flat_todos(sections: list[tuple[str, list[dict]]]) -> list[dict]:
    return [it for _, items in sections for it in items]


def todos_completed_on(sections: list[tuple[str, list[dict]]], day: date) -> list[dict]:
    iso = day.isoformat()
    return [it for it in flat_todos(sections) if it["done"] and it["meta"].get("done") == iso]


def render_todo_item(it: dict, today: date | None = None, *, open_only: bool = False) -> str:
    if open_only and it["done"]:
        return ""
    cls = "item done" if it["done"] else "item"
    em = f'{it["emoji"]} ' if it["emoji"] else ""
    check = "✓ " if it["done"] else ""
    meta = item_meta_line(it["meta"], today)
    meta_html = f'<div class="meta">{meta}</div>' if meta else ""
    return f'<li class="{cls}">{check}{em}<strong>{esc(it["title"])}</strong>{meta_html}</li>'


def build_todos_page(text: str, today: date) -> str:
    sections = parse_todos(text)
    open_n = sum(1 for it in flat_todos(sections) if not it["done"])
    done_n = sum(1 for it in flat_todos(sections) if it["done"])
    parts = [
        '<div class="filter-bar">'
        '<button type="button" data-filter="open" aria-pressed="true">Open</button>'
        '<button type="button" data-filter="done" aria-pressed="false">Done</button>'
        '<button type="button" data-filter="all" aria-pressed="false">All</button>'
        "</div>",
    ]
    for name, items in sections:
        open_html = "".join(render_todo_item(it, today, open_only=True) for it in items)
        done_html = "".join(
            render_todo_item(it, today) for it in items if it["done"]
        )
        if not open_html and not done_html:
            continue
        parts.append(f"<h3>{esc(name)}</h3>")
        if open_html:
            parts.append(f'<ul class="list" data-group="open">{open_html}</ul>')
        if done_html:
            parts.append(f'<ul class="list hidden" data-group="done">{done_html}</ul>')
    parts.append(
        """<script>
document.querySelectorAll('.filter-bar button').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.filter-bar button').forEach(b => b.setAttribute('aria-pressed', 'false'));
    btn.setAttribute('aria-pressed', 'true');
    const mode = btn.dataset.filter;
    document.querySelectorAll('ul[data-group]').forEach(ul => {
      const g = ul.dataset.group;
      if (mode === 'all') ul.classList.remove('hidden');
      else ul.classList.toggle('hidden', g !== mode);
    });
  });
});
</script>"""
    )
    return page("Todos", "todos.html", "\n".join(parts), f"{open_n} open · {done_n} done")


# --- focus -------------------------------------------------------------------


def parse_focus(text: str) -> list[dict]:
    body = after_marker(text)
    days: list[dict] = []
    cur: dict | None = None
    section = ""
    for line in body.splitlines():
        if line.startswith("## "):
            if cur:
                days.append(cur)
            cur = {"heading": line[3:].strip(), "status": "", "sections": {}}
            section = ""
            continue
        if cur is None:
            continue
        if line.startswith("status:"):
            cur["status"] = line.split(":", 1)[1].strip()
            continue
        if line.startswith("### "):
            section = line[4:].strip()
            cur["sections"].setdefault(section, [])
            continue
        if not section:
            continue
        if re.match(r"^\d+\.\s+", line.strip()):
            cur["sections"][section].append(line.strip())
        elif re.match(r"^[ \t]+-\s+", line):
            item = line.strip()[2:].strip()
            sec_list = cur["sections"][section]
            if sec_list and isinstance(sec_list[-1], dict) and sec_list[-1].get("type") == "meeting":
                sec_list[-1]["agenda"].append(item)
            elif sec_list and isinstance(sec_list[-1], str):
                sec_list[-1] = {"type": "meeting", "title": sec_list[-1], "agenda": [item]}
        elif line.strip().startswith("- "):
            cur["sections"][section].append(line.strip()[2:].strip())
        elif line.startswith("#### "):
            cur["sections"][section].append(("h4", line[5:].strip()))
    if cur:
        days.append(cur)
    return days


def outcome_done(meta: dict[str, str]) -> bool:
    return meta.get("outcome", "").lower().startswith("done")


def render_project_bullet(
    proj: str,
    tail: str,
    today: date,
    *,
    rank: str | None = None,
    force_done: bool = False,
) -> str:
    if " | " in tail:
        summary, meta = split_meta(tail)
    else:
        summary, meta = tail, {}
        dm = re.search(r"\bdone:\s*([^·|]+)", tail, re.I)
        if dm:
            meta["done"] = dm.group(1).strip()
            summary = re.split(r"\s·\s", tail)[0].strip()
            meta["outcome"] = "done"
    done = force_done or outcome_done(meta) or bool(meta.get("done"))
    cls = "item done" if done else "item"
    mark = "✓ " if done else ""
    meta_html = item_meta_line(meta, today)
    meta_div = f'<div class="meta">{meta_html}</div>' if meta_html else ""
    rank_html = f'<span class="rank">{esc(rank)}.</span>' if rank else ""
    return (
        f'<li class="{cls}">{rank_html}{mark}'
        f"<strong>{esc(proj)}</strong> — {esc(summary)}{meta_div}</li>"
    )


def strip_leading_status_emoji(text: str) -> tuple[str, str]:
    m = re.match(r"^([🟢🟡🔴])\s+(.*)$", text.strip())
    if m:
        return m.group(1), m.group(2)
    return "", text.strip()


def render_focus_line(line: str, today: date, *, force_done: bool = False) -> str:
    if isinstance(line, tuple) and line[0] == "h4":
        return f'<p class="meeting-name"><strong>{esc(line[1])}</strong></p>'
    m = re.match(r"^(\d+)\.\s+(.*)$", line)
    if m:
        rest = m.group(2)
        pm = PROJECT_EM.match(rest)
        if pm:
            return render_project_bullet(
                pm.group(1), pm.group(2), today, rank=m.group(1), force_done=force_done
            )
        return f'<li class="item"><span class="rank">{esc(m.group(1))}.</span>{esc(rest)}</li>'
    emoji, rest = strip_leading_status_emoji(line if isinstance(line, str) else str(line))
    pm = PROJECT_EM.match(rest)
    if pm:
        html = render_project_bullet(pm.group(1), pm.group(2), today, force_done=force_done)
        if emoji:
            html = re.sub(r"(<li class=\"[^\"]*\">)", rf"\1{emoji} ", html, count=1)
        return html
    summary, meta = split_meta(rest)
    done = force_done or outcome_done(meta) or bool(meta.get("done"))
    cls = "item done" if done else "item"
    mark = "✓ " if done else ""
    prefix = f"{emoji} " if emoji else ""
    meta_html = item_meta_line(meta, today)
    meta_div = f'<div class="meta">{meta_html}</div>' if meta_html else ""
    return f'<li class="{cls}">{mark}{prefix}{esc(summary)}{meta_div}</li>'


def agendas_by_name(agenda_lines: list) -> dict[str, list]:
    by_name: dict[str, list] = {}
    current = ""
    for line in agenda_lines:
        if isinstance(line, tuple) and line[0] == "h4":
            current = line[1]
            by_name.setdefault(current, [])
        elif isinstance(line, str) and line.startswith("#### "):
            current = line[5:].strip()
            by_name.setdefault(current, [])
        elif current:
            by_name.setdefault(current, []).append(line)
    return by_name


def meeting_name_key(meeting_line: str) -> str:
    return re.split(r"\s*\(", meeting_line.strip(), maxsplit=1)[0].strip().lower()


def _agenda_lis(bullets: list) -> str:
    bits = ['<ul class="agenda">']
    for b in bullets:
        if not isinstance(b, str):
            continue
        summary, meta = split_meta(b)
        chips = link_chips(meta)
        extra = f" · {chips}" if chips else ""
        bits.append(f"<li>{esc(summary)}{extra}</li>")
    bits.append("</ul>")
    return "\n".join(bits)


def render_meetings_with_agendas(meeting_lines: list, agenda_lines: list) -> str:
    by_name = agendas_by_name(agenda_lines)
    used: set[str] = set()
    parts = ['<ul class="list meetings-nest">']

    def block(label: str, bullets: list | None) -> None:
        parts.append(f'<li class="item meeting-block"><div class="meeting-title">{esc(label)}</div>')
        if bullets:
            parts.append(_agenda_lis(bullets))
        parts.append("</li>")

    for raw in meeting_lines:
        if isinstance(raw, dict) and raw.get("type") == "meeting":
            block(raw["title"], raw.get("agenda"))
            used.add(meeting_name_key(raw["title"]))
            continue
        if not isinstance(raw, str):
            continue
        label = raw.strip()
        key = meeting_name_key(label)
        bullets = None
        for name, items in by_name.items():
            nl = name.lower()
            if nl == key or key.startswith(nl) or nl.startswith(key):
                bullets = items
                used.add(nl)
                break
        block(label, bullets)
    for name, items in by_name.items():
        if name.lower() not in used and items:
            block(name, items)
    parts.append("</ul>")
    return "\n".join(parts)


def build_focus_page(text: str, today: date) -> str:
    days = parse_focus(text)
    if not days:
        return page(
            "Focus",
            "focus.html",
            '<p class="sub">No focus entries yet. Run <code>how\'s my day</code>.</p>',
        )
    blocks = []
    for day in days:
        badge = f'<span class="badge">{esc(day["status"] or "open")}</span>' if day["status"] else ""
        parts = [
            f'<section class="day"><h2 style="border:none;font:600 1.35rem/1.2 '
            f"'IBM Plex Serif',Georgia,serif;text-transform:none;letter-spacing:-0.02em;"
            f'color:var(--ink)">Focus — {esc(day["heading"])} {badge}</h2>'
        ]
        sections = day["sections"]
        agenda_sec = next((k for k in sections if k.lower().startswith("meeting agenda")), None)
        agenda_lines = sections.get(agenda_sec, []) if agenda_sec else []
        for sec, lines in sections.items():
            if agenda_sec and sec == agenda_sec:
                continue
            parts.append(f"<h2>{esc(sec)}</h2>")
            if sec.lower().startswith("meeting") and not sec.lower().startswith("meeting agenda"):
                parts.append(render_meetings_with_agendas(lines, agenda_lines))
                continue
            is_num = any(re.match(r"^\d+\.\s+", str(x)) for x in lines if isinstance(x, str))
            tag = "ol" if is_num else "ul"
            worked = is_worked_on_section(sec)
            parts.append(f'<{tag} class="list">')
            parts.extend(
                render_focus_line(
                    line,
                    today,
                    force_done=worked and line_is_completed_work(line),
                )
                for line in lines
            )
            parts.append(f"</{tag}>")
        parts.append("</section>")
        blocks.append("\n".join(parts))
    return page("Focus log", "focus.html", "\n".join(blocks), "Newest day first")


def focus_day_for(days: list[dict], today: date) -> dict | None:
    if not days:
        return None
    iso = today.isoformat()
    for day in days:
        if iso in day.get("heading", ""):
            return day
    return days[0]


def top5_lines(day: dict | None) -> list:
    if not day:
        return []
    for key, lines in day["sections"].items():
        if key.lower().startswith("top 5"):
            return lines
    return []


def open_prs_lines(day: dict | None) -> list:
    if not day:
        return []
    for key, lines in day["sections"].items():
        if key.lower().startswith("open pr"):
            return lines
    return []


def merged_prs_lines(day: dict | None) -> list:
    if not day:
        return []
    for key, lines in day["sections"].items():
        if key.lower().startswith("merged pr"):
            return lines
    return []


def assigned_jiras_lines(day: dict | None) -> list:
    if not day:
        return []
    for key, lines in day["sections"].items():
        if key.lower().startswith("assigned jira"):
            return lines
    return []


def top5_identity_keys(top_lines: list) -> set[str]:
    keys: set[str] = set()
    for line in top_lines:
        if not isinstance(line, str):
            continue
        m = re.match(r"^\d+\.\s+(.*)$", line.strip())
        rest = m.group(1) if m else line.strip()
        pm = PROJECT_EM.match(rest)
        if pm:
            proj, tail = pm.group(1), pm.group(2)
            summary, meta = split_meta(tail)
            add_identity_keys(
                keys,
                title=meta.get("title", summary),
                project=proj,
                meta=meta,
            )
        else:
            summary, meta = split_meta(rest)
            add_identity_keys(keys, title=summary, meta=meta)
    return keys


def focus_line_as_item(line: str) -> dict:
    pm = PROJECT_EM.match(line.strip())
    if not pm:
        return {"title": line, "project": "", "meta": {}}
    proj, tail = pm.group(1), pm.group(2)
    if " | " in tail:
        summary, meta = split_meta(tail)
    else:
        summary = re.split(r"\s·\s", tail)[0].strip()
        meta = {}
        lm = re.search(r"https?://\S+", tail)
        if lm:
            meta["link"] = lm.group(0)
    return {"title": summary, "project": proj, "meta": meta}


def is_worked_on_section(name: str) -> bool:
    k = name.lower()
    return k.startswith("worked on") or k.startswith("completed")


def line_is_completed_work(line: str) -> bool:
    if not isinstance(line, str):
        return False
    raw = line.strip()
    if raw.startswith("~~") or " · done:" in raw or "| done:" in raw:
        return True
    pm = PROJECT_EM.match(raw)
    tail = pm.group(2) if pm else raw
    if " | " in tail:
        _, meta = split_meta(tail)
    else:
        meta = {}
        if re.search(r"\bdone:\s*\S+", tail, re.I):
            return True
    return outcome_done(meta) or bool(meta.get("done"))


def worked_on_lines(day: dict | None) -> list[str]:
    if not day:
        return []
    for key, lines in day["sections"].items():
        if is_worked_on_section(key):
            return [ln for ln in lines if isinstance(ln, str)]
    return []


def render_worked_on_today(
    today: date,
    sections: list[tuple[str, list[dict]]],
    focus_day: dict | None,
    top_lines: list | None = None,
) -> str:
    """Home 'Worked on today': focus Worked on lines + any todos done today not already listed."""
    _ = top_lines  # Top 5 items may also appear here when worked on
    html_items: list[str] = []
    seen: set[str] = set()

    focus_lines = worked_on_lines(focus_day)
    for ln in focus_lines:
        item = focus_line_as_item(ln)
        add_identity_keys(seen, title=item["title"], project=item["project"], meta=item["meta"])
        html_items.append(
            render_focus_line(ln, today, force_done=line_is_completed_work(ln))
        )

    todo_done = todos_completed_on(sections, today)
    for it in todo_done:
        if identity_match(seen, title=it["title"], project=it.get("project", ""), meta=it["meta"]):
            continue
        meta = item_meta_line(it["meta"], today)
        meta_html = f'<div class="meta">{meta}</div>' if meta else ""
        em = f'{it["emoji"]} ' if it["emoji"] else ""
        html_items.append(
            f'<li class="item done">✓ {em}<strong>{esc(it["project"])}</strong> — '
            f'{esc(it["title"])}{meta_html}</li>'
        )
        add_identity_keys(seen, title=it["title"], project=it.get("project", ""), meta=it["meta"])

    if html_items:
        return '<ul class="list">' + "".join(html_items) + "</ul>"
    return f'<p class="sub">Nothing logged as worked on for {esc(today.strftime("%a %Y-%m-%d"))} yet.</p>'


# --- meetings / schedule / projects / memory ---------------------------------


def parse_meetings(text: str) -> tuple[str, list[dict]]:
    week = ""
    m = re.search(r"Week:\s*(.+)", text)
    if m:
        week = m.group(1).strip()
    body = after_marker(text)
    people: list[dict] = []
    cur: dict | None = None
    sub = ""
    for line in body.splitlines():
        if line.startswith("## "):
            if cur:
                people.append(cur)
            cur, sub = {"name": line[3:].strip(), "subs": {}}, ""
            continue
        if cur is None:
            continue
        if line.startswith("### "):
            sub = line[4:].strip()
            cur["subs"].setdefault(sub, [])
            continue
        done, rest = parse_checkbox(line)
        if done is None:
            continue
        summary, meta = split_meta(rest)
        cur["subs"].setdefault(sub or "Agenda", []).append(
            {"done": done, "title": clean_summary(summary, meta), "meta": meta}
        )
    if cur:
        people.append(cur)
    return week, people


def build_meetings_page(text: str, today: date) -> str:
    week, people = parse_meetings(text)
    parts = []
    for person in people:
        parts.append(f'<h3>{esc(person["name"])}</h3>')
        empty = True
        for sub, items in person["subs"].items():
            if not items:
                continue
            empty = False
            parts.append(f'<h2>{esc(sub)}</h2><ul class="list">')
            for it in items:
                meta = item_meta_line(it["meta"], today)
                meta_html = f'<div class="meta">{meta}</div>' if meta else ""
                mark = "✓ " if it["done"] else ""
                cls = "item done" if it["done"] else "item"
                parts.append(f'<li class="{cls}">{mark}{esc(it["title"])}{meta_html}</li>')
            parts.append("</ul>")
        if empty:
            parts.append('<p class="sub">No open agenda items.</p>')
    return page(
        "Meetings",
        "meetings.html",
        "\n".join(parts) or '<p class="sub">No meetings file.</p>',
        week or "",
    )


def md_table_to_html(lines: list[str]) -> str:
    rows = []
    for line in lines:
        if re.match(r"^\|[\s\-:|]+\|$", line.strip()):
            continue
        rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    if not rows:
        return ""
    header, body = rows[0], rows[1:]
    th = "".join(f"<th>{esc(c)}</th>" for c in header)
    trs = []
    for r in body:
        while len(r) < len(header):
            r.append("")
        trs.append("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r[: len(header)]) + "</tr>")
    return f"<table><thead><tr>{th}</tr></thead><tbody>{''.join(trs)}</tbody></table>"


def build_schedule_page(text: str) -> str:
    parts = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("## "):
            parts.append(f"<h3>{esc(line[3:].strip())}</h3>")
            i += 1
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i])
                i += 1
            if table_lines:
                parts.append(md_table_to_html(table_lines))
            elif i < len(lines) and lines[i].strip() and not lines[i].startswith("#"):
                parts.append(f"<p>{esc(lines[i].strip())}</p>")
                i += 1
            continue
        if line.startswith("Work week:") or line.startswith("Cadence"):
            parts.append(f'<p class="sub">{esc(line)}</p>')
        i += 1
    return page("Schedule", "schedule.html", "\n".join(parts), "Recurring meeting cadence")


def build_projects_page(text: str) -> str:
    parts: list[str] = []
    current: str | None = None
    bullets: list[str] = []

    def flush() -> None:
        nonlocal current, bullets
        if current is None:
            return
        parts.append(f'<div class="card"><h2>{esc(current)}</h2><ul class="plain">')
        for b in bullets:
            parts.append(f"<li>{linkify_urls(b)}</li>")
        parts.append("</ul></div>")
        bullets = []

    for line in text.splitlines():
        if line.startswith("## "):
            flush()
            current = line[3:].strip()
        elif current and line.strip().startswith("- "):
            bullets.append(line.strip()[2:].strip())
    flush()
    return page(
        "Projects",
        "projects.html",
        '<div class="cards">' + "\n".join(parts) + "</div>",
        "Contribution targets",
    )


def parse_memory(text: str) -> list[dict]:
    body = after_marker(text)
    entries: list[dict] = []
    cur: dict | None = None
    for line in body.splitlines():
        if line.startswith("### "):
            if cur:
                entries.append(cur)
            cur = {"title": line[4:].strip(), "fields": {}}
            continue
        if cur is None:
            continue
        m = re.match(r"^-\s+(\w+):\s*(.*)$", line.strip())
        if m:
            cur["fields"][m.group(1)] = m.group(2).strip()
    if cur:
        entries.append(cur)
    return entries


def build_memory_page(text: str) -> str:
    entries = parse_memory(text)
    parts = []
    for e in entries:
        fields = e["fields"]
        meta_bits = []
        if fields.get("tags"):
            meta_bits.append(esc(fields["tags"]))
        if fields.get("saved"):
            meta_bits.append(weekday_iso(fields["saved"]))
        meta = " · ".join(meta_bits)
        body = esc(fields.get("body", ""))
        parts.append(
            f'<li class="item"><strong>{esc(e["title"])}</strong>'
            f'{f"<div class=meta>{meta}</div>" if meta else ""}'
            f'<div class="meta" style="margin-top:0.5rem;color:var(--ink)">{body}</div></li>'
        )
    body = f'<ul class="list">{"".join(parts)}</ul>' if parts else '<p class="sub">No memories yet.</p>'
    return page("Memory", "memory.html", body, "Remember / recall store")


def build_qc_page(text: str) -> str:
    """Render data/qc.md check-ins (## / ### / bullets) for the site."""
    body = after_marker(text).strip()
    if not body:
        return page(
            "QC",
            "qc.html",
            '<p class="sub">No quarter checks yet. Run <code>mini-me:QC</code>.</p>',
            "Quarter check-ins",
        )
    parts: list[str] = []
    in_list = False

    def close_list() -> None:
        nonlocal in_list
        if in_list:
            parts.append("</ul>")
            in_list = False

    for line in body.splitlines():
        if line.startswith("## "):
            close_list()
            parts.append(
                f'<section class="day"><h2 style="border:none;font:600 1.35rem/1.2 '
                f"'IBM Plex Serif',Georgia,serif;text-transform:none;letter-spacing:-0.02em;"
                f'color:var(--ink)">{esc(line[3:].strip())}</h2>'
            )
            continue
        if line.startswith("### "):
            close_list()
            parts.append(f"<h2>{esc(line[4:].strip())}</h2>")
            continue
        if line.startswith("**") and line.endswith("**") and " — " not in line:
            close_list()
            parts.append(f"<h3>{esc(line.strip('*'))}</h3>")
            continue
        if re.match(r"^\*\*[^*]+\*\*\s*$", line.strip()):
            close_list()
            parts.append(f"<h3>{esc(line.strip().strip('*'))}</h3>")
            continue
        if line.strip().startswith("- "):
            if not in_list:
                parts.append('<ul class="list">')
                in_list = True
            item = line.strip()[2:].strip()
            # bold project prefix
            pm = re.match(r"^\*\*(.+?)\*\*\s*[—\-]\s*(.*)$", item)
            if pm:
                parts.append(
                    f'<li class="item"><strong>{esc(pm.group(1))}</strong> — '
                    f"{linkify_urls(pm.group(2))}</li>"
                )
            else:
                parts.append(f'<li class="item">{linkify_urls(item)}</li>')
            continue
        if not line.strip():
            close_list()
            continue
        close_list()
        # italic note lines
        if line.strip().startswith("*") and line.strip().endswith("*"):
            parts.append(f'<p class="sub">{esc(line.strip().strip("*"))}</p>')
        else:
            parts.append(f"<p>{linkify_urls(line.strip())}</p>")
    close_list()
    # close any open section tags loosely
    html_body = "\n".join(parts)
    if '<section class="day">' in html_body and not html_body.rstrip().endswith("</section>"):
        html_body += "</section>"
    return page("QC", "qc.html", html_body, "Quarter check-ins · newest first")


def build_index(today: date, todos_text: str, focus_text: str, meetings_text: str) -> str:
    sections = parse_todos(todos_text)
    open_n = sum(1 for it in flat_todos(sections) if not it["done"])
    days = parse_focus(focus_text)
    today_focus = focus_day_for(days, today)
    week, people = parse_meetings(meetings_text)
    agenda_n = sum(
        1 for p in people for items in p["subs"].values() for it in items if not it["done"]
    )

    blocks: list[str] = []
    top = top5_lines(today_focus)
    status = (today_focus or {}).get("status", "")
    badge = f' <span class="badge">{esc(status)}</span>' if status else ""
    focus_heading = (today_focus or {}).get("heading") or ""
    is_today = today.isoformat() in focus_heading
    title = (
        f"Today's top 5 — {esc(focus_heading)}{badge}"
        if is_today
        else f"Top 5 — {esc(focus_heading)}{badge}"
    )
    blocks.append(f"<h2>{title}</h2>")
    if top:
        blocks.append(
            '<ol class="list">'
            + "".join(render_focus_line(x, today) for x in top[:5])
            + "</ol>"
        )
    else:
        blocks.append(
            '<p class="sub">No focus snapshot for today yet. Run <code>how\'s my day</code>.</p>'
        )

    open_prs = open_prs_lines(today_focus)
    changed = sum(
        1
        for ln in open_prs
        if isinstance(ln, str) and re.search(r"\bdelta:", ln, re.I)
    )
    pr_title = f"Open PRs ({len(open_prs)})"
    if changed:
        pr_title += f" · {changed} changed"
    blocks.append(f"<h2>{esc(pr_title)}</h2>")
    if open_prs:
        blocks.append(
            '<ul class="list">'
            + "".join(render_focus_line(x, today) for x in open_prs)
            + "</ul>"
        )
    elif today_focus:
        blocks.append('<p class="sub">No open PRs section yet — re-run <code>how\'s my day</code>.</p>')

    merged = merged_prs_lines(today_focus)
    real_merges = [
        ln
        for ln in merged
        if isinstance(ln, str)
        and not ln.lower().startswith("no prs merged")
        and "*(or)*" not in ln.lower()
        and ln.strip()
    ]
    blocks.append(f"<h2>{esc(f'Merged PRs ({len(real_merges)}) · today')}</h2>")
    if real_merges:
        blocks.append(
            '<ul class="list">'
            + "".join(render_focus_line(x, today, force_done=True) for x in real_merges)
            + "</ul>"
        )
    elif merged:
        blocks.append('<p class="sub">No PRs merged today</p>')
    elif today_focus:
        blocks.append('<p class="sub">No merged PRs section yet — re-run <code>how\'s my day</code>.</p>')

    assigned = assigned_jiras_lines(today_focus)
    real_jiras = [
        ln
        for ln in assigned
        if isinstance(ln, str)
        and not ln.lower().startswith("no open jira")
        and "*(or)*" not in ln.lower()
        and ln.strip()
    ]
    new_jiras = sum(
        1
        for ln in real_jiras
        if re.search(r"\bdelta:\s*assigned\b", ln, re.I)
    )
    jira_title = f"Assigned Jiras ({len(real_jiras)})"
    if new_jiras:
        jira_title += f" · {new_jiras} new"
    blocks.append(f"<h2>{esc(jira_title)}</h2>")
    if real_jiras:
        blocks.append(
            '<ul class="list">'
            + "".join(render_focus_line(x, today) for x in real_jiras)
            + "</ul>"
        )
    elif assigned:
        blocks.append('<p class="sub">No open Jiras assigned in project keys</p>')
    elif today_focus:
        blocks.append(
            '<p class="sub">No assigned Jiras section yet — re-run <code>how\'s my day</code>.</p>'
        )

    tomorrow_iso = (today + timedelta(days=1)).isoformat()
    for day in days:
        if tomorrow_iso in day.get("heading", ""):
            blocks.append(
                f'<p class="sub"><a href="focus.html">Tomorrow’s plan ({esc(day["heading"])}) →</a> '
                f"(from <code>how's tomorrow</code>)</p>"
            )
            break

    blocks.append(f'<h2>Worked on today · {esc(today.strftime("%a %Y-%m-%d"))}</h2>')
    blocks.append(render_worked_on_today(today, sections, today_focus, top))

    latest = (today_focus or {}).get("heading") or (days[0]["heading"] if days else "—")
    blocks.append(
        f"""
<div class="cards cols-2" style="margin-top:1.75rem">
  <div class="card">
    <h2>Focus log</h2>
    <p>{esc(latest)}</p>
    <a class="more" href="focus.html">Full log →</a>
  </div>
  <div class="card">
    <h2>Todos</h2>
    <p>{open_n} open</p>
    <a class="more" href="todos.html">All todos →</a>
  </div>
  <div class="card">
    <h2>Meetings</h2>
    <p>{esc(week) if week else "This week"} · {agenda_n} open agenda bullets</p>
    <a class="more" href="meetings.html">Agendas →</a>
  </div>
  <div class="card">
    <h2>Schedule</h2>
    <p>Recurring Mon–Fri cadence</p>
    <a class="more" href="schedule.html">View schedule →</a>
  </div>
</div>
"""
    )
    return page("Home", "index.html", "\n".join(blocks), today.strftime("%a %Y-%m-%d"))


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    assets_out = OUT / "assets"
    assets_out.mkdir(parents=True, exist_ok=True)
    for f in ASSETS_SRC.glob("*"):
        if f.is_file():
            shutil.copy2(f, assets_out / f.name)

    today = date.today()
    todos, focus, meetings = read("todos.md"), read("focus.md"), read("meetings.md")
    pages = {
        "index.html": build_index(today, todos, focus, meetings),
        "todos.html": build_todos_page(todos, today),
        "focus.html": build_focus_page(focus, today),
        "meetings.html": build_meetings_page(meetings, today),
        "schedule.html": build_schedule_page(read("meeting-schedule.md")),
        "projects.html": build_projects_page(read("projects.md")),
        "memory.html": build_memory_page(read("memory.md")),
        "qc.html": build_qc_page(read("qc.md")),
    }
    for name, content in pages.items():
        (OUT / name).write_text(content, encoding="utf-8")
    print(f"Wrote {len(pages)} pages → {OUT}")


if __name__ == "__main__":
    main()
