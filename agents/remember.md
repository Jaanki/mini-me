# mini-me:remember

Store snippets for later lookup, and query them.

## Files

| File | Role |
|------|------|
| [memory.md](../data/memory.md) | Persistent memories (from [templates/memory.md](../templates/memory.md) if missing) |

## Triggers

**Store**

- `mini-me:remember: <text>`
- `remember: <text>` / `remember that <text>` / `note this: <text>`

**Query**

- `mini-me:remember? <query>`
- `recall <query>` / `what did I remember about <query>`
- `remember? <query>` / `do I remember <query>`

Bare `mini-me:remember` with no text → briefly explain store vs query syntax.

## Store workflow

1. Parse the payload after `remember:` / `remember that` (trim). If empty, ask what to store.
2. Infer a short **title** (few words) and optional **tags** from the content:

   | Tag | When |
   |-----|------|
   | `link` | URL present |
   | `code` | code fence, snippet, command, config fragment |
   | `search` | “where to look”, docs path, query string, “search in …” |
   | `place` | path, host, cluster, folder, “lives in …” |
   | `secret` | password, token, key, credential (see Secrets below) |
   | `note` | default / leftover |

   User can force tags: `remember: [link, place] prow unit logs → https://…`
3. Append **after** `<!-- entries below`…`-->` in `data/memory.md` (create marker if missing):

```markdown
### <title>
- tags: tag1, tag2
- saved: YYYY-MM-DD
- body: <one-line or short prose>

\`\`\`<lang optional>
<code if any>
\`\`\`
```

   - Prefer keeping URLs/paths in `body:` (or a `link:` / `place:` line).
   - For multi-line code, use a fenced block under the entry; keep `body:` as a one-line hint.
4. Confirm briefly: title, tags, where stored. Do not ask for approval unless empty/unclear.
5. If the same message also asks something else, store first, then continue.

### Secrets

- If the user pastes a **password / token / key**: store only if they insist on the literal value; otherwise rewrite to a **hint** (e.g. `Bitwarden: “prow bot”`, `env: OVN_TOKEN`) and say so.
- Always tag `secret` when credential-like.
- Remind once that `data/memory.md` is plaintext (not a vault).

## Query workflow

1. Read all of `data/memory.md`.
2. Match the query against titles, tags, body, links, places, and code (case-insensitive). Prefer stronger hits (title/tag) over weak body substring.
3. Return matching entries (title, tags, body/link/code). If many, show the best few and offer to narrow.
4. If none: say so; do not invent memories.
5. Do **not** modify `data/memory.md` on query.

## Do not

- Put memories in `data/todos.md` or `data/projects.md`.
- Delete entries unless the user asks to forget/remove a specific memory (then remove that `###` block only).
- Dump the entire memory file unprompted when a narrow query was asked.
