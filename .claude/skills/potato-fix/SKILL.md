---
name: potato-fix
description: Short path for bugs and small changes. Reproduce the problem, record it in specs/NNN-fix-slug/fix.md, write a failing test, fix the root cause, and prove it with evidence. Skips research, spec and plan. Use when the user reports a bug, error, regression or asks for a small change that fits in one sentence and a test.
argument-hint: <bug description | error | issue | specs/NNN-fix-slug>
allowed-tools: Bash, Read, Write, Edit, Glob, Grep, AskUserQuestion, Agent
---

# potato-fix

Fix one problem at its root, with a test that proves it. Light on paperwork, strict on evidence.

`T` = `python3 ${CLAUDE_SKILL_DIR}/../potato-spec/scripts/spectool.py`. Template: `${CLAUDE_SKILL_DIR}/template.md`.

## Steps

1. **Size.** Level `L` = `level N` in the argument, else the first line of `T level`. At level 3-4, any question after this point: don't ask, pick the recommended option and log it under Decisions as decided by agent at level L. If the change needs new behaviour that takes more than one sentence to describe, or touches many areas, stop and suggest `/potato-spec` instead.
2. **Reproduce.** Read CLAUDE.md. Find the code and reproduce the problem (run it, or write the failing test). Can't reproduce: ask the user for steps or input (one `AskUserQuestion`) and stop if still unclear.
3. **Record.** Argument is a fix folder whose `fix.md` says `Status: Draft` (for example one opened by potato-tidy): continue in it, keep what is filled, and skip `T new`. Else `T new "<short title>" --fix`, then write `fix.md` from the template: current and expected behaviour, root cause with `file:line`, and the test.
4. **Confirm.** Show 3 lines (expected behaviour, cause, planned change) and ask one `AskUserQuestion`: `Fix it` / `Changes`. On `Fix it`, set `Status: Approved`. Skip the question when the expected behaviour is beyond doubt (a crash, an error from valid input, a clear typo) and note that under Decisions.
5. **Branch.** On the default branch, create `fix/NNN-slug`. On another branch, keep it. Never commit to the default branch unless the user said so.
6. **Fix.**
   1. Write the test and run it: it must fail for the reason in Cause.
   2. Fix the root cause, not the symptom. Smallest change that does it.
   3. Run the test (must pass), then the tests for the area you changed (nothing else may break). Not the full suite: potato-ship runs it once, before the commit.
7. **Evidence.** Fill in Change and Evidence with the commands you ran and their real output.
8. Reply in max 3 lines: cause, change, evidence. End with `Next: /potato specs/NNN-fix-slug` (for a risky fix, say `/potato-review specs/NNN-fix-slug` comes first: security, data, many callers).

## Rules

- No fix without a test that failed first. If a test truly can't be written, say why under Decisions and give a manual reproduction instead.
- Never weaken, skip or delete an existing test to make the suite pass.
- Stay on this problem. Note other problems you see in the reply; don't fix them.
- No commits, pushes or PRs here (that is `/potato-ship`).
