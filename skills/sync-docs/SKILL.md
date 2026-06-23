---
name: sync-docs
description: At the end of a workspace session, read the full git diff and conversation context, then surgically update only the affected doc files in valid-docs/ (or docs/, README.md, etc.) to reflect every change made — new files, renames, deletions, refactors, intent behind the work. Keeps project documentation as a reliable single source of truth across workspace sessions. Use this skill whenever the user says "sync docs", "update the docs", "docs are stale", "end of workspace docs sync", "/sync-docs", or whenever a workspace session is finishing and docs should catch up to the code that was just written.
---

# sync-docs

At the end of a workspace session the docs are almost always behind. This skill reads what changed and WHY, then updates each affected doc file with surgical precision — no wholesale rewrites, no new docs invented from thin air.

## What this is NOT

- Not a full doc rebuild. That's `update-docs`.
- Not a style pass. Facts only.
- Not comprehensive coverage of every file. Only docs that are actually wrong or incomplete after this session's changes.

---

## Step 1 — Read the workspace diff

```bash
git diff origin/main...HEAD --stat
git diff origin/main...HEAD
```

If there's no `origin/main` (standalone repo), fall back to `git diff HEAD~1...HEAD` or `git log --oneline -10`.

Note every file that was **added, deleted, renamed, or modified**. For each changed file, note:
- What the file is (component, route, model, config, script, test, etc.)
- What changed in it (new function added, old function removed, renamed symbol, new dependency, etc.)

---

## Step 2 — Read the conversation context

Check `.context/` at the repo root for any files left by the workspace session — transcripts, notes, plans, summaries. Also check `.context/` in the current working directory if different.

```bash
ls .context/ 2>/dev/null
```

Read whatever's there. The goal: understand the **intent** behind the changes. "Why did we add this file? What problem were we solving? What did we refactor and why?" The diff shows the what; the context shows the why. Both matter for writing good doc updates.

If there's no `.context/`, rely on commit messages (`git log origin/main..HEAD --format="%s%n%b"`) and code comments.

---

## Step 3 — Find the doc home

Look for docs in this order, take the first that exists:

1. `valid-docs/` at repo root
2. `docs/` at repo root
3. `README.md` at repo root (single-file projects)
4. Any other doc folder mentioned in `CLAUDE.md` or `.claude/` config

If none exists, say so and stop — this skill updates docs, it doesn't create them from scratch (use `update-docs` for that).

List the doc files:

```bash
ls valid-docs/   # or docs/ etc.
```

---

## Step 4 — Map changes to docs

For each changed file from Step 1, decide which doc(s) it affects. Common mapping:

| Changed file type | Likely affected doc |
|-------------------|---------------------|
| New route / page | `codemap.md`, `frontend.md` or `backend.md` |
| New model / schema | `data-model.md`, `backend.md` |
| Renamed file/module | `codemap.md` + whichever domain doc references the old name |
| Deleted feature | All docs that mention it |
| New dependency added | `overview.md` or `tech-stack.md` |
| Config change | `deployment.md` or `overview.md` |
| New skill / script | `codemap.md` |
| Refactored internals | Domain doc (frontend/backend) if the public interface changed; skip if purely internal |

Build a list: `{doc_file → [list of changes to apply]}`. Only include docs that genuinely need updating — leave the rest untouched.

---

## Step 5 — Update each doc, one at a time

For each doc in the list:

1. **Read the current doc** in full.
2. **Identify stale sections**: references to deleted files, old names, outdated counts ("3 routes" when now there are 4), missing entries for new things.
3. **Make the minimal edit**: update the stale fact, add the new entry, remove the deleted reference. Match the existing style and formatting exactly — don't reformat paragraphs that weren't touched.
4. **Do not add sections** unless a genuinely new concept was introduced that has no home anywhere in the current docs.
5. **Do not summarize** what you changed at the end of each doc — just update the facts silently.

Be especially careful with:
- **codemap.md** — file paths, directory structure listings. Must match `ls` output exactly.
- **data-model.md** — field names, types, relationships. Verify against the actual schema/model files.
- **overview.md** — high-level statements. Only update if the session fundamentally changed what the project does or how it's structured.

---

## Step 6 — Update the sync point

If `valid-docs/README.md` (or equivalent index doc) has a sync point like:

```
Last synced: abc1234 | 2025-01-15
```

Update it to the current HEAD commit and today's date:

```bash
git rev-parse --short HEAD
date +%Y-%m-%d
```

---

## Step 7 — Report

After all edits, report briefly:

```
sync-docs complete.
  Updated: codemap.md (added skills/sync-docs entry), backend.md (new sync-docs route)
  Unchanged: overview.md, data-model.md, frontend.md
  Skipped: deployment.md (no deployment changes)
```

One line per doc. No essay. If something was ambiguous or you weren't sure whether a change required a doc update, say so explicitly rather than silently skipping.

---

## Edge cases

**Doc doesn't exist for something that changed** — note it in the report as "no doc covers X — consider running update-docs to add coverage." Don't create the file yourself here.

**Massive diff, many docs** — work through them methodically. Don't skip a doc because there are many. The whole point is completeness.

**Conflicting information in context vs. diff** — the diff is ground truth. The context explains intent but the code is what's actually there.

**No docs exist at all** — stop and tell the user: "No doc home found. Run update-docs first to generate valid-docs/, then sync-docs can keep it current."
