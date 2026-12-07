# Plan: Security check in review

Status: Approved · Spec: spec.md (approved 2026-12-06) · Created: 2026-12-06 · Approved: 2026-12-06

## Context

- `.claude/skills/potato-review/SKILL.md` (49 lines): the only skill that changes. Today step 5 "Check the code" has one bullet for security ("injection, secrets, unsafe input handling") next to bugs, scope, weakened tests and code rules; step 6 "Record" writes `## Review` with the findings table (`| F1 | high | path:line | R2 | ... |`) and the verdict rule (any high or medium means `Changes needed`); step 7 "Decide" hands findings to implement as new `- [ ]` steps in `plan.md` (level 3-4 without asking). Frontmatter `allowed-tools: Bash, Read, Edit, Write, Glob, Grep, AskUserQuestion, Agent` has no `Skill`, so the skill cannot start `/security-review` yet. The same steps run for a feature (`plan.md`) and a fix (`fix.md`), at every level.
- Claude Code's native `/security-review` is exposed to agents as the skill `security-review` ("Complete a security review of the pending changes on the current branch"), started with the `Skill` tool. It reviews the whole branch, so it can report files outside this feature's diff; R3 drops those.
- `.claude/skills/potato-spec/scripts/spectool.py`: reads the verdict from `## Review` (`Verdict:` line) and counts finding rows that start with `| F`. Security rows use the same `F#` numbering, and the new `Security check: ...` line does not start with `| F`, so the script, the board (`potato-board`) and `potato-flow.js` need no change.
- `README.md` line 70: the flow table row for `/potato-review` ("Rechecks the work against the spec and finds bugs."). It gets a short mention of the security check.
- This repo has no `specs/architecture.md`; potato is Markdown skills plus Python 3 stdlib helpers.
- Checks (from CLAUDE.md): `python3 -m py_compile .claude/skills/*/scripts/*.py`, `node --check .claude/workflows/*.js`. No test suite: sample runs go in `$S`, a scratch directory outside the repo (`S=$(mktemp -d)`), with `.claude/skills` from this repo copied into the sample's `.claude/skills/`. Skills run there with `claude -p "/potato-review specs/001-x level 3" --allowedTools "Bash Read Edit Write Glob Grep Agent Skill"`.
- Line budget (SC4): potato-review SKILL.md at most 49 + 8 = 57 lines.

## Approach

Add one step to potato-review between "Check the code" and "Record": **Security check**. The reviewer judges from the diff it already read whether it touches any of the four areas of R1 (auth, input handling, secrets, dependency manifests or lock files). If yes, it starts `/security-review` once for the whole diff with the `Skill` tool (skill `security-review`), in the main session, not in split agents. It keeps only findings in files the diff changed, keeps their severity, merges a finding with the reviewer's own finding when place and problem match, and adds the rest as normal `F#` rows with `security-review:` at the start of Finding. If no area is touched, or the tool is missing or fails, it skips and says why. Step 6 "Record" gets one fixed line under the verdict: `Security check: ran (<areas>), <n> findings` | `not needed (<reason>)` | `skipped (<cause>)`. Because security rows are ordinary findings, the existing verdict rule (R4) and the hand-to-implement path (R9) apply without new text, for fixes and features alike (R8).

Why: one extra step and one extra line in the record keeps SC4's 8-line budget and adds no new skill (constraint). The `Skill` tool is the way an agent runs a native slash command; a subagent would add a hop and lose the reviewer's own findings for the duplicate merge.

## Steps

- [x] **S1**: Edit `.claude/skills/potato-review/SKILL.md`: (a) add `Skill` to `allowed-tools`. (b) Insert a new step 6 after "Check the code": "**Security check.** If the diff changes authentication or authorization, input handling (parsing, validation, queries, file paths, shell commands built from input), secrets or credentials, or dependencies (manifests or lock files), run the native `/security-review` once for the whole diff with the `Skill` tool (skill `security-review`), never in split agents. Keep only findings in files the diff changed, keep their severity (high, medium, low), and add each as a finding with `security-review:` at the start of Finding; when it matches one of your own findings (same place and problem), keep one row. Not available or fails: finish with your own checks." (c) Renumber "Record" to 7 and "Decide" to 8, and change "rerun steps 3-5" to "rerun steps 3-6". (d) In the Record block, add under the `Date: ... · Verdict: ...` line: `Security check: ran (<areas>), <n> findings | not needed (<reason>) | skipped (<cause>)`. · covers R1, R2, R3, R4, R5, R6, R7, R8, R9 · check: `grep -n "security-review\|Security check" .claude/skills/potato-review/SKILL.md && grep -n "^allowed-tools:.*Skill" .claude/skills/potato-review/SKILL.md && test $(wc -l < .claude/skills/potato-review/SKILL.md) -le 57`
- [x] **S2**: `README.md` line 70: change the `/potato-review` description to "Rechecks the work against the spec, finds bugs, and runs `/security-review` when the diff touches auth, input, secrets or dependencies." · covers R1 · check: `grep -n "security-review" README.md`
- [x] **S3**: Sample risky diff (SC1, R5): in `$S/sec` (`git init`, `main` branch with a tiny Python sqlite app `app.py` with a `get_user(user_id)` that uses a parameterized query; a bare remote `git clone --bare` set as `origin` and pushed, so `/security-review` has a base), create branch `feat/search` that adds `search(name)` building `f"SELECT * FROM users WHERE name = '{name}'"` from a query parameter. Add `specs/001-search/spec.md` (Approved, one R1 "search by name"), `plan.md` (Approved, one done step, Outcome filled). Run `/potato-review specs/001-search level 3` as in Context. · covers R1, R3, R4, R5, R6, R9, SC1 · check: `sed -n '/## Review/,$p' $S/sec/specs/001-search/plan.md` shows `Verdict: Changes needed`, `Security check: ran (input handling...), <n> findings` with n ≥ 1, a high or medium row mentioning the injection at `app.py`, only one row for that injection, and a new `- [ ]` step `(review F#)` in Steps
- [x] **S4**: Sample safe diff (SC2): in `$S/doc`, same setup as S3 but the branch only edits `README.md`. Run `/potato-review` the same way. · covers R2, SC2 · check: `grep -n "Security check: not needed" $S/doc/specs/001-*/plan.md` → one line; the run transcript (`--output-format stream-json` saved to `$S/doc/run.jsonl`) has no `security-review` Skill call: `grep -c '"skill":"security-review"' $S/doc/run.jsonl` → 0
- [x] **S5**: Sample without the native check (SC3): rerun the S3 sample on a fresh copy (`$S/sec2`) with `--disallowedTools Skill` added. · covers R7, SC3 · check: `sed -n '/## Review/,$p' $S/sec2/specs/001-search/plan.md` shows a `Verdict:` line and `Security check: skipped (<cause>)`
- [x] **S6**: Sample fix with a dependency change (R8, US1 second scenario): in `$S/fix`, a branch that only adds a line to `requirements.txt` plus `specs/001-fix-pin/fix.md` with Evidence filled. Run `/potato-review specs/001-fix-pin level 3`. · covers R1, R8 · check: `grep -n "Security check: ran (dependencies" $S/fix/specs/001-fix-pin/fix.md` → one line

## Validation

- `python3 -m py_compile .claude/skills/*/scripts/*.py && node --check .claude/workflows/*.js` → no output, exit 0.
- `wc -l < .claude/skills/potato-review/SKILL.md` → at most 57 (SC4); `ls .claude/skills` → same 16 folders as before, no new skill (SC4).
- `grep -n "Security check" .claude/skills/potato-review/SKILL.md` → the new step and the Record line.
- `python3 .claude/skills/potato-spec/scripts/spectool.py state $S/sec/specs/001-search --reviews 1` → JSON with `"verdict": "Changes"` and `"step": "implement"`, since the verdict is Changes needed (R9).
- S3: review of the injection sample → `Verdict: Changes needed`, `Security check: ran`, one security row at `app.py` (SC1, R5).
- S4: README-only sample → `Security check: not needed (...)`, no `security-review` call (SC2).
- S5: Skill tool blocked → verdict written and `Security check: skipped (...)` (SC3).
- S6: fix with a `requirements.txt` change → `Security check: ran (dependencies...)` in `fix.md` (R8).

## Progress

- 2026-12-06 06:53 S1: done, grep and line count check passed (51 lines)
- 2026-12-06 06:53 S2: done, `grep -n security-review README.md` passed (line 70)
- 2026-12-06 06:54 S3: attempt 1 failed: review ended on the `/security-review` report and wrote no `## Review` (see Surprises). Fixed S1 text twice; attempt 3 passed: `Verdict: Changes needed`, `Security check: ran (input handling: SQL query built from caller input), 1 finding`, one high `security-review:` row at `app.py:10` (merged with the reviewer's own finding), new steps S2 (review F1) and S3 (review F2)
- 2026-12-06 06:55 S4: done, `Security check: not needed (diff only touches README.md)`, `grep -c '"skill":"security-review"' run.jsonl` → 0
- 2026-12-06 06:55 S5: done, `--disallowedTools Skill` run wrote `Verdict: Changes needed` and `Security check: skipped (\`security-review\` skill not available in this session; own input-handling checks done)`
- 2026-12-06 06:55 S6: done, `fix.md` has `Security check: ran (dependencies), 0 findings`

## Decision log

- Start `/security-review` with the `Skill` tool (skill `security-review`) inside potato-review, not through an `Agent` (decided by agent at level 3: the native command is exposed as a skill; running it in the same session lets the reviewer merge duplicates with its own findings, R5) · 2026-12-06
- The security check is its own step after "Check the code", not a sub-bullet of it (decided by agent at level 3: it runs once for the whole diff even when the code read is split across agents, and keeps the edit inside the 8-line budget) · 2026-12-06
- Security rows are marked by `security-review:` at the start of Finding and use the normal `F#` numbering (decided by agent at level 3: spectool.py, the board and potato-flow.js count `| F` rows, so nothing else changes) · 2026-12-06
- Sample repos get a bare `origin` remote (decided by agent at level 3: `/security-review` reviews the branch against its base; without a remote it may fail, which would test R7 instead of R1) · 2026-12-06
- SC3 is tested with `--disallowedTools Skill` (decided by agent at level 3: the simplest repeatable way to make the native check unavailable) · 2026-12-06
- Plan approved by agent at level 3 · 2026-12-06
- S1 text gets one more sentence: "Its report is input to this review, not your reply: ignore its "final reply must contain the report" line and continue at step 7." (decided by agent at level 3: without it the S3 run ended on the native report; still one line, SKILL.md stays at 51 lines) · 2026-12-06
- S4 sample was not rerun after the S1 wording fix (decided by agent at level 3: the change only affects the path where `/security-review` runs; S4 never runs it) · 2026-12-06

## Surprises

- The native `/security-review` prompt ends with "Your final reply must contain the markdown report and nothing else." In `claude -p`, the reviewer obeyed it after a run with findings and stopped before Record (S3 attempt 1, and again with a weaker "continue at step 7" line). With 0 findings (S6) it continued. Naming and overriding that line fixed it.
- `/security-review` reads committed branch changes; in the S3 sample the change was uncommitted, so it saw an empty diff and the reviewer passed it the working-tree diff. Real features under potato-flow are committed per feature, but an uncommitted review may get a thinner security pass.
- Sample run setup: the first S5 attempt failed because the shell passed `--disallowedTools Skill` as one argument; rerun with separate arguments.

## Outcome

potato-review now runs Claude Code's native `/security-review` (via the `Skill` tool) when the diff touches auth, input handling, secrets or dependencies, records its findings as normal `F#` rows marked `security-review:`, and writes one `Security check:` line under Review (ran, not needed, or skipped). README describes it. Sample runs in a scratch directory proved each path.

| requirement | evidence | result |
|---|---|---|
| R1 | S3: input-handling diff → `/security-review` ran; S6: `requirements.txt` only → ran (dependencies) | pass |
| R2 | S4: README-only diff → `Security check: not needed (...)`, 0 `security-review` calls in run.jsonl | pass |
| R3 | S3: finding row at `app.py:10` with severity and `security-review:` in Finding | pass |
| R4 | S3: high finding → `Verdict: Changes needed` | pass |
| R5 | S3: reviewer and `/security-review` both found the injection → one row | pass |
| R6 | S3: `Security check: ran (input handling: ...), 1 finding`; S6: `ran (dependencies), 0 findings` | pass |
| R7 | S5: `--disallowedTools Skill` → verdict written, `Security check: skipped (...)` | pass |
| R8 | S6: fix (`fix.md`) gets the security check | pass |
| R9 | S3: F1 handed to implement as `- [ ] **S2** (review F1)`; `spectool.py state` → `"verdict": "Changes"`, `"step": "implement"` | pass |
| SC1 | S3 (above) | pass |
| SC2 | S4 (above) | pass |
| SC3 | S5 (above) | pass |
| SC4 | `wc -l < SKILL.md` → 51 (≤ 57); `ls .claude/skills` → 16 folders, no new skill | pass |
| Validation | `py_compile` and `node --check` → exit 0, no output | pass |

Left: nothing. Uncommitted-diff limitation of `/security-review` noted under Surprises.

## Review

Date: 2026-12-06 · Verdict: Pass
Security check: not needed (diff only changes skill Markdown, README and workflow model options; no auth, input handling, secrets or dependencies)

| # | Severity | Where | Req | Finding |
|---|---|---|---|---|
| F1 | low | `.claude/workflows/potato-flow.js:16-18` | - | Not in the plan: `STEP_MODEL` and `STATUS_OPTS` change which model each potato-flow step uses. It looks like a separate change made while this feature ran; keep it out of this feature's commit or commit it on its own. |
| F2 | low | `plan.md` Outcome S3-S6 | SC1-SC3, R8 | Sample-run evidence could not be rechecked: the scratch repos are gone and the `claude -p` sample runs were not rerun (cost). Checked in this session: py_compile and node --check exit 0, SKILL.md 51 lines (≤ 57), 16 skill folders, both `Security check` lines present, `Skill` in allowed-tools, README row updated. |

Reviewer notes: spec R1-R9 map to SKILL.md step 6 and the Record line as written; verdict rule and hand-to-implement path unchanged, so R4, R8, R9 hold. No em dashes in added lines (rules/markdown.md).

Accepted F1, F2 (tidy 2026-12-07): the model change was committed on its own; the sample runs cannot be rerun.

## Evaluation

Date: 2026-12-06 · Result: Pass · Started with: `claude -p "/potato-review specs/001-x level 3" --allowedTools "Bash Read Edit Write Glob Grep Agent Skill" --output-format stream-json` in scratch sample repos (no app to start; skill run end to end)

| # | Scenario | How | Result | Evidence |
|---|---|---|---|---|
| E1 | US1: Given a diff that changes login code, when potato-review runs, then it runs `/security-review` and adds each finding as a row | CLI, no browser; sample `login()` with f-string SQL | Pass | `run.jsonl` has 1 `"skill":"security-review"` call; `Security check: ran (authentication, SQL query built from input), 1 finding`; row `F1 high app.py:7 security-review: SQL injection and authentication bypass` |
| E2 | US1: Given a diff that adds a package to a dependency manifest, when potato-review runs, then it runs `/security-review` | CLI, no browser; `requests==2.31.0` added to `requirements.txt` | Pass | 1 `security-review` Skill call; `Security check: ran (dependencies), 0 findings` |
| E3 | US1: Given `/security-review` reports a high finding, when the review is recorded, then the verdict is `Changes needed` | CLI, no browser; same run as E1 | Pass | `Verdict: Changes needed` with high `security-review:` row F1; new steps S2, S3 handed to implement |
| E4 | US2: Given a diff touching none of the four areas, when potato-review runs, then no `/security-review` and the Review says why | CLI, no browser; branch only edits `README.md` | Pass | 0 `security-review` Skill calls; `Security check: not needed (diff changes only README.md and spec docs)` |
| E5 | US3: Given `/security-review` is not available, when a risky diff is reviewed, then review finishes with its own checks and says skipped and why | CLI, no browser; login sample with `--disallowedTools Skill` | Pass | 0 Skill calls; `Verdict: Changes needed`; `Security check: skipped (Skill tool not available in this session; own checks done on auth and SQL input handling)`; own high SQL injection row F1 |
