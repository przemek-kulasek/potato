---
name: potato-implement
description: Implement an approved plan (specs/NNN-slug/plan.md) step by step, run each step's check, track progress in the plan, and prove at the end that every spec requirement is met. Use when the user wants to implement, build, execute or continue a planned feature.
argument-hint: <specs/NNN-slug> [level N] [branch NAME]
allowed-tools: Bash, Read, Write, Edit, Glob, Grep, AskUserQuestion, Agent
---

# potato-implement

Build what the approved plan says, check each step, and prove the spec is met. Works on its own and stops only when it must (L3).

`T` = `python3 ${CLAUDE_SKILL_DIR}/../potato-spec/scripts/spectool.py`.

## Steps

1. **Gate.** Level `L` = `level N` in the argument, else the first line of `T level`. Folder from the argument, else `T find`. Both `spec.md` and `plan.md` must say `Status: Approved`. If not, name the skill to run first and stop.
2. **Read first.** CLAUDE.md, `spec.md`, `plan.md` (including Progress, to resume where the last session stopped, and any steps added by a review).
3. **Branch.** On the default branch, create the branch the argument names with `branch <name>`, else `feat/NNN-slug` (level 1-2) or `build/<slug>` (level 3-4, slug = the spec folder name); if it exists, switch to it. On another branch, keep it. Never commit to the default branch unless the user said so.
4. **Each open step**, in order:
   1. Implement it, following the plan and the repo's conventions.
   2. Run its `check:` command. Fix until it passes. A check that would run the full test suite: run only the tests for what the step changed.
   3. Tick it (`- [x]`) and add a Progress line: `<YYYY-MM-DD HH:MM> S#: done, <check> passed`.
   4. Choices the plan didn't settle go in the Decision log, surprises in Surprises, each with the reason.
5. **Validate.** Run every Validation command except the full test suite (the whole test command with no filter, end-to-end tests and coverage included): in its place run only the tests for what the change touches. The full suite runs once, at the end (potato-ship, or the flow after its last feature). Then go through `spec.md`: each `R#` and `SC#` needs evidence (a test name or a command with its result). Fix gaps.
6. **Outcome.** Fill in Outcome in `plan.md`: what was delivered, a table `requirement | evidence | result`, and anything left.
7. Reply in max 5 lines: done or not, pass count (e.g. `R: 7/7, SC: 2/2`), anything left, the changed files count, and `Next: /potato specs/NNN-slug (fresh session recommended)`. Don't commit.

## When to stop and ask

Ask (one `AskUserQuestion`) only when:
- the spec or plan is wrong or impossible as written,
- two requirements, or the code and the plan, conflict,
- a step needs an action that is risky or hard to undo (deleting data, migrations, external services, new dependencies the plan didn't name),
- a check still fails after 3 real attempts.

Everything else: decide, log it with the reason, continue.

Level 3-4: don't ask. Pick the recommended option (for a risky action or a check that keeps failing, that is to stop and report), and log it in the Decision log as decided by agent at level L.

If the answer changes the spec, set `spec.md` back to `Status: Draft`, record the change, and stop with `Spec changed. Run /potato-spec specs/NNN-slug to re-approve.` A plan change the user approves goes in the Decision log.

## Rules

- Never weaken, skip or delete a test to make it pass. Never claim a pass without having run the command.
- Stay in scope: only what the plan and spec ask. Note unrelated problems under Surprises; don't fix them.
- `plan.md` is the memory: update it as you go, so a fresh session can resume from it.
- No commits, pushes or PRs unless the user asks.
