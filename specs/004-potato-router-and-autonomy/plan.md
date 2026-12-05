# Plan: Router and autonomy levels

Status: Approved · Spec: spec.md (approved 2026-12-05) · Created: 2026-12-05 · Approved: 2026-12-05

## Context

- `.claude/skills/potato-spec/scripts/spectool.py` (change, 273 lines): the shared helper. Commands `new`, `find`, `check`, `state`. `state` (line 94) returns JSON with the next potato-flow step and `next` lines such as `Next: /potato-ship <folder>` (lines 108-143). It exits 2 when a folder has no `spec.md`, `plan.md` or `fix.md`. Usage is in the module docstring.
- Flow skills (change): `.claude/skills/potato-{spec,plan,implement,review,ship,fix,research}/SKILL.md`. Each ends with a `Next: /potato-<skill> ...` line. Gates: spec step 6 and plan step 7 ask `Approve`/`Changes`; review step 7 asks `Hand to implement`/`Fix now`/`Accept as is`; ship steps 5-7 ask before commit, push and PR.
- `.claude/skills/potato-context/SKILL.md`: writes CLAUDE.md. The router calls it when it is missing.
- `.claude/workflows/potato-flow.js`: the implement and review loop. It logs `st.next` from `state`, and its own `Next:` lines name `/potato-flow` and `/potato-<step>`.
- `.claude/skills/potato/SKILL.md` (new): the router.
- `specs/settings.md` (new, written on first `level` set): the project level.
- `README.md`, `.claude/CLAUDE.md`: describe the flow; both get the router.
- Checks: `python3 -m py_compile .claude/skills/*/scripts/*.py`, `node --check .claude/workflows/*.js`. No test suite: unit tests go in `$S` = a scratch directory outside the repo (`mktemp -d`).

## Approach

Deterministic parts go into `spectool.py`, judgement goes into a short router skill.

**Level.** `specs/settings.md` is a small Markdown file (`# potato settings` and a line `Level: N`), next to the specs so the board (spec 007) reads it too. `spectool.py level` prints the level and its gates. `spectool.py level N` sets it. A missing file means 2. A bad value means 2 plus a warning on stderr. A per-run override is not stored: the router passes `level N` in the text it gives each skill, and skills use `T level` unless the prompt names a level.

**Next step.** New `spectool.py next [FOLDER]`. With a folder it prints one line, the command for the next step: research only or empty → spec; spec Draft → spec; no plan or plan Draft → plan; plan approved and steps open or no Outcome → implement (`flow` at level 2 and up); Outcome and no verdict → review (`flow` at level 2 and up); Changes needed → implement; Pass → ship; Done → done. A fix: no evidence → fix; else review or ship. With no folder it prints one line per unfinished folder (`specs/NNN-slug  <status>  <next>`) and `nothing open` when there is none. It reuses the parsing that `state` already has.

**Router** (`/potato`, at most 60 lines): parse `level N` (set the level, show the gates, stop) and `--level N` (override for this run). No CLAUDE.md or AGENTS.md and the repo has code → run potato-context first (R6). Then: no argument → `T next` and offer to start the first line; a folder or number → `T next <folder>` and run it; text → classify as app or epic (several features, "build an app"), feature, or fix (one sentence and a test), ask one question when unsure, and run potato-idea (spec 005; until it exists, say so and suggest splitting it into features), potato-spec, or potato-fix. It runs skills with the Skill tool and potato-flow with the Workflow tool.

**Gates in the skills** (R11, R12). Each flow skill reads the level in its first step and follows this table:

| Skill | Level 1 | Level 2 | Level 3 and 4 |
|---|---|---|---|
| spec | as today | as today | interview as today; approve itself after `T check` is OK, log "approved by agent at level N" |
| plan | always ask at least the HOW questions found | as today | no questions: pick recommended options, log each as decided by agent; approve itself |
| review | as today | as today | Changes needed → Hand to implement without asking |
| ship | as today | as today | on the default branch create `build/<slug>` (slug = spec folder name); commit without asking; skip push and PR |
| implement, fix, research | as today | as today | questions that come up: pick the recommended option and log it |

Push, merge and PR always ask (R13). All `Next:` lines in skills, `state` and potato-flow become `Next: /potato specs/NNN-slug` (R14), so the user only needs one command.

**Research** (R7). potato-spec step 2 gets: a technical question that code, CLAUDE.md and research.md don't answer → follow potato-research steps 3-5 for that topic (web, official sources), then continue.

## Steps

- [x] **S1**: `spectool.py`: add `level [N]` (read, set, validate, print gates table per level) and `next [FOLDER]` as in Approach, plus docstring usage. Unit tests in `$S/test_v2.py` (`unittest`, fixture folders under a temp `--root`): level missing → 2; set 3 → file holds `Level: 3`; bad value → 2 and a warning; set 5 → exit 2; `next` for each case in Approach (empty folder, research only, spec draft, no plan, plan draft, open steps at level 1 and 2, Outcome without verdict, Changes needed, Pass, Done, fix without evidence, fix with evidence), `next` with no folder lists only unfinished ones. · covers R1, R4, R8, R9, R10 · check: `python3 -m py_compile .claude/skills/*/scripts/*.py && python3 -m unittest discover -s "$S" -p "test_v2.py" -v`
- [x] **S2**: Change every `Next:` line in `spectool.py state` to `Next: /potato <folder>` (keep the message text). Update tests in `$S/test_v2.py` that assert `next`. · covers R14 · check: same as S1, and `grep -c "Next: /potato " .claude/skills/potato-spec/scripts/spectool.py`
- [x] **S3**: Write `.claude/skills/potato/SKILL.md` (router) from Approach: frontmatter `name: potato`, description with trigger words (start, continue, what next, new app, idea, feature, bug, level), `argument-hint: [idea | feature | bug | specs/NNN-slug | NNN | level N] [--level N]`, `allowed-tools: Bash(python3 *), Bash(git *), Bash(ls *), Read, Glob, Grep, Skill, Workflow, AskUserQuestion`. At most 60 lines. · covers R1, R2, R3, R4, R5, R6, R9, R10 · check: `test $(wc -l < .claude/skills/potato/SKILL.md) -le 60`
- [x] **S4**: Add the level gates from the Approach table to potato-spec, potato-plan, potato-review, potato-ship, potato-implement, potato-fix and potato-research (one short line in the first step to read the level, plus the changed branches). Change every `Next:` line to `Next: /potato specs/NNN-slug`. Add the research rule to potato-spec step 2. · covers R7, R11, R12, R13, R14 · check: `grep -L "T level\|spectool.py level" .claude/skills/potato-{spec,plan,review,ship,implement,fix,research}/SKILL.md` prints nothing, and `grep -rn "Next: /potato-" .claude/skills` prints nothing
- [x] **S5**: potato-flow.js: change its own `Next:` lines to `/potato <folder>` forms, keep the loop. · covers R5, R14 · check: `node --check .claude/workflows/potato-flow.js && grep -c "Next: /potato " .claude/workflows/potato-flow.js`
- [x] **S6**: Router classification check: write 10 inputs to `$S/router-cases.txt` (3 app ideas, 3 features, 3 bugs, 1 ambiguous) with the expected kind. Ask an `Agent` to read `.claude/skills/potato/SKILL.md` and, for each input, say only which kind and step it picks or that it would ask. Compare. · covers SC1 · check: at least 9 of 10 match and the ambiguous one asks
- [x] **S7**: README: replace the start of "Spec-driven flow" with `/potato` (the input forms from the router, the levels table with the gates, `/potato level N`), keep the per-skill table as "Under the hood", and update the Example to `/potato` commands. `.claude/CLAUDE.md`: mention the router and `specs/settings.md` in Layout. · covers SC2 · check: `grep -n "/potato level" README.md`
- [x] **S8** (review F1): at level 3-4, potato-implement step 3 creates `build/<slug>` on the default branch instead of `feat/NNN-slug` (read the level first), so the R11 Git gate and the ship rule agree. · covers R11 · check: `grep -n "build/" .claude/skills/potato-implement/SKILL.md`
- [x] **S9** (review F2): carry `--level N` through potato-flow: `parseArgs` reads `level N` / `--level N` from the argument, and `stepPrompt` passes `level N` in the skill argument when given. · covers R10 · check: `node --check .claude/workflows/potato-flow.js && grep -n "level" .claude/workflows/potato-flow.js`
- [x] **S10** (review F3): run SC3 for real: in a scratch git repo with a tiny approved spec and plan at level 3, run the flow from plan approval through ship (for example `claude -p` per step) and record that no question was asked and a commit landed on `build/<slug>`; record the run for SC2 at level 2 the same way, or log why it can't run headless. · covers SC2, SC3 · check: the recorded transcripts in `$S` show no AskUserQuestion at level 3 and a commit on `build/<slug>`

## Validation

- `python3 -m py_compile .claude/skills/*/scripts/*.py && node --check .claude/workflows/*.js` → exit 0.
- `python3 -m unittest discover -s "$S" -p "test_v2.py" -v` → all pass.
- `python3 .claude/skills/potato-spec/scripts/spectool.py next` on this repo → one line per unfinished spec (002 to 007) with a `/potato` command.
- `python3 .claude/skills/potato-spec/scripts/spectool.py level` → `Level: 2` plus the gates (no settings file yet).
- S6 result: 9 or more of 10 (SC1).
- `wc -l .claude/skills/potato/SKILL.md` → 60 or fewer (SC4).

## Progress

- 2026-12-05 S1: done, py_compile and test_v2.py (28 tests, incl. S2 tests) passed
- 2026-12-05 S2: done, test_v2.py passed, grep counts 3 `Next: /potato ` lines in spectool.py
- 2026-12-05 S3: done, router is 48 lines (<= 60)
- 2026-12-05 S4: done, grep -L for the level line prints nothing, grep for `Next: /potato-` in .claude/skills prints nothing
- 2026-12-05 S5: done, node --check passed, 6 `Next: /potato ` lines
- 2026-12-05 S6: done, 10 of 10 match and input 10 ("Improve search") asks
- 2026-12-05 S7: done, `grep -n "/potato level" README.md` finds line 36
- 2026-12-05 S8: done, `grep -n "build/" potato-implement/SKILL.md` finds step 3
- 2026-12-05 S10: done, level 3 run in `$S/sc3repo` (`claude -p` per step: potato-plan, implement, review, ship): 0 AskUserQuestion calls in `$S/sc3-{plan,implement,review,ship}.jsonl`, plan approved by agent, review Pass, commit `4e89678 feat(cli): greet by name` on `build/001-greet`, `main` untouched, no push
- 2026-12-05 S9: done, node --check passed, grep shows `level` in parseArgs and stepPrompt; parseArgs tested in `$S/pa.js` on 7 inputs (`level 3`, `--level 4 --rounds 3`, `--level=1`, none, `--level 7` ignored, `specs/004-level-x` not matched, object args)

## Decision log

- Plan approved by the agent at level 3 (user's choice for the v2 build, 2026-12-05) · 2026-12-05
- Level file is `specs/settings.md` (Markdown, like every potato file, and next to the specs the board reads) · 2026-12-05
- `--level N` is passed in the prompt text, not stored, so a run never changes the project default · 2026-12-05
- All `Next:` lines point to `/potato specs/NNN-slug`: one command to remember, and the router works out the step · 2026-12-05
- Level 1 differs from 2 only in plan questions and in the router not using potato-flow, the simplest reading of the spec table · 2026-12-05
- `$S` is `s004/` in the session scratchpad instead of a fresh `mktemp -d`, so later steps and the review find `test_v2.py` again · 2026-12-05
- `next` also takes a number (`4`, `004`) and `--level N`, and exits 2 with the folder list when the folder is missing: the router needs both for R4, R10 and the edge case · 2026-12-05
- `next` on a fix with `Verdict: Changes` returns `/potato-fix`, like `state` does after a review · 2026-12-05
- `find` reuses the new `folder_status` helper, same output as before · 2026-12-05
- `state` "run ... first" lines keep their text with `/potato <folder>`; the round-limit line keeps `/potato-review` as the second option, since deciding on findings is a review action · 2026-12-05
- Level 3-4 in skills: one line in step 1 makes every later question agent-decided (ship, fix, research); spec, plan, review and implement get the specific branch from the Approach table · 2026-12-05
- Ship at level 3-4 skips push and PR and says the branch is ready, since R13 forbids pushing without confirmation and nobody is there to confirm · 2026-12-05
- S6 ran in a separate `claude -p --model haiku --allowedTools Read` process, since this session had no Agent tool; a smaller model with only the skill file is a stricter test. Cases in `$S/router-cases.txt`, answers in `$S/router-answers.txt` · 2026-12-05
- `.claude/CLAUDE.md` Conventions line about `Next: /potato-<skill>` updated to `Next: /potato specs/NNN-slug`, since S4 made it false; README Install now names the `potato` folder too · 2026-12-05
- S9: potato-flow accepts both `level N` (what the router adds) and `--level N`; an out-of-range value is ignored, so the skills fall back to `T level`, which warns · 2026-12-05
- S10: SC3 ran headless with `claude -p "/potato-<step> specs/001-greet" --model sonnet --permission-mode acceptEdits --allowedTools "Bash Read Write Edit Glob Grep Skill"` in a scratch repo at `Level: 3` with an approved spec, one process per step, as a fresh session per step would. SC2 (level 2) was not run headless: at level 2 spec, plan, review and ship stop for the user by design, so with no user each run would end at the first question; its evidence stays the `Next: /potato` chain plus the level 3 run, which uses the same steps · 2026-12-05
- S8: implement names the level 3-4 branch `build/<slug>` with slug = the spec folder name, the same as ship step 2 · 2026-12-05
- potato-flow `Next:` lines that sent the user to one skill now say `/potato <folder> --level 1`, which makes the router start that single skill · 2026-12-05

## Surprises

- Validation expected `next` to list 002 to 007, but 002 and 003 are already Done; it lists 004 to 007, which is the right behaviour.
- S10: in the headless implement run, `T="python3 .../spectool.py"; $T level` failed because zsh does not split `$T` into words. The agent took level 3 from the plan's Decision log and still created `build/001-greet`. The skill is fine; it is a zsh quirk the agent hit when it stored `T` in a variable. Not fixed (out of scope).
- potato-flow.js line 51 was a single-quoted string; making its `Next:` name the folder needed a template literal.

## Outcome

Delivered: `spectool.py level [N]` and `next [FOLDER|NNN] [--level N]`, `state` `Next:` lines pointing to `/potato`, the `/potato` router skill (48 lines), level gates and `/potato` `Next:` lines in the 7 flow skills, research during the spec interview, potato-flow `Next:` lines, README and CLAUDE.md. Tests: `$S/test_v2.py`, `$S` = `/tmp/claude-1000/-home-cash-Projects-potato/b7bcc2ae-11ca-4df7-83ab-30412161d4dc/scratchpad/s004` (28 tests, all pass).

| Requirement | Evidence | Result |
|---|---|---|
| R1 | `test_list_only_unfinished`, `test_nothing_open`; `spectool.py next` on this repo prints 004-007 with `/potato-flow`; router step 3 "None" offers the first line as Recommended | pass |
| R2 | router "Classify text" table; S6 run: 9 of 9 clear inputs routed to potato-idea, potato-spec, potato-fix | pass |
| R3 | router step 3 "Text" asks one question when unsure; S6 input 10 answered `ask` | pass |
| R4 | `test_number`, `test_missing_folder`, the `NextTests` cases per state; `spectool.py next 4` prints `/potato-flow specs/004-...`, `next 1` prints `done`, `next 99` lists folders and exits 2 | pass |
| R5 | `test_open_steps_level_2`, `test_outcome_no_verdict` (`/potato-flow` at level 2, single skill at level 1); router step 4 runs `/potato-flow` with the Workflow tool | pass |
| R6 | router step 2 runs potato-context when no CLAUDE.md, `.claude/CLAUDE.md` or AGENTS.md exists and git lists code | pass (by inspection) |
| R7 | potato-spec step 2 follows potato-research steps 3-5 for an unsettled technical question; research step 2 skips its question when called from another skill | pass (by inspection) |
| R8 | `test_missing_is_2`, `test_set_3`, `test_set_keeps_other_lines`, `test_bad_value_is_2_with_warning`; file is `specs/settings.md` | pass |
| R9 | `test_set_3` (prints `Level: 3 (Auto)` and its gates), `test_set_5_fails`; router step 1 | pass |
| R10 | `test_stored_level_1` (`--level 3` overrides stored 1 and the file still says 1), `test_next_bad_override_fails`; router step 1 and rule; potato-flow `parseArgs` reads `level N`/`--level N` and `stepPrompt` passes `level N` to each skill (S9, `$S/pa.js`) | pass |
| R11 | `spectool.py level` prints the R11 table for the level; gates in spec step 6, plan steps 5 and 7, review step 7, ship steps 2, 5, 6, implement steps 1 and 3 (`build/<slug>` at 3-4), fix and research step 1; S10 level 3 run committed on `build/001-greet` | pass |
| R12 | "decided by agent at level L" logging in spec, plan, review, ship, implement, fix, research | pass (by inspection) |
| R13 | ship: "Ask before every push and PR, at every level"; level 3-4 skips push and PR; router rule; potato-flow never commits | pass (by inspection) |
| R14 | `grep -rn "Next: /potato-" .claude/skills` prints nothing; `test_state_next_lines_use_router`, `test_round_limit_line`; 6 `Next: /potato ` lines in potato-flow.js | pass |
| SC1 | S6: 10 of 10 match, ambiguous input asks | pass |
| SC2 | every flow skill, `state` and potato-flow end with `Next: /potato ...`; README Example uses only `/potato` commands; the S10 run used the same steps end to end (level 2 needs a user at each gate, so not run headless) | pass (by inspection plus the level 3 run) |
| SC3 | S10: `$S/sc3-*.jsonl`, plan to ship at level 3 with 0 AskUserQuestion calls and commit `4e89678` on `build/001-greet` | pass |
| SC4 | `wc -l .claude/skills/potato/SKILL.md` = 48 | pass |

Review fixes: S8 (implement uses `build/<slug>` at level 3-4), S9 (potato-flow carries the level), S10 (SC3 run headless). Left: SC2 at level 2 was not run end to end, since it needs a user at each gate. The level 3 run called each skill directly, not through `/potato` and the potato-flow Workflow tool. potato-idea (spec 005) does not exist yet, so the router says so for app ideas.

## Review

Date: 2026-12-05 · Verdict: Pass

| # | Severity | Where | Req | Finding |
|---|---|---|---|---|
| F1 | low | `.claude/workflows/potato-flow.js:59` | - | `rules/javascript.md`: "give optional parameters default values". `stepPrompt(step, folder, level)` takes an optional `level` with no default (`level = null`). Fixed at ship: `level = null`. |

Second review, after S8-S10. Reran in this session: py_compile and node --check exit 0; `test_v2.py` 28 tests OK; `spectool.py next` lists 004-007 with `/potato-flow`; `level` prints `Level: 2 (Balanced)` and the gates; router is 48 lines; `grep -rn "Next: /potato-" .claude/skills` and the level grep print nothing.

- Previous F1 (implement branch): fixed. potato-implement step 3 creates `build/<slug>` at level 3-4, the same name as ship step 2.
- Previous F2 (`--level` lost in potato-flow): fixed. `parseArgs` reads `level N`, `--level N` and `--level=N`, ignores out-of-range values and does not match `specs/004-level-x`; `stepPrompt` passes `<folder> level N`. `node $S/pa.js` (same functions as the workflow) prints the expected result for all 7 inputs.
- Previous F3 (SC2, SC3 by inspection): fixed for SC3. `$S/sc3-{plan,implement,review,ship}.jsonl` contain no AskUserQuestion tool call (ship only quotes the potato-commit skill text), `$S/sc3repo` has commit `4e89678 feat(cli): greet by name` on `build/001-greet`, `main` holds only the init commit, no remote, and the plan there logs "approved by agent at level 3" and `Verdict: Pass`. SC2 at level 2 was not run end to end; the Decision log gives the reason (every level 2 gate stops for a user), which S10 allowed.
