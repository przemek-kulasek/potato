---
name: potato-ship
description: Close out a reviewed feature or fix (specs/NNN-slug). Marks it Done, suggests CLAUDE.md updates from what was learned, then commits, pushes and opens a pull request, asking before each step. Never commits to the default branch or merges. Use when the user wants to ship, finish, close out, commit or open a PR for planned work.
argument-hint: <specs/NNN-slug> [level N] [branch NAME]
allowed-tools: Bash, Read, Edit, Glob, Grep, AskUserQuestion
---

# potato-ship

Finish the work: record it as done, keep the lessons, and hand it over through git. The user decides each git step.

`T` = `python3 ${CLAUDE_SKILL_DIR}/../potato-spec/scripts/spectool.py`. Record file = `plan.md` for a feature, `fix.md` for a fix.

## Steps

1. **Gate.** Level `L` = `level N` in the argument, else the first line of `T level`. At level 3-4, any question after this point: don't ask, pick the recommended option and log it under Outcome as decided by agent at level L. Folder from the argument, else `T find`.
   - Feature: `## Review` in `plan.md` says `Verdict: Pass`. No review or not Pass: ask `Ship without a passing review?` (`No, review first (Recommended)` / `Yes, ship anyway`). On Yes, note it under Outcome.
   - Fix: `fix.md` Evidence filled in. Review is optional.
2. **Branch.** `git branch --show-current`. Level 3-4 on the default branch: switch to the branch the argument names with `branch <name>` (create it if missing), else create `build/<slug>` (`<slug>` = the folder name), and continue. Level 1-2 on the default branch: stop and say `On <branch>. Run /potato-implement or create a branch first.` Commit to the default branch only if the user said so explicitly in this conversation.
3. **Lessons.** Read the record file's Decision log, Surprises and Review. Pick only what a future session would get wrong without it (a missed command, a trap, a convention). Propose the exact CLAUDE.md lines (potato-context rules: short, verifiable, under 200 lines). Nothing worth keeping: skip silently. Else one `AskUserQuestion`: `Add these` / `Skip`.
4. **Done.** Set the spec (or `fix.md`) header to `Status: Done · ... · Done: <today>`.
5. **Full suite.** Run the project's full test suite once (CLAUDE.md names the command), unless the caller says it runs later, or the record file shows a full-suite pass and no code changed since. A failure: show it and stop (`Next: /potato:fix`); don't commit.
6. **Commit?** Follow `${CLAUDE_SKILL_DIR}/../potato-commit/SKILL.md` (Conventional Commits, no AI attribution, files staged by name, its `Commit` / `Edit` / `Copy only` question; `Copy only` counts as stop here). Use the spec's Why for the body and add `Refs: specs/NNN-slug`. Level 3-4: commit without asking.
7. **Push?** Level 3-4: skip steps 7-8 and say the branch is ready to push. Else one `AskUserQuestion`: `Push <branch> to <remote>` / `Stop here`. Push with `-u`.
8. **PR?** Show the title (the commit subject) and body: summary from the spec's Why, the evidence table from Outcome, the review verdict, and a link to the spec folder. One `AskUserQuestion`: `Open PR` / `Open as draft` / `Stop here`. Use `gh pr create`. Already has a PR: say so and skip.
9. Reply in one line: what was done (Done, commit hash, PR URL) and what was skipped.

## Rules

- Ask before every push and PR, at every level. Ask before every commit at level 1-2. "Stop here" ends the skill with the work so far kept.
- Never merge, force-push, rebase or delete branches.
- No AI attribution in commits or PRs (no `Co-Authored-By`, no `Generated with`).
- Never commit to the default branch unless the user said so.
- A git or gh error: show it and stop. Don't retry with different flags.
