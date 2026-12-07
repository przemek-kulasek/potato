# Plan: Build the roadmap automatically

Status: Approved · Spec: spec.md (approved 2026-12-05) · Created: 2026-12-05 · Approved: 2026-12-05

## Context

Built after specs 004 and 005, so these exist when this plan runs:

- `.claude/workflows/potato-flow.js`: loops a status agent (`spectool.py state <folder> --reviews N --rounds N`) and step agents (`potato-implement`, `potato-review` through the Skill tool). Stops on gates, questions, failures, unchanged hash, round limit. Step prompt says never commit. `Next:` lines point to `/potato <folder>` (spec 004).
- `.claude/skills/potato-spec/scripts/spectool.py`: `state`, `level`, `next`, `roadmap [--check]` (specs 004, 005). `roadmap` gives features in order with `needs` and a state per folder.
- Flow skills read the level (spec 004): at level 3 and 4, potato-spec and potato-plan approve themselves and log decisions, potato-review hands findings to implement without asking, and potato-ship commits on the current branch (or creates `build/<slug>` on the default branch) without asking and skips push and PR.
- `specs/001-potato-flow/plan.md`: the harness approach used to test the workflow (fake `args`, `log`, `agent`), rebuilt in `$S`.
- Checks: `python3 -m py_compile .claude/skills/*/scripts/*.py`, `node --check .claude/workflows/*.js`. Tests in `$S` = a scratch directory outside the repo (`mktemp -d`).

## Approach

Extend potato-flow rather than add a workflow. The file logic stays in `spectool.py`, and the workflow only loops.

**Modes.** `/potato-flow specs/NNN-slug [--rounds N]` runs one feature as today (R12, US4). `/potato-flow [--rounds N]` with no folder runs build mode over `specs/roadmap.md`.

**`spectool.py build [--reviews-json J] [--rounds N]`** returns JSON for build mode: `action` `run` (with `folder` and `step`) or `stop` (with `message`, `next`), plus `hash`, `done`, `left`, `agent_decisions` (count of `decided by agent` lines in the roadmap and spec and plan files). Rules, in order:
1. Level below 3 → stop: `Build mode needs level 3 or 4. Next: /potato level 3`.
2. No roadmap, or roadmap not Approved → stop with `Next: /potato` (the idea step).
3. Uncommitted changes outside `specs/` when the build has not started a feature yet (`git status --porcelain`) → stop: commit or stash first.
4. First feature in roadmap order that is not Done and whose `needs` are all Done (R1, R4). None left → stop `Build finished` with the summary (R13). All left are blocked → stop naming the blockers.
5. For that folder, the step: no spec or spec Draft → `spec`; no plan or plan Draft → `plan`; open steps or no Outcome → `implement`; no review verdict → `review`; `Changes needed` → `implement` while that folder's review count is below `--rounds`, else stop with the findings (R6, R8); review Pass and no `## Evaluation` → `evaluate`; `Result: Fail` → `implement` while rounds left, else stop (R6, R8); `Result: Pass` → `ship` (R7).
`--reviews-json` is `{folder: count}` kept by the workflow, so the round limit is per feature.

**Evaluate step**: new skill `potato-evaluate` (also usable by hand). It reads the spec's Given/When/Then scenarios and the project's start command (CLAUDE.md), starts the app, and checks each scenario as a user would: with a browser tool when one is configured (Playwright MCP or Claude in Chrome), else with curl, the CLI or tests, saying so in the evidence (user's choice). A feature with no user-facing part runs its end-to-end check from the spec. It writes `## Evaluation` at the end of `plan.md`: `Date: ... · Result: Pass | Fail`, a table `| # | Scenario | How | Result | Evidence |`, and for each fail a new `- [ ] **S#** (eval E1): ...` step in the plan so implement picks it up (R5, R6). Then it stops the app.

**Workflow loop in build mode**: status agent runs `spectool.py build`, then a step agent runs `potato-<step> <folder>` through the Skill tool with the level 3 headless rules. The rules: no user; decide questions by the recommended option and log them; return `question` only when no safe option exists (R3, R9); commit only inside potato-ship; never push, merge or open a PR (R11). Log one line per step, `<folder> <step>: <status> <summary>` (R14). Same safeguards as today: unchanged hash, null agent, step cap (`features × (2 × rounds + 6)`). The end log has done, left, agent decisions and a `Next:` line (R13). A rerun starts from the files (R10).

## Steps

- [x] **S1**: `spectool.py build` as in Approach, plus `## Evaluation` parsing (`Result:`) reused by `state` (single-feature mode ignores it). Docstring usage. Unit tests `$S/test_build.py` with fixture repos (`git init` in temp dirs): level 2 stop; no roadmap; roadmap Draft; dirty tree; blocked by needs; each step in rule 5; per-folder round limit through `--reviews-json`; evaluation Fail with and without rounds left; all Done → summary with counts; agent decision count. · covers R1, R4, R6, R8, R10, R13 · check: `python3 -m py_compile .claude/skills/*/scripts/*.py && python3 -m unittest discover -s "$S" -p "test_build.py" -v`
- [x] **S2**: Write `.claude/skills/potato-evaluate/SKILL.md` from Approach: `name: potato-evaluate`, description with trigger words (evaluate, QA, test the running app, end-to-end, acceptance check), `argument-hint: <specs/NNN-slug>`, `allowed-tools: Bash, Read, Edit, Glob, Grep`, plus browser tools by their MCP names when present. At most 50 lines. · covers R5 · check: `test $(wc -l < .claude/skills/potato-evaluate/SKILL.md) -le 50`
- [x] **S3**: potato-flow.js: add build mode (no folder in `args`) with the status prompt for `spectool.py build`, per-folder review counts, the steps `spec`, `plan`, `implement`, `review`, `evaluate`, `ship`, the level 3 headless rules, the step cap and the end summary. Keep single-feature mode unchanged. Update `meta.description` and `whenToUse`. · covers R1, R2, R3, R9, R11, R12, R13, R14 · check: `node --check .claude/workflows/potato-flow.js`
- [x] **S4**: Harness `$S/harness.mjs` (fake `args`, `log`, `agent` returning scripted results, as in spec 001): single-feature scenarios from spec 001 still pass (SC4); build mode: two features in order, a blocked feature waits, review Changes then Pass, evaluation Fail then Pass, round limit stops with findings, question stops with how to resume, null agent stops, unchanged hash stops, step cap, final summary. · covers R6, R8, R9, R12, R13, SC4 · check: `node $S/harness.mjs` prints `all scenarios passed`
- [x] **S5**: Router and docs: the router offers `/potato-flow` (build mode) at level 3-4 when the roadmap is Approved; potato-idea's final `Next:` names it (spec 005 left a placeholder). README: "Automatic build" section (levels, what it does, where it stops, `build/<slug>` branch, never pushes) and potato-evaluate under Helpers. · covers R13 · check: `grep -n "potato-evaluate\|build mode" README.md`
- [x] **S6**: End-to-end in `$S/e2e`: `git init`, copy `.claude/` from this repo, write a two-feature roadmap by hand (1: walking skeleton for a Python stdlib CLI word counter with a test runner; 2: `--lines` flag), a `brief.md` each, `specs/settings.md` with `Level: 3`, roadmap Approved, initial commit. From `$S/e2e` run `claude -p --permission-mode auto "/potato-flow"` (add `--allowedTools Workflow` if needed). If workflows can't run headless, record it under Surprises and run the same loop by following the workflow's prompts with `Agent` calls by hand. · covers SC1, SC2, SC3 · check: `git -C $S/e2e log --oneline` shows one commit per feature on a non-default branch, `spectool.py find --root $S/e2e/specs`… shows both Done, and the CLI runs with one command
- [x] **S7** (review F1): after evaluation-driven fix steps are implemented, `spectool.py build` must send the feature to `review` again before `evaluate`/`ship` (for example, potato-implement or `build_step` treats eval steps ticked after the last review as needing a fresh review), without the loop the Decision log warns about. Add a `test_build.py` case: review Pass + evaluation Fail + ticked `(eval E1)` step → `review`. · covers R2, R6, R7 · check: `python3 -m unittest discover -s "$S" -p "test_build.py" -v`
- [x] **S8** (review F2): add type hints to the new public functions in `spectool.py` (`evaluation`, `git_dirty`, `count_agent_decisions`, `build_step`, `build`). · check: `python3 -m py_compile .claude/skills/*/scripts/*.py`
- [x] **S9** (review F3): don't swallow errors silently in `spectool.py`: `git_dirty` reports when git fails instead of returning `[]`, and `build` stops with a message on invalid `--reviews-json` instead of resetting counts to `{}`. · check: `python3 -m unittest discover -s "$S" -p "test_build.py" -v`
- [x] **S10** (review F4): extract the Review findings row parsing (`section(text, "Review")` rows starting with `| F`) used in `state` and `build_step` into one function. · check: `python3 -m py_compile .claude/skills/*/scripts/*.py && python3 -m unittest discover -s "$S" -p "test_build.py" -v`

## Validation

- `python3 -m unittest discover -s "$S" -p "test_build.py" -v` → all pass.
- `node $S/harness.mjs` → `all scenarios passed`, including the spec 001 scenarios (SC4).
- S6 e2e: both features Done, one commit each, app starts with one command, no question asked after start (SC1, SC3).
- S6 resume: stop the run after feature 1 (or delete feature 2's plan Outcome), rerun, feature 1 is not redone (SC2).

## Progress

- `$S` = `/tmp/claude-1000/-home-cash-Projects-potato/b7bcc2ae-11ca-4df7-83ab-30412161d4dc/scratchpad/006` (scratch, not committed; cleared before the next session).
- `$S` from 2026-12-05 14:00 = `/tmp/claude-1000/s/012049974498/scratchpad/006` (new session scratch; `test_build.py`, `harness.mjs` and `e2e/` rebuilt there).
- 2026-12-05 13:00 S1: done, `py_compile` and `unittest test_build.py` passed (25 tests).
- 2026-12-05 13:02 S2: done, `potato-evaluate/SKILL.md` is 43 lines (check `-le 50` passed).
- 2026-12-05 13:03 S3: done, `node --check .claude/workflows/potato-flow.js` passed.
- 2026-12-05 13:04 S4: done, `node $S/harness.mjs` printed `all scenarios passed` (12 single-feature, 15 build mode scenarios).
- 2026-12-05 13:06 S5: done, `grep -n "potato-evaluate\|build mode" README.md` found 3 lines.
- 2026-12-05 13:12 S6: partial, not ticked. Scratch repo `$S/e2e` (copy of `.claude/` without the project CLAUDE.md, roadmap of 2 features with briefs, Level 3, 2 commits). `claude -p "/potato-flow" --permission-mode auto --allowedTools Workflow` started build mode in the background (run `wf_d0cb9484-c55`). Feature 1 went through spec, plan, implement, review (`Verdict: Pass`), evaluate (`Result: Pass`) and ship: spec Done, one commit `48cfb6f feat(cli): count words in a file with wc_lite.py` on `build/001-walking-skeleton`, nothing pushed. Feature 2 got spec and plan approved by the agent and was implemented (33 tests pass, `python3 wc_lite.py --lines specs/roadmap.md` prints `27`), then the account hit its 5-hour usage limit (`You've hit your 5-hour limit · resets 4:50pm (Europe/Warsaw)`) and the run ended before feature 2's review. No question was asked during the run. `spectool.py build` in `$S/e2e` now returns `run specs/002-lines-flag review` with `done 1, left 1`, so a rerun resumes at feature 2's review without redoing feature 1 (SC2 at status level).
- 2026-12-05 14:05 S1/S4 rechecks: the old scratch folder was gone, so `$S/test_build.py` (27 tests: every case named in S1, plus the CLI and `state` evaluation parsing) and `$S/harness.mjs` (12 single-feature scenarios from spec 001, 15 build mode scenarios) were rewritten. `py_compile` + `unittest test_build.py` → OK (27 tests); `node --check` + `node $S/harness.mjs` → `all scenarios passed`.
- 2026-12-05 14:40 S6: done. Fresh `$S/e2e` (copy of `.claude/` without CLAUDE.md, settings.local.json and agent-memory; two-feature wc-lite roadmap with briefs, `Level: 3`, roadmap Approved, 1 commit on `main`). `claude -p "/potato-flow" --permission-mode auto --allowedTools Workflow` ran build mode to the end: both features went spec, plan, implement, review (Pass, round 1), evaluate (`Result: Pass`), ship. `git log --oneline --all`: `874b886 feat(cli): count words in a file`, `6247ab4 feat(cli): add --lines flag to count lines`, on `build/001-walking-skeleton`, `main` unchanged, no remote. `spectool.py find`: both `spec:Done review:Pass`. `python3 wc_lite.py <file>` → `4`, `--lines` → `2`, `python3 -m unittest` → OK (43 tests). 29 agent decisions logged, no question returned. Rerun of `/potato-flow` ran one status check, built nothing, made no commit (`Build finished: 2 of 2`). Check passed.
- 2026-12-05 15:10 S7: done, `unittest test_build.py` passed (30 tests; new `test_eval_fix_needs_review`). The review fixture `rev006/` now returns `step: review`.
- 2026-12-05 15:11 S8: done, `py_compile` passed.
- 2026-12-05 15:12 S9: done, `unittest test_build.py` passed (new `test_git_failure_stops`, `test_invalid_reviews_json_stops`).
- 2026-12-05 15:13 S10: done, `py_compile` and `unittest test_build.py` passed (30 tests).
- 2026-12-05 15:15 Validation rerun: `py_compile`, `node --check`, `unittest test_build.py` → OK (30 tests), `node $S/harness.mjs` → `all scenarios passed`, `spectool.py build` in `$S/e2e` → `Build finished: 2 of 2`, `agent_decisions: 29`.

## Decision log

- Plan approved by the agent at level 3 (user's choice for the v2 build, 2026-12-05) · 2026-12-05
- The evaluator is its own skill so it also works by hand at levels 1-2, and failures become plan steps the way review findings do · 2026-12-05
- Round limit counted per feature, not per build · 2026-12-05
- Ship runs as a step agent through potato-ship at level 3, so commit rules live in one place · 2026-12-05
- `--reviews-json` takes `{folder: {"review": N, "evaluate": N}}` (a plain number counts reviews), so review and evaluation rounds are limited separately, each per feature (the plan named only review counts; evaluation rounds needed their own count) · decided by agent at level 3 · 2026-12-05
- Round limit is checked before open steps: a `Changes needed` review at the limit stops even when it added steps, as `state` already does · decided by agent at level 3 · 2026-12-05
- Evaluation `Fail` with no open steps left goes to `evaluate` again, not back to review: the review verdict and the evaluation have no order in the file, so a re-review could loop · decided by agent at level 3 · 2026-12-05
- "Build has not started a feature yet" = the chosen feature's step is `spec` or `plan` (no code can belong to it yet). Only tracked files count (`--untracked-files=no`), so stray build output doesn't stop the build · decided by agent at level 3 · 2026-12-05
- `build` also takes `--level N` and returns `level`; the workflow passes `level L` to every build step so the skills use the build's level · decided by agent at level 3 · 2026-12-05
- Build hash = sha256 of the folder name plus its spec.md and plan.md; the workflow compares it only when the folder is the same · decided by agent at level 3 · 2026-12-05
- A blocked-by-needs stop is reachable only through a cycle, which `roadmap --check` reports first, so build stops with the roadmap problems; the blocked message stays as a safeguard · decided by agent at level 3 · 2026-12-05
- `/potato-flow` with no folder now runs build mode instead of printing usage (spec 001's "missing folder" scenario); at level 1-2 build mode stops and names `/potato level 3` · decided by agent at level 3 · 2026-12-05
- potato-evaluate lists `mcp__playwright` and `mcp__claude-in-chrome` (server-wide names) in `allowed-tools`, plus `AskUserQuestion` for the level 1-2 start command question · decided by agent at level 3 · 2026-12-05
- potato-idea already ended with `Next: /potato-flow` at level 3-4 (spec 005); S5 only adds what build mode does · 2026-12-05
- S7: build sends a feature back to `review` when its evaluation failed, an `(eval E#)` step is ticked, and `## Evaluation` comes after `## Review` in plan.md. potato-review and potato-evaluate now remove their old section and write the new one at the end, so the later section is the newer one. A re-review moves `## Review` last, so the next step is `evaluate` and there is no loop. This replaces the earlier "evaluation Fail goes to evaluate again" rule · decided by agent at level 3 · 2026-12-05
- S9: when git fails, `git_dirty` raises `GitError` and build stops with the reason. Invalid or non-object `--reviews-json` stops the build instead of resetting the counts · decided by agent at level 3 · 2026-12-05

## Surprises

- `claude -p` with `--allowedTools` before the prompt reads the prompt as a tool name (`Error: Input must be provided ...`); the prompt must come first.
- The scratch e2e repo is not trusted, so its `spectool.py` allow rule is ignored; auto mode approved the status agent's commands anyway.
- The build branch is named after the first feature's folder (`build/001-walking-skeleton`), since potato-implement names it from the spec folder; feature 2 continues on it, so it is still one branch per build. Naming it after the product would need a potato-implement change (out of scope).
- The e2e run hit the account's 5-hour usage limit after about 5 minutes of build mode, so S6 was finished in a later session with a fresh `$S/e2e` (the first scratch folder had been cleared).
- The e2e app leaves `__pycache__/` untracked because the walking skeleton wrote no `.gitignore`; build mode ignores untracked files, so it did not stop. Out of scope here (a potato-idea or walking skeleton brief could ask for a `.gitignore`).

## Outcome

Delivered: `spectool.py build` (build mode status, `## Evaluation` parsing in `state`), the `potato-evaluate` skill, build mode in `potato-flow.js` (single-feature mode unchanged), router and potato-idea pointing to build mode, README "Automatic build" section and potato-evaluate under Helpers.

| Requirement | Evidence | Result |
|---|---|---|
| R1 | `test_order_and_needs_done`, `test_step_*`; harness `build: two features in order`; e2e feature 1 then feature 2 in order | pass |
| R2 | harness `build: two features in order` (spec, plan, implement, review, evaluate, ship, one agent each); e2e feature 1 ran all six steps; `test_eval_fix_needs_review` (eval fixes get reviewed before evaluate) | pass |
| R3 | build step prompt asks to approve and log `decided by agent at level L` (harness); e2e specs and plans approved by the agent with `decided by agent at level 3` lines; `test_agent_decision_count` | pass |
| R4 | `test_waits_for_needs`, `test_order_and_needs_done`; harness `build: blocked feature waits` | pass |
| R5 | `potato-evaluate/SKILL.md` (43 lines); `test_step_evaluate`; e2e both features `## Evaluation` `Result: Pass` (`Started with: python3 wc_lite.py [--lines] FILE`) | pass |
| R6 | `test_review_changes_rounds`, `test_eval_fail_rounds_left`; harness `review changes then pass`, `evaluation fail then pass` | pass (unit and harness; no real failing evaluation in e2e) |
| R7 | `test_eval_pass_ship`, `test_eval_fix_needs_review`; e2e commits `874b886` and `6247ab4` on `build/001-walking-skeleton`, both specs Done | pass |
| R8 | `test_review_changes_rounds`, `test_eval_fail_no_rounds`, `test_round_limit_is_per_feature`; harness `round limit stops with findings` | pass |
| R9 | harness `build: question stops with how to resume`; prompt names the cases with no safe option | pass |
| R10 | `test_hash_changes_with_files`, all `build` tests read only files; e2e rerun of `/potato-flow` after the build: one status check, 0 steps, no new commit | pass |
| R11 | build step prompts forbid push, merge and PR (harness); e2e: no remote, nothing pushed | pass |
| R12 | harness 12 single-feature scenarios from spec 001 | pass |
| R13 | `test_all_done_summary`; harness summary line `Features done: 2, left: 0. Decisions made by the agent: 4. Steps run: 12.` and `Next:` | pass |
| R14 | harness: one `<folder> <step>: <status> <summary>` log line per step (12 of 12) | pass |
| SC1 | e2e: both features Done, one commit each on `build/001-walking-skeleton`, `python3 wc_lite.py FILE` runs the app (43 tests OK) | pass |
| SC2 | earlier session: run stopped by the usage limit, `spectool.py build` resumed at feature 2 review with feature 1 Done; this session: rerun after the build redid nothing (0 steps, no commit); harness question stop names `/potato-flow to resume` | pass |
| SC3 | e2e `claude -p` run finished both features with no question returned (29 decisions logged as decided by agent) | pass |
| SC4 | `node $S/harness.mjs` → `all scenarios passed` (12 single-feature scenarios) | pass |

Validation: `python3 -m py_compile .claude/skills/*/scripts/*.py` and `node --check .claude/workflows/*.js` pass; `python3 -m unittest discover -s "$S" -p "test_build.py"` → OK (30 tests, after review steps S7-S10); `node $S/harness.mjs` → `all scenarios passed` (27 scenarios); S6 e2e and rerun as above.

Review findings F1-F4 fixed in S7-S10. Left: nothing for this spec. Known limits: the build branch is named after the first feature folder, and spec 001's "no folder prints usage" scenario now runs build mode by design (see Decision log and Surprises).

## Review

Date: 2026-12-05 · Verdict: Pass

| # | Severity | Where | Req | Finding |
|---|---|---|---|---|
| F1 | low | `.claude/skills/potato-spec/scripts/spectool.py:518-519` | - | S9 covers invalid `--reviews-json` only at the top level. A per-folder value that is neither a number nor an object crashes: in a copy of `$S/e2e` with feature 2 not Done, `spectool.py build --level 3 --reviews-json '{"specs/002-lines-flag":"x"}'` ends with `AttributeError: 'str' object has no attribute 'get'` instead of a stop message. The workflow always sends objects, and the status prompt turns a crash into a stop, so this does not block. fixed: build() returns 'Bad --reviews-json value' for a list, checked 2026-12-07 |
Second review, after S7-S10. Rerun in this session: `py_compile` and `node --check` passed. `unittest test_build.py` → OK (30 tests). `node $S/harness.mjs` → `all scenarios passed`. In `$S/e2e`, `git log --oneline --all` shows `874b886` and `6247ab4` on `build/001-walking-skeleton`, with `main` unchanged. `spectool.py build` → `Build finished: 2 of 2`, `agent_decisions: 29`. Earlier findings: F1 fixed (`eval_fixes_unreviewed` sends ticked `(eval E#)` steps back to review while `## Evaluation` comes after `## Review`; `test_eval_fix_needs_review` covers both orders, and potato-review and potato-evaluate now write their section last). F2 fixed (type hints on the new functions). F3 fixed (`GitError` stops the build; a non-JSON or non-object `--reviews-json` stops it). F4 fixed (`review_findings`). R1-R14 and SC1-SC4 all have evidence. R6's re-implement path is shown only in the unit tests and the harness.
