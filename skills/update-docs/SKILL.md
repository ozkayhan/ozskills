---
name: update-docs
description: Build and refresh a self-contained `valid-docs/` folder of Markdown files that fully describe a codebase — overview, tech stack, architecture, code map, data model, and per-area docs (frontend/backend/etc.) — so a future LLM can read `valid-docs/` instead of the whole repo and know exactly what lives where and how it works. Works on ANY project (web app, CLI, library, mobile, backend service, monorepo) and is fully language/framework agnostic. Use this skill whenever the user wants project documentation created, updated, refreshed, synced, or brought up to date; whenever they mention `valid-docs`, a "code map", "architecture docs", documenting the codebase, "make the docs current", or stale/missing/outdated documentation; and whenever the codebase has changed and the docs should catch up — even if they don't say the word "docs". The skill detects whether docs are missing, partial, or stale and guarantees the result reflects the current code.
metadata:
  homepage: https://github.com/ (ozskills)
  audience: any repository
---

# update-docs

Produce a `valid-docs/` directory at the repo root: one folder of Markdown files that, read together, describe the **entire** current codebase — what it is, what it's built with, how it's structured, where every important thing lives, and how it works. The goal is token efficiency: a future agent reads `valid-docs/` first and jumps straight to the right file/module instead of scanning the whole tree.

The job is not "write some docs once." It is **reconcile docs with reality and guarantee they are current.** Old docs are evidence, not truth — every claim gets verified against the code that exists right now.

## When you finish, this must be true

1. `valid-docs/` exists at the repo root with a complete, accurate doc set for *this* codebase.
2. Every statement in every doc reflects the code as it is **now** — no stale claims, no references to deleted/renamed paths.
3. `valid-docs/README.md` records a **sync point** (the git commit the docs describe + date) so the next run can tell what changed.
4. **`valid-docs/` is the single source of truth — there is exactly one doc home in the repo.** Any pre-existing documentation folder (`docs/`, `documentation/`, `wiki/`, etc.) has been folded in and then removed, so the repo is never left with two parallel doc sets the reader has to choose between.
5. You can state plainly: the docs are current. If anything was too large/ambiguous to fully verify, say so explicitly in the closing summary rather than implying full coverage.

## Operating principle: agnostic, evidence-first

Do not assume a stack. Detect it. A doc file exists only if the codebase justifies it — a CLI tool gets no `frontend.md`; a pure library gets no `deployment.md`. Adapt the doc set to what you find. Never invent architecture that isn't in the code.

---

## Workflow

### Phase 0 — Locate the repo root and ALL existing docs

Find the repo root (where `valid-docs/` belongs):

```bash
git rev-parse --show-toplevel 2>/dev/null || pwd
```

Then survey **every** place documentation could already live — not just `valid-docs/`:

```bash
# the canonical set (if a prior run made it)
ls -la valid-docs/ 2>/dev/null && echo "--- existing index ---" && cat valid-docs/README.md 2>/dev/null
# any OTHER pre-existing doc home — evidence AND a duplication risk to resolve
find . -maxdepth 2 -not -path '*/.git/*' -type d \( -iname docs -o -iname doc -o -iname documentation -o -iname wiki \) 2>/dev/null
# root-level long-form docs (ARCHITECTURE.md, DESIGN.md, etc. — README excluded, it stays)
ls *.md 2>/dev/null
```

Scenarios, all handled the same way downstream — and all converge on **one** doc home (`valid-docs/`):
- **No docs anywhere** → full build.
- **`valid-docs/` partial** (some files, or no recorded sync point) → fill gaps + verify what's there.
- **`valid-docs/` stale** (sync point recorded, code has moved on) → diff and reconcile.
- **Docs exist elsewhere** (`docs/`, `documentation/`, root `ARCHITECTURE.md`, …) → treat them as **evidence** in Phase 1, fold every still-true claim into `valid-docs/`, then remove the old set in Phase 5. Never leave two parallel doc folders behind.

### Phase 1 — Read the codebase reality

Build a real picture before writing anything. Use git when available; fall back to `find`/`ls` otherwise.

**Read any pre-existing docs found in Phase 0 first** — `docs/`, `documentation/`, root `ARCHITECTURE.md`, an old `valid-docs/`. They are **evidence, not truth**: a fast index of what the authors thought mattered and why. Mine them for rationale and pointers, then verify every claim against current code before it survives into `valid-docs/`. Discard whatever no longer matches.

Detect the **sync delta** if a prior sync point exists. The index stores the commit the docs describe (see Phase 4). Compare it to now:

```bash
# Files changed since the docs were last synced (PREV_SHA from valid-docs/README.md):
git diff --stat <PREV_SHA>..HEAD 2>/dev/null
git log --oneline <PREV_SHA>..HEAD 2>/dev/null
```

Changed files tell you *where to focus*. They do **not** let you skip verification of unchanged areas — a doc can be wrong even if its code never moved (it may have been wrong from the start). Treat the delta as a priority signal, not a whitelist.

Map the structure and stack:

```bash
git ls-files 2>/dev/null | head -400 || find . -type f -not -path '*/.git/*' | head -400
```

Identify, from actual files (not assumptions):
- **Project type & languages** — from manifests (`package.json`, `pyproject.toml`/`requirements.txt`, `go.mod`, `Cargo.toml`, `pom.xml`/`build.gradle`, `composer.json`, `Gemfile`, `*.csproj`, etc.) and file extensions.
- **Tech stack & key dependencies** — read the manifest(s); note frameworks, runtimes, build tools, test runners, key library versions.
- **Entry points** — `main`, server bootstrap, CLI entry, `index.*`, route registration, app factory — follow the code to understand initialization flow.
- **Top-level structure** — what each major directory is for; file layout and naming conventions.
- **Data model** — schemas, migrations, ORM models, `*.sql`, type definitions for core entities; relationships and constraints.
- **Config & environment** — env vars, config files, feature flags (names only — never copy secret *values*); which settings affect behavior.
- **Architecture & boundaries** — how the pieces talk (HTTP, queue, RPC, imports), notable patterns, layering, and **why those boundaries exist**.
- **Request/response flows** — trace a typical user request or operation through the codebase: entry → routing → business logic → persistence → response. Capture error cases and exceptions.
- **State management** — where state lives, how it's initialized, persisted, and mutated. Concurrency and synchronization strategies if relevant.

**For anything non-trivial, open the actual files. Don't document a module from its name alone.** If architecture description will go in the docs, read the actual implementation and trace the flow to capture reality. A file name or directory structure is not a substitute for reading the code.

For large or unfamiliar repos, this exploration is the expensive part — it parallelizes well. If subagents are available, fan out read-only exploration over independent subtrees (e.g. one per top-level dir) and merge findings. Each explorer returns facts grounded in files it read, not guesses.

### Phase 2 — Decide the doc set

**Your goal: an LLM reading `valid-docs/` understands every fine-grained detail of the codebase and never needs to re-read the source.** Build docs thorough enough that nothing is lost in translation.

Use Markdown fully — ASCII diagrams, tables, code blocks, lists, section hierarchy. No length limit for a given doc. "As long as it needs" not "as short as possible." A complex system's `architecture.md` may be 2000 words; a simple CLI's may be 200. Both are right if they capture reality completely.

Always produce:
- **`README.md`** — index + sync point + one-line pointer to each doc (the manifest a future agent reads first).
- **`overview.md`** — what this project is, who/what it's for, the 30-second mental model.
- **`tech-stack.md`** — languages, frameworks, key libraries, build/test/run tooling, versions where they matter.
- **`architecture.md`** — high-level structure, the major components and how they interact, key design decisions and *why* (capture rationale where the code or commit history reveals it).
- **`code-map.md`** — the navigation file. Directory-by-directory / module-by-module: what lives where, entry points, where to go to change X. This is the highest-value file for token efficiency — be concrete with real paths.

Add **only if the codebase justifies them**:
- `frontend.md` — UI structure, components, routing, state, styling (if there's a UI).
- `backend.md` — services, request lifecycle, business logic layout (if there's server-side logic).
- `api.md` — endpoints/contracts, RPC, GraphQL schema, public surface (if an API exists).
- `data-model.md` — entities, relationships, schema, migrations (if there's persistent data).
- `data-flow.md` — how data moves through the system (if non-obvious).
- `testing.md` — how tests are organized and run (if a test suite exists).
- `deployment.md` — build/release/runtime, CI, infra, env config (if deployment artifacts exist).
- `conventions.md` — coding conventions, patterns, gotchas a contributor must know.
- Domain-specific files for whatever the project actually is.

Prefer a handful of focused files over one giant file or dozens of tiny ones. Each file should stand alone and be worth loading on its own.

### Phase 3 — Write / reconcile each doc

For each doc:
- **Verify before you write.** If updating, check each existing claim against current code. Correct what drifted, delete what's gone, add what's new. If creating, ground every statement in a file you read.
- **Be exhaustively detailed, not terse.** Include every important detail: state machine transitions, request/response shapes, error conditions, boundary cases, parameter constraints, timing assumptions, failure modes. An LLM reading this should never have to return to the source code for clarification. Use tables, ASCII diagrams, pseudocode blocks, state charts — whatever makes the detail clear.
- **Be concrete and navigational.** Real paths (`src/auth/session.ts`), real names, real entry points, real function/method signatures. A future agent should be able to act on it without re-scanning. Prefer `path:symbol` references that point at where things live.
- **Explain the why, not just the what** — especially in `architecture.md`. The reason a boundary exists is what saves the next reader. Include design trade-offs, constraints that motivated decisions, and failure cases that informed the design.
- **Capture the fine-grained flow.** For non-trivial subsystems: data flow diagrams, call sequences, state transitions, fork/join points, exception paths, rollback behavior. If a future reader can't trace a request or a data mutation through the system from the docs alone, add more detail.
- **Stay current-state.** Describe how it works now. Don't narrate history or migrations-in-progress unless that *is* the current reality.
- **No secrets.** Reference env var *names* and config *keys*; never copy secret values, tokens, or credentials into docs.
- **English always**, regardless of the repo's or user's language.

Keep each file *organized* with clear sections and headings, but don't limit depth. Write for an LLM first (completeness, fine grain) and a new engineer second (scannability). If a section grows to 50 lines of dense material, add subsection headers; if it stays cohesive, let it breathe.

### Phase 4 — Stamp the sync point

The sync point is what makes "are these current?" answerable next time. Put it at the top of `valid-docs/README.md`:

```bash
git rev-parse HEAD 2>/dev/null   # the commit the docs now describe
```

`README.md` structure:

```markdown
# valid-docs — <project name>

> **Synced to:** `<full-commit-sha>` (`<short-sha>`) — <YYYY-MM-DD>
> Regenerate/refresh with the `update-docs` skill. These docs describe the
> codebase at the commit above; if HEAD has moved, re-run to reconcile.

Read this folder before exploring the source — it maps the whole codebase.

## Documents
- [overview.md](overview.md) — what this project is
- [tech-stack.md](tech-stack.md) — languages, frameworks, tooling
- [architecture.md](architecture.md) — components, boundaries, decisions
- [code-map.md](code-map.md) — where everything lives (start here to navigate)
- <one line per other doc that exists>
```

Use today's date from context if git/date is unavailable. If the repo is not a git repo, record `Synced to: (non-git working tree) — <date>` and note that the next run must diff by reading, not by commit.

### Phase 5 — Final guarantee pass

Before declaring done, do a verification sweep — this is what backs the "100% current" claim:

- **Path check** — every file path referenced in the docs still exists:
  ```bash
  # spot-check referenced paths; none should be missing
  ```
  Resolve or remove any dead reference.
- **Coverage check** — every major top-level directory / module appears somewhere in `code-map.md` (or is deliberately, explicitly out of scope, e.g. vendored deps).
- **Delta check** — everything in the `git diff` since the previous sync point is reflected: new modules documented, removed ones deleted, changed behavior updated.
- **Manifest check** — `tech-stack.md` matches the actual dependency manifest(s).
- **Index check** — `README.md` lists exactly the files that exist in `valid-docs/`, no more, no less, and the sync point is the current HEAD.
- **Single-source check** — only **once** `valid-docs/` has passed every check above and is the verified, most-current, most-complete set, remove any other pre-existing doc home found in Phase 0 (`docs/`, `documentation/`, `wiki/`, root `ARCHITECTURE.md`, …) so the repo has exactly one doc folder. Confirm their true content already lives in `valid-docs/` before deleting; do the deletion yourself — no approval needed — and record in the closing summary exactly what was removed. (Leave `README.md` and license/contributing files in place; they are not docs sets.)

Then write a closing summary to the user: what was created vs updated, **which old doc locations were absorbed and deleted**, the sync point, and — honestly — any area too large or ambiguous to fully verify. If everything checks out, say so plainly: `valid-docs/` is the single source of truth and is current as of `<sha>`.

---

## Notes

- **Idempotent by design.** Running twice with no code changes should produce no meaningful diff. Running after changes should touch only what changed plus the sync point.
- **Don't over-document.** The docs are a map, not a copy of the code. If a future reader can get it faster from the file itself, point there instead of transcribing it.
- **`.gitignore`:** mention to the user whether `valid-docs/` should be committed (usually yes — it's shared project knowledge) but don't decide for them.
