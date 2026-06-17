# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Purpose

`ozskills` is a personal Claude Code skill library, distributed as a marketplace plugin (`.claude-plugin/plugin.json`). It holds two kinds of things:
- **Asıl skiller** (the product) — under `skills/`. The plugin auto-discovers and ships these.
- **Meta skiller** (the tooling) — under `skills-for-this-repo/`. Used to build/maintain the library; NOT shipped by the plugin.

## Layout

```
.claude-plugin/plugin.json   # marketplace manifest (auto-discovers skills/)
skills/<name>/SKILL.md       # shipped skills
skills-for-this-repo/        # meta skills (dev tooling, not shipped)
  skill-creator/             # Anthropic's official skill-creator, vendored + a thin repo wrapper
  skill-maintainer/          # audits & standardizes skills (report → approve → fix)
rules/skill-authoring.md     # THE standard — single source of truth for all skills
```

## Rules — read these, they are not optional

**`rules/skill-authoring.md` is the single source of truth** for frontmatter, naming, file structure, and where skills go. Before creating or editing any skill, read it and obey it. The validator at `skills-for-this-repo/skill-creator/scripts/quick_validate.py` enforces the hard subset — a skill that fails it does not merge.

## Meta skills

- **skill-creator** — Anthropic's official skill (vendored verbatim) wrapped with a repo preamble/postamble. Creates new skills into `skills/<name>/`, then registers them per the plugin step.
- **skill-maintainer** — audits skills against `rules/`, reports findings, applies fixes only after approval.

These live in `skills-for-this-repo/`, which the plugin does NOT auto-discover. They are meant to be installed **user-scope** (`~/.claude/skills`) so they work from any project — see README for the symlink + env-var setup.

### Hard rule: never write into the host project

Because these run from anywhere, both skills resolve the ozskills repo BEFORE writing anything and write ONLY there — never into the project they happen to be invoked from. Resolution order: CWD walk-up for the `plugin.json` `"name": "ozskills"` marker → `$OZSKILLS_HOME` → clone `$OZSKILLS_GIT` → else stop and ask. If invoked from elsewhere, they commit and offer to push so work isn't lost on an ephemeral clone. The operative copy of this procedure lives inside each skill's SKILL.md (they must be self-contained when installed individually).
