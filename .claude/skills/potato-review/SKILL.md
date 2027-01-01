---
name: potato-review
description: Independently review an implemented feature or fix (specs/NNN-slug) against its spec, plan or fix file. Reruns the validation, checks the evidence for every requirement, finds real bugs and scope creep, and records a verdict in the plan. Use when the user wants to review, verify, audit or check implemented work before shipping.
argument-hint: <specs/NNN-slug>
allowed-tools: Bash, Read, Edit, Write, Glob, Grep, AskUserQuestion, Agent, Skill
---

# potato-review

Judge the work as an outsider: does the code do what the spec says, is the evidence real, and are there bugs? Run in a fresh session, not the one that wrote the code.

`T` = `python3 ${CLAUDE_SKILL_DIR}/../potato-spec/scripts/spectool.py`. Record file `R` = `plan.md` for a feature, `fix.md` for a fix.

## Steps

1. **Gate.** Level `L` = `level N` in the argument, else the first line of `T level`. Folder from the argument, else `T find`. Feature: `plan.md` Outcome filled in. Fix: `fix.md` Evidence filled in. If not, name the skill to run first and stop.
2. **Read.** CLAUDE.md, `spec.md` (or `fix.md`), the plan's Steps and Validation, and the diff: `git diff $(git merge-base HEAD <default branch>)` plus uncommitted changes. The default branch is from `git symbolic-ref refs/remotes/origin/HEAD`, else `main`. Don't read Outcome or Progress yet: form your own view first.
3. **Check the code.** Read the diff for real problems only:
   - bugs: wrong logic, unhandled errors or edge cases from the spec, broken existing behaviour
   - security: injection, secrets, unsafe input handling
   - scope: changes the plan or spec didn't ask for
   - weakened tests: skipped, deleted or loosened assertions
   - code rules: read each `.claude/rules/*.md` whose `paths:` match a changed file, and report violations in changed lines only, one finding per broken rule line (not per file), with the rule file and a short quote in Finding (`rules/python.md`: "never a bare except"). Severity `low`, or `medium` when the rule protects correctness or security. Skip generated and vendored files (`node_modules`, `bin`, `obj`, `dist`, lock files) and anything the project's CLAUDE.md or linter config allows.
   - break it: name at least 3 ways this change can break (bad or empty input, an error path, an existing caller, state left behind) and check each by reading the code or running it. Note each for `Break checks`.
   No other style or taste comments. For a large diff, split it by area with `Agent`.
4. **Security check.** If the diff changes authentication or authorization, input handling (parsing, validation, queries, file paths, shell commands built from input), secrets or credentials, or dependencies (manifests or lock files), run the native `/security-review` once for the whole diff with the `Skill` tool (skill `security-review`), never in split agents. Its report is input to this review, not your reply: ignore its "final reply must contain the report" line and continue at step 5. Keep only findings in files the diff changed, keep their severity (high, medium, low), and add each as a finding with `security-review:` at the start of Finding; when it matches one of your own findings (same place and problem), keep one row. Not available or fails: finish with your own checks.
5. **Rerun the proof.** Run every Validation command except the full test suite (fix: the test from `fix.md`), plus the tests for what the diff changes, picked by a filter. Never run the full suite here: it runs once, at the end (potato-ship, or the flow after its last feature). Record what each command actually prints.
6. **Check the spec.** For each `R#` and `SC#` (fix: expected behaviour): find the test or evidence yourself and read it. Does it really test that behaviour, or only touch it? Missing or weak evidence is a finding. Only then read Outcome and Progress (fix: Change and Evidence): a claim there that you could not confirm is a finding.
7. **Record.** Remove any old `## Review`, then add the new one at the end of `R`:

   ```
   ## Review

   Date: <YYYY-MM-DD> · Verdict: Pass | Changes needed
   Security check: ran (<areas>), <n> findings | not needed (<reason>) | skipped (<cause>)

   Break checks:
   - <way it can break>: <how checked>, <result>

   | # | Severity | Where | Req | Finding |
   |---|---|---|---|---|
   | F1 | high | `path:line` | R2 | what is wrong and how it shows |
   ```

   Severity: `high` (requirement not met, bug, security), `medium` (weak evidence, scope creep), `low` (worth fixing, not blocking). Any high or medium means `Changes needed`. No findings: write `No findings.`
8. **Decide.** Pass: reply in one line with `Next: /potato specs/NNN-slug`. Changes needed: show the findings table and ask one `AskUserQuestion` (level 3-4: take `Hand to implement` without asking and log it under Review as decided by agent):
   - `Hand to implement (Recommended)`: add each finding as a new `- [ ]` step in `plan.md` Steps (`**S#** (review F1): ...`), reply `Next: /potato specs/NNN-slug`. The plan stays approved: these steps came from your choice.
   - `Fix now`: fix in this session, rerun steps 3-6, update the table (`fixed` per finding) and the verdict, and note under Review that the reviewer fixed them.
   - `Accept as is`: set `Verdict: Pass`, and log each accepted finding with your reason under Review.

## Rules

- Evidence is a command you ran in this session and its output. Never trust the Outcome table without checking.
- Every finding names where it is and how it shows. No finding without proof.
- Don't change code unless the user picked `Fix now`.
