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

- [ ] **S1**: `spectool.py build` as in Approach, plus `## Evaluation` parsing (`Result:`) reused by `state` (single-feature mode ignores it). Docstring usage. Unit tests `$S/test_build.py` with fixture repos (`git init` in temp dirs): level 2 stop; no roadmap; roadmap Draft; dirty tree; blocked by needs; each step in rule 5; per-folder round limit through `--reviews-json`; evaluation Fail with and without rounds left; all Done → summary with counts; agent decision count. · covers R1, R4, R6, R8, R10, R13 · check: `python3 -m py_compile .claude/skills/*/scripts/*.py && python3 -m unittest discover -s "$S" -p "test_build.py" -v`
- [ ] **S2**: Write `.claude/skills/potato-evaluate/SKILL.md` from Approach: `name: potato-evaluate`, description with trigger words (evaluate, QA, test the running app, end-to-end, acceptance check), `argument-hint: <specs/NNN-slug>`, `allowed-tools: Bash, Read, Edit, Glob, Grep`, plus browser tools by their MCP names when present. At most 50 lines. · covers R5 · check: `test $(wc -l < .claude/skills/potato-evaluate/SKILL.md) -le 50`
- [ ] **S3**: potato-flow.js: add build mode (no folder in `args`) with the status prompt for `spectool.py build`, per-folder review counts, the steps `spec`, `plan`, `implement`, `review`, `evaluate`, `ship`, the level 3 headless rules, the step cap and the end summary. Keep single-feature mode unchanged. Update `meta.description` and `whenToUse`. · covers R1, R2, R3, R9, R11, R12, R13, R14 · check: `node --check .claude/workflows/potato-flow.js`
- [ ] **S4**: Harness `$S/harness.mjs` (fake `args`, `log`, `agent` returning scripted results, as in spec 001): single-feature scenarios from spec 001 still pass (SC4); build mode: two features in order, a blocked feature waits, review Changes then Pass, evaluation Fail then Pass, round limit stops with findings, question stops with how to resume, null agent stops, unchanged hash stops, step cap, final summary. · covers R6, R8, R9, R12, R13, SC4 · check: `node $S/harness.mjs` prints `all scenarios passed`
- [ ] **S5**: Router and docs: the router offers `/potato-flow` (build mode) at level 3-4 when the roadmap is Approved; potato-idea's final `Next:` names it (spec 005 left a placeholder). README: "Automatic build" section (levels, what it does, where it stops, `build/<slug>` branch, never pushes) and potato-evaluate under Helpers. · covers R13 · check: `grep -n "potato-evaluate\|build mode" README.md`
- [ ] **S6**: End-to-end in `$S/e2e`: `git init`, copy `.claude/` from this repo, write a two-feature roadmap by hand (1: walking skeleton for a Python stdlib CLI word counter with a test runner; 2: `--lines` flag), a `brief.md` each, `specs/settings.md` with `Level: 3`, roadmap Approved, initial commit. From `$S/e2e` run `claude -p --permission-mode auto "/potato-flow"` (add `--allowedTools Workflow` if needed). If workflows can't run headless, record it under Surprises and run the same loop by following the workflow's prompts with `Agent` calls by hand. · covers SC1, SC2, SC3 · check: `git -C $S/e2e log --oneline` shows one commit per feature on a non-default branch, `spectool.py find --root $S/e2e/specs`… shows both Done, and the CLI runs with one command

## Validation

- `python3 -m unittest discover -s "$S" -p "test_build.py" -v` → all pass.
- `node $S/harness.mjs` → `all scenarios passed`, including the spec 001 scenarios (SC4).
- S6 e2e: both features Done, one commit each, app starts with one command, no question asked after start (SC1, SC3).
- S6 resume: stop the run after feature 1 (or delete feature 2's plan Outcome), rerun, feature 1 is not redone (SC2).

## Progress

None yet.

## Decision log

- Plan approved by the agent at level 3 (user's choice for the v2 build, 2026-12-05) · 2026-12-05
- The evaluator is its own skill so it also works by hand at levels 1-2, and failures become plan steps the way review findings do · 2026-12-05
- Round limit counted per feature, not per build · 2026-12-05
- Ship runs as a step agent through potato-ship at level 3, so commit rules live in one place · 2026-12-05

## Surprises

None yet.

## Outcome

Not started.
