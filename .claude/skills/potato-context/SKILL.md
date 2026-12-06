---
name: potato-context
description: Create or update the project's CLAUDE.md, a short file with what an AI agent can't learn from the code (commands, conventions, gotchas, boundaries). Scans the repo and asks only for what it can't find. Use when the user wants to set up, write, improve, audit or update CLAUDE.md, AGENTS.md or project context for AI agents.
argument-hint: [focus or new facts to add]
allowed-tools: Bash(git *), Bash(ls *), Bash(wc *), Read, Write, Edit, Glob, Grep, AskUserQuestion
---

# potato-context

Keep CLAUDE.md short and true. Claude reads it at the start of every session, so every line costs attention on every task.

Template: `${CLAUDE_SKILL_DIR}/template.md`.

## Steps

1. **Target.** Use the existing `CLAUDE.md` or `.claude/CLAUDE.md` (not both: if both exist, ask which to keep). None: create `./CLAUDE.md`. Only `AGENTS.md` exists: create `CLAUDE.md` starting with `@AGENTS.md` and add only what is missing.
2. **Scan.** README, manifests (`package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `Makefile`, ...), CI config, lint and format config, `.claude/` (skills, hooks, settings), existing `CLAUDE.md`, `AGENTS.md`, `.cursorrules`, `.github/copilot-instructions.md`, and `git log --oneline -20`. Note commands (including the start command, its health check and where logs go), the test setup, conventions and traps.
3. **Ask** only what the scan can't answer (one `AskUserQuestion`, max 4, recommended option first; repeat for more): project purpose and priorities, missing or unclear commands, boundaries (ask first / never), conventions that break from the defaults. Skip anything already known.
4. **Draft** from the template. Existing file: keep what is still true, cut what is stale, wrong or derivable from the code, add what is missing. Check every command and path against the repo.
5. **Approve.** Show the full proposed file (or the diff for an existing one) and the line count. One `AskUserQuestion`: `Approve` / `Changes`.
6. Write it. Reply in one line: path and line count, plus a hook suggestion if step 4 found a rule that must never be broken (see Rules).

## What goes in

| In | Out |
|---|---|
| Exact commands with flags (test, single test, lint, build) | Anything Claude finds by reading the code |
| Conventions you can check, with the reason when it isn't obvious | Vague advice ("write clean code") |
| Gotchas: misleading code, required env vars, order of steps | Step-by-step procedures (make a skill) |
| Boundaries: Always / Ask first / Never | Rules for one folder only (nested CLAUDE.md or `.claude/rules/` with `paths:`) |
| One-line pointers to workflows (`specs/`, the potato flow) | A list of skills (Claude sees skill descriptions on its own) |
| | Secrets, tokens, URLs with credentials, personal preferences (`CLAUDE.local.md`) |

## Rules

- Under 200 lines; aim for under 80. Each line must pass: "Would Claude get this wrong without it?"
- Rules that must never be broken (no pushing to main, no editing `.env`) are only advice here. Keep the line, and suggest a hook or a permission deny rule.
- No contradictions: Claude may pick either side. Fix them when found.
- Never use emphasis (IMPORTANT, caps) to force a rule. A rule that keeps getting missed belongs in a hook or means the file is too long.
- Markdown headings and short bullets. No em dashes.
