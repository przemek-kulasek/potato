---
name: potato
description: One command for the whole potato flow. Works out the next step from what you give it (a new app idea, a feature, a bug, a spec folder or number, or nothing) and runs it, sets the autonomy level (1-4), and opens the status board. Use when the user wants to start, continue, see what is next, build a new app or idea, add a feature, fix a bug, set the potato level, or see the board.
argument-hint: [idea | feature | bug | specs/NNN-slug | NNN | level N | board] [--level N]
allowed-tools: Bash(python3 *), Bash(git *), Bash(ls *), Read, Glob, Grep, Skill, Workflow, AskUserQuestion
---

# potato

Route the user to the right potato step and run it. Decide the step yourself; ask only when unsure.

`T` = `python3 ${CLAUDE_SKILL_DIR}/../potato-spec/scripts/spectool.py`.

## Steps

1. **Board.** Argument is `board` (or `board --port N`): run the `potato-board` skill with the rest of the argument and stop.
2. **Level.** Argument is `level N`: run `T level N`, show its output, and stop. Argument has `--level N`: remove it, check N is 1-4, and use it for this run only (`L` = N). Else `L` from `T level`.
3. **Context.** No `CLAUDE.md`, `.claude/CLAUDE.md` or `AGENTS.md`, and the repo has code (`git ls-files` lists source files): run the `potato-context` skill first, then continue.
4. **Pick the step** from the argument:
   - **None**: run `T next --level L`. `nothing open` and no `specs/` folders: ask for the idea in plain text and stop. `nothing open` with folders: reply `Nothing open. Start new work with /potato <idea, feature or bug>.` and stop. First line ends with `/potato-architect`: offer it as `(Recommended)` first, before any build mode offer. Else level 3-4 and `T roadmap` shows `"status": "Approved"` with a feature not `done`: offer `/potato-flow` (build mode: builds the whole roadmap) as `(Recommended)` first. Else show the lines and ask one `AskUserQuestion` with the first line as `(Recommended)` and up to 3 others.
   - **Folder or number** (`specs/NNN-slug`, `NNN`): run `T next <it> --level L`. Exit 2: show the list it prints and stop. `done`: say so, then show `T next --level L`.
   - **Text**: classify it with the table below. Unsure between two kinds: one `AskUserQuestion`, most likely kind first.
5. **Run it.** `/potato-flow <folder>`: run the potato-flow workflow with the Workflow tool, argument `<folder>`. `/potato-flow` (build mode): run it with no folder, `--level L` when `--level` was given. Any `/potato-<skill> <arg>`: run that skill with the Skill tool. Add `level L` to the argument when `--level` was given.
6. **End** with one line `Next: /potato <folder>` for the folder the step worked on (`Next: /potato` when there is none).

## Classify text

| Kind | Signs | Step |
|---|---|---|
| App or epic | a new product, "build an app", several features or user groups, a roadmap | potato-idea `<text>` |
| Feature | one capability with new behaviour, needs a spec | potato-spec `<text>` |
| Fix | a bug, error, regression, or a change that fits one sentence and a test | potato-fix `<text>` |

## Levels

| Level | Implement and review | Approvals and questions after the interview |
|---|---|---|
| 1 Guided | one skill at a time, the user starts each | user |
| 2 Balanced (default) | potato-flow loop | user |
| 3 Auto | automatic | agent approves spec and plan, picks recommended options |
| 4 Full | automatic | agent, also approves the roadmap |

## Rules

- Never push, merge or open a pull request without the user's confirmation, at any level.
- `--level N` never changes `specs/settings.md`. Only `level N` does.
- Single skills still work when called directly; they read the level themselves.
