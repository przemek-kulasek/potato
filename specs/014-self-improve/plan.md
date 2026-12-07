# Plan: Self-improve

Status: Done · Spec: spec.md (approved 2026-12-06) · Created: 2026-12-06 · Approved: 2026-12-06 · Done: 2026-12-06

## Context

- `scripts/run_evals.py` (feature 12, stdlib Python) runs `claude plugin eval plugin` (with and without potato) and a headless build, and writes `<out>/report.json`: `skills: {cases: {name: score}, mean, baseline_mean, baseline, partial, spent_usd}`, `build: {...}`, `spent_usd`. Flags: `skills|build|all`, `--runs N`, `--max-cost-usd C`, `--out DIR`, `--case GLOB`. Transcripts land in `<out>/skills/traces/<case>-<arm>-<n>.jsonl`. It finds the plugin and the fixtures from its own location (`ROOT` = parent of `scripts/`), so a copy of the repo runs against its own `plugin/`. It records no tokens per skill case yet; `result.json` and the trace files hold the usage (to be confirmed in S1).
- `scripts/build_plugin.py` rebuilds `plugin/` from `.claude/` and `packaging/`; `--check` compares. `plugin/` is never edited by hand.
- `packaging/evals/` holds the cases, graders (`_shared/evalgrade.py`) and fixtures. They must never be edited by the loop (R13).
- `.claude/skills/<name>/SKILL.md` plus `scripts/<tool>.py`; model to copy: `.claude/skills/potato-tidy/` (SKILL.md and `scripts/tidytool.py`). Case names map to skills: `router-*` to `potato`, `spec-*` to `potato-spec`, `plan-*` to `potato-plan`, `review-*` to `potato-review`, `fix-*` to `potato-fix`.
- Conventions: SKILL.md has frontmatter `name`, `description`, `argument-hint`, `allowed-tools`; body is short and imperative; helper scripts are one stdlib Python file with usage in the docstring; text is plain, no em dashes. New skill: add it to README.md "Helpers" and CLAUDE.md if it lists skills.
- Checks: `python3 -m py_compile .claude/skills/*/scripts/*.py scripts/*.py`, `node --check .claude/workflows/*.js`, `python3 scripts/build_plugin.py --check`, `claude plugin validate plugin`.

## Approach

A skill `potato-improve` drives the loop; a helper `improvetool.py` does every mechanical part so the skill only has to think about the edit.

- **Scratch copy (R5)**: `improvetool.py scratch` copies `.claude/`, `packaging/` and `scripts/` into a temp folder, builds its `plugin/` with the copy's `build_plugin.py`, and makes it a git repo with one base commit. The agent edits skill files only there. Running `<scratch>/scripts/run_evals.py` evaluates the scratch plugin, so `run_evals.py` needs no new flag for that. The real files are touched only by `apply`.
- **Round**: baseline run (`run_evals.py skills --runs 3`, once, R2, R6), `pick` chooses the weakest case (failed first, else most tokens, R3, R4), the agent reads its transcript and edits the blamed skill file in the scratch copy, `guard` refuses any changed path outside `.claude/skills|rules|workflows` (R13), `build` rebuilds the scratch plugin, the affected case is rerun with `--runs 3` (R6), `compare` applies the keep rule (R7), then `keep` commits the edit in the scratch repo or `drop` resets it. One edit per round, 3 rounds by default (R8).
- **Keep rule (R7)**: kept only when mean score of the rerun cases is higher and total tokens are not higher than the last kept state's run of the same cases. A partial run (cost cap reached) is dropped (R11). To compare like with like, the baseline for a round is the last kept report of the same case, rerun at baseline if needed.
- **Cost cap (R11)**: the skill passes `--max-cost-usd <cap minus spent so far>` to every `run_evals.py` call and stops when it reaches zero; `run_evals.py` already stops within one case.
- **Report and approval (R9, R10, R12)**: `improvetool.py report` prints scores before and after, tokens, wall time and the diff of kept edits from the scratch repo. With kept edits the skill asks `Apply` / `Discard` in one `AskUserQuestion`; no answer possible (unattended) counts as Discard. `apply` copies the kept files into the real repo and runs `build_plugin.py`. With no kept edit the report says so and nothing is asked.
- Alternatives rejected: editing the real files and reverting (a crash leaves a dirty repo, breaks R5); a new `--plugin` flag in `run_evals.py` (the copy already runs on its own plugin).

## Steps

- [x] **S1**: Spike where per-case tokens and time live: run `python3 scripts/run_evals.py skills --case router-fix --out <scratchpad>/spike` and read `<scratchpad>/spike/skills/result.json` and one trace. Record in Surprises the fields that give tokens (input, output, cache) and wall time per run and arm. If `result.json` has none, use the trace file `usage` fields · covers R6 · check: Surprises names the field path used for tokens per case
- [x] **S2**: In `scripts/run_evals.py` add per-case `tokens` (mean tokens per run, with-potato arm) and `wall_seconds` to the `skills` report (`skills.tokens: {case: n}`, `skills.tokens_total`, `skills.wall_seconds`), using the source found in S1, and print the total in the summary. Update the docstring report shape · covers R6, R9 · check: `python3 scripts/run_evals.py skills --case router-fix --out <scratchpad>/s2` writes a `report.json` whose `skills.tokens.router-fix` is a number above 0, and `python3 -m py_compile scripts/run_evals.py` exits 0
- [x] **S3**: Write `.claude/skills/potato-improve/scripts/improvetool.py` (stdlib only, usage in the docstring) with commands: `scratch` (copy `.claude`, `packaging`, `scripts` to a new temp folder, run its `build_plugin.py`, `git init` and commit as base, print the path); `pick REPORT` (print JSON `{case, reason: failed|costly, score, tokens, trace, skill}`: lowest score below 1, ties by tokens, else most tokens; `trace` is the first with-potato trace of that case under the report folder; `skill` is the skill file path from the case-name prefix map); `guard DIR` (list changed paths in the scratch repo; exit 1 and print `refused: <path>` if any is outside `.claude/skills/`, `.claude/rules/`, `.claude/workflows/`, and `drop` them; nothing under `.claude/skills/*/scripts` counts as allowed either, only `.md` and `.js` and rule files, so a loop cannot change tools or graders); `build DIR` (rerun `build_plugin.py` in the scratch); `compare BEFORE AFTER` (two report.json paths: print `KEEP <why>` when the after mean over the cases both contain is higher and `tokens_total` is not higher, else `DROP <why>`; a partial after report is always `DROP partial`); `keep DIR` (commit the working changes); `drop DIR` (reset and clean the scratch repo); `diff DIR` (diff of base to HEAD); `apply DIR` (run guard, copy the changed files from the scratch into the real repo, run the real `build_plugin.py`; print the files copied); `selftest`. `selftest` builds two sample report pairs and a temp git repo and checks: higher score and higher tokens gives DROP (SC2), higher score and equal tokens gives KEEP, equal score gives DROP, a partial report gives DROP, a changed `packaging/evals/` file or a `.py` file is refused by guard (R13), `pick` chooses the failed case over the costly one and the costliest when all pass · covers R3, R4, R5, R7, R13 · check: `python3 .claude/skills/potato-improve/scripts/improvetool.py selftest` prints `N of N checks correct` and exits 0
- [x] **S4**: Write `.claude/skills/potato-improve/SKILL.md` (frontmatter: `name: potato-improve`, a description that says what it does and when to use it (improve skills, self-improve, tune potato, evals), `argument-hint: [--rounds N] [--max-cost-usd C] [--case GLOB]`, `allowed-tools: Bash, Read, Edit, Glob, Grep, AskUserQuestion`). Steps: (1) work from the potato repo root, stop with one line if `scripts/run_evals.py` is missing; `I` = `python3 ${CLAUDE_SKILL_DIR}/scripts/improvetool.py`; parse `--rounds` (default 3), `--max-cost-usd`, `--case`; track spend from each report's `spent_usd`; (2) `I scratch`, then baseline `python3 <scratch>/scripts/run_evals.py skills --runs 3 [--case] --max-cost-usd <left> --out <scratch-out>/base`; on a run error stop, report it and change nothing (edge case); (3) each round up to N: `I pick <last kept report>`, read the trace and the blamed skill file, make ONE edit in the scratch copy (for a costly case aim to cut tokens: shorter instructions, fewer steps; for a failed case fix the cause seen in the trace), `I guard`, `I build`, rerun only that case with `--runs 3` and the cost left, `I compare <kept report for that case> <new report>`; KEEP gives `I keep`, DROP gives `I drop` and a one-line reason for the report; stop early when the cost is used up (a partial round is dropped); (4) report: a table of rounds (case, edit, score before and after, tokens before and after, KEEP or DROP and why), total wall time and spend, and `I diff`; (5) no kept edit: say so and end, ask nothing (R12); else one `AskUserQuestion` `Apply` / `Discard`; Apply runs `I apply` and `python3 scripts/build_plugin.py --check`; Discard or no answer changes nothing (R10). End with a one-line reply. Rules: never edit real files before step 5, never edit cases, graders, fixtures or scripts, one edit per round, a score is only trusted over 3 runs, never ask before the final approval. Add a row for `/potato-improve` under Helpers in `README.md`, and mention `improvetool.py selftest` where CLAUDE.md lists commands. Run `python3 scripts/build_plugin.py` · covers R1, R2, R3, R4, R6, R8, R9, R10, R11, R12, R13 · check: `python3 scripts/build_plugin.py --check` prints `plugin/ is up to date`, `claude plugin validate plugin` reports 0 errors, `python3 -m py_compile .claude/skills/*/scripts/*.py scripts/*.py` exits 0
- [x] **S4b**: Switch the loop to edit `plugin/skills/` in the scratch copy and run builds with `--plugin-dir` (spec Decisions, Edits); no edit under `.claude/`; update the skill, helper and selftest to match · covers R5, R6 · check: selftest passes and grep finds no `.claude/skills` write path in the loop
- [x] **S5**: Run the loop for real on a seeded weak skill, in a scratch copy of the repo outside this repo (never in the real one): copy the repo to `<scratchpad>/seed`, in its `.claude/skills/potato-plan/SKILL.md` delete the Coverage step (step 6) so `plan-*` cases fail, run `python3 scripts/build_plugin.py` there, then from `<scratchpad>/seed` run `claude -p "/potato-improve --rounds 1 --max-cost-usd 8 --case 'plan-*'" --allowedTools "Bash,Read,Edit,Glob,Grep" --plugin-dir ...` (or the `.claude/skills` copy). Read the report. If the run is too noisy or costly to prove SC1, record that in Surprises with the numbers and rely on the selftest for SC2 · covers R2, R3, R5, R6, R7, R9, R10, R11 · check: the report shows score before and after, tokens, time and a diff; `git -C <scratchpad>/seed status --short .claude plugin` shows no change (no answer to the approval question counts as Discard, SC3); spend stays within the cap plus one case (SC5)

## Validation

- `python3 .claude/skills/potato-improve/scripts/improvetool.py selftest` → all checks correct: a higher score with higher tokens is dropped (SC2, R7), a path outside skills, rules or workflows is refused (R13), failed cases are picked before costly ones (R3, R4).
- `python3 scripts/run_evals.py skills --case router-fix --out <scratch>` → `report.json` has `skills.tokens.router-fix` above 0 and `skills.wall_seconds` (SC4).
- S5 run → report with before and after scores, tokens, time and diff (SC4); with the approval unanswered no file under `.claude/skills/` or `plugin/` differs (SC3); spend within one case of the cap (SC5); a seeded weak `potato-plan` gets an edit and a higher rerun score, or the run records why not (SC1).
- `python3 scripts/build_plugin.py --check`, `claude plugin validate plugin`, py_compile and `node --check .claude/workflows/*.js` all pass.

## Progress

- 2026-12-06 21:26 S1: done, spike run of router-fix read; token source recorded in Surprises
- 2026-12-06 21:32 S2: done, `run_evals.py skills --case router-fix` wrote `skills.tokens.router-fix` = 185119, `wall_seconds` = 42; py_compile passed
- 2026-12-06 21:45 S3: done, `improvetool.py selftest` printed `10 of 10 checks correct`, exit 0; scratch, guard, keep, drop, diff, spent and apply also tried by hand in a scratch copy of the repo
- 2026-12-06 21:52 S4: done, `build_plugin.py --check` up to date, `claude plugin validate plugin` passed (2 known warnings, 0 errors), py_compile and node --check passed
- 2026-12-06 22:08 S4b: done, `improvetool.py selftest` printed `11 of 11 checks correct` (also from the built `plugin/skills/improve/` copy); grep finds `.claude/skills` in the helper only inside selftest fixtures and none in SKILL.md; by hand in a scratch copy: edit to `plugin/skills/plan/SKILL.md` kept, `plugin/evals/x.md` refused, `apply` wrote the line to `.claude/skills/potato-plan/SKILL.md` and `build_plugin.py --check` was up to date
- 2026-12-06 22:16 S5: done, rerun after S4b on a stronger seed in a copy outside the repo: 1 round, plan-1 0.00 -> 1.00 over 3 runs, tokens 152828 -> 145529, KEEP; edit to `plugin/skills/plan/template.md` in the scratch with no permission prompt; wall 405 s, spend 2.43 USD of 8; no answer counted as Discard, seed `.claude` and `plugin` checksums unchanged; `apply` of that scratch into a second copy wrote `.claude/skills/potato-plan/template.md` and `build_plugin.py --check` was up to date
- 2026-12-06 22:16 Validation: selftest 11 of 11, `run_evals.py skills --case router-fix` gave `skills.tokens.router-fix` = 186591 and `wall_seconds` = 42, build_plugin `--check` up to date, `claude plugin validate plugin` passed with warnings, py_compile and node --check passed

## Decision log

- Loop mechanics live in `improvetool.py`, the skill only decides the edit (keeps the skill short and the keep rule testable) · decided by agent at level 3 · 2026-12-06
- Scratch copy is a temp git repo made from `.claude`, `packaging`, `scripts`, so `run_evals.py` needs no `--plugin` flag and drop and diff are plain git (simplest design) · decided by agent at level 3 · 2026-12-06
- Allowed edit paths: `.md` and `.js` under `.claude/skills/`, `.claude/rules/`, `.claude/workflows/`; never `.py` or anything under `packaging/evals/` (R13; stops the loop from changing graders or tools) · decided by agent at level 3 · 2026-12-06
- Unattended runs (no answer to the final question) count as Discard (R10: apply nothing unless approved) · decided by agent at level 3 · 2026-12-06
- Per-case tokens added to the `run_evals.py` report because the keep rule needs them (R6, R7) · decided by agent at level 3 · 2026-12-06
- Plan approved by agent at level 3 · 2026-12-06
- `scratch` prints JSON `{dir, runs, kept}` instead of one path: the scratch repo sits in `<tmp>/repo`, eval runs in `<tmp>/runs/`, the kept report in `<tmp>/kept.json`, so run output never lands in the scratch git repo · decided by agent at level 3 · 2026-12-06
- `keep DIR REPORT` also merges the rerun's cases into `kept.json` (the last kept score, tokens and trace folder per case), and the skill calls it once with the baseline. `pick` and `compare` read `kept.json`, so the "before" of a round is always the last kept state of that case · decided by agent at level 3 · 2026-12-06
- `compare` sums tokens over the cases both reports hold, not `tokens_total`, since a rerun holds one case and the kept report all of them · decided by agent at level 3 · 2026-12-06
- Added `spent RUNS` (sum of `spent_usd` over every run report) so the skill computes the cost left from files, not from memory · decided by agent at level 3 · 2026-12-06
- `pick` prefers the trace of a failed run of the case; the case-name prefix maps to `potato-<prefix>`, `router` to `potato` · decided by agent at level 3 · 2026-12-06
- `potato-improve` ships in `plugin/` like every skill (`build_plugin.py` copies all `potato-*`); outside the potato repo it stops in step 1 with one line · decided by agent at level 3 · 2026-12-06
- S4b: the scratch git repo now tracks `plugin/`; the loop edits `.md` and `.js` under `plugin/skills|rules|workflows` there, and `guard` refuses `.claude/` as well. `build` is gone (a rebuild would wipe the plugin edits) and `drop` no longer rebuilds. `run_evals.py` in the scratch already runs `claude plugin eval <scratch>/plugin` (and `--plugin-dir` for the build), so it needs no change (simplest way to meet the spec Decision) · decided by agent at level 3 · 2026-12-06
- S4b: `apply` maps each kept plugin file back to its `.claude/` source (`plugin/skills/X` to `potato-X`, `rules`, `workflows/flow.js` to `potato-flow.js`). It replaces only the changed lines, reverse-maps the plugin names in them (`potato:X` to `potato-X`, `../X` to `../potato-X`, the `name:` line, the workflow edits), and proves the result by running the real `build_plugin.py` rewriter on it in memory; any file that does not rebuild to the kept plugin file exactly stops the apply before anything is written. After writing it rebuilds `plugin/` and checks each file matches the scratch (keeps R10 safe; a full reverse rewrite would not be exact) · decided by agent at level 3 · 2026-12-06
- S4b: `improvetool.py` writes the `potato-` prefix as `"potato" + "-"`, since `build_plugin.py` rewrites `potato-<name>` inside `.py` files of the plugin copy and broke the plugin copy's selftest · decided by agent at level 3 · 2026-12-06
- S5 seed (rerun): removed from potato-plan the `covers R#` part of the Draft step, the Coverage step and the `covers` field of the template, since removing the Coverage step alone did not make plan-1 fail; the seed's `.claude` and `plugin` were compared by checksum before and after, not with git, so no commit was needed in the copy · decided by agent at level 3 · 2026-12-06
- S5 runs `--case plan-1` instead of `plan-*`: a baseline of 3 plan cases with 3 runs each costs about the whole 8 USD cap, which would leave no round to test · decided by agent at level 3 · 2026-12-06

## Surprises

- S1: `result.json` of `claude plugin eval` has no tokens, only `costUsd` and `durationSeconds` per run and `durationSeconds` for the whole run. Tokens come from the trace: the last event `type: result`, field `modelUsage.<model>.{inputTokens, outputTokens, cacheReadInputTokens, cacheCreationInputTokens}`, summed (the same sum the build metrics use). Wall time: top-level `durationSeconds` of `result.json`.
- R4 and R7 together: a costly case that already scores 1.0 cannot score higher, so by the keep rule a token-cutting edit on an all-pass case is always dropped. Implemented as the spec says (`equal score gives DROP`); worth a spec decision whether R7 should read "score not lower and tokens lower" for costly cases.
- S5: removing the Coverage step from potato-plan did not weaken it: plan-1 scored 1.00 over 3 runs (159939 tokens per run), so `pick` chose it as `costly`, not `failed`. A real SC1 test needs a stronger seed (for example drop the Draft rule that every step has a `check:`).
- S5 blocker: Claude Code treats every file under a `.claude/` folder as a sensitive file. The Edit tool is refused there even in a temp folder, with `--allowedTools Edit`, a path rule `Edit(//<dir>/**)` or `--permission-mode acceptEdits` (tried each in a scratch folder). The same Edit on `<tmp>/skills/a/SKILL.md` (no `.claude` in the path) works. So the loop as built asks a permission prompt for every edit (interactive) or cannot edit at all (unattended, breaks US1 scenario 3). The S5 agent rightly refused to use `sed` instead. Resolved by the spec Decision "Edits" and step S4b (the loop edits `plugin/` in the scratch). Options were: (a) `scratch` keeps an editable mirror of skills, rules and workflows outside `.claude/` and `build` syncs it in before building; this routes around the sensitive-file check, with `guard` and the final approval still in place; (b) accept one permission prompt per edit and drop the unattended claim; (c) run the loop only with bypassed permissions. Needs a maintainer decision.

## Outcome

Delivered: the `potato-improve` skill and `improvetool.py` (scratch copy, pick, guard, compare, keep, drop, diff, spent, apply, selftest), per-case tokens and wall time in `run_evals.py`, README and CLAUDE.md entries. The loop edits the built `plugin/` in the scratch copy (no permission prompt), and `apply` maps kept edits back to `.claude/` exactly.

| requirement | evidence | result |
|---|---|---|
| R1 | `.claude/skills/potato-improve/SKILL.md`, `plugin/skills/improve/`; `claude plugin validate plugin` passed | pass |
| R2 | S5: baseline `run_evals.py skills --runs 3 --case plan-1` ran first (`runs/base/report.json`) | pass |
| R3 | S5: plan-1 failed (0.00), picked as `failed`, trace read, edit to the plan template; selftest `pick: failed before costly` | pass |
| R4 | selftest `pick: costliest when all pass`; first S5 picked plan-1 as `costly` | pass |
| R5 | S5: edit made in `/tmp/potato-improve-*/repo/plugin/`; seed checksums unchanged; selftest guard refuses `.claude/` | pass |
| R6 | S5 rerun `--runs 3 --case plan-1`; `skills.tokens` in reports (base 152828, r1 145529) | pass |
| R7 | S5 KEEP at 0.00 -> 1.00 and fewer tokens; selftest DROP on higher tokens, equal score, partial | pass |
| R8 | `--rounds` default 3 in the skill; S5 ran 1 round with one edit | pass |
| R9 | S5 report: table with scores and tokens, wall 405 s, spend 2.43 USD, diff | pass |
| R10 | S5: unanswered question counted as Discard, seed unchanged; `apply` tried on a copy and selftest `apply: maps a plugin edit back to .claude/` | pass |
| R11 | skill passes cost left to each run, `I spent`; selftest partial DROP | pass (cap not reached live) |
| R12 | first S5 run: `No edit kept; nothing to apply.`, no question | pass |
| R13 | selftest `guard: refuses evals, .py and .claude/, keeps the plugin SKILL.md`; by hand `plugin/evals/x.md` refused | pass |
| SC1 | S5: seeded weak potato-plan, plan-1 0.00 -> 1.00 over 3 runs | pass |
| SC2 | selftest `higher score, higher tokens: DROP (SC2)` | pass |
| SC3 | S5: `.claude` and `plugin` checksums of the seed equal before and after | pass |
| SC4 | S5 report lists scores, tokens, time and diff; router-fix report has `tokens` and `wall_seconds` | pass |
| SC5 | S5 spend 2.43 USD of 8; `run_evals.py` stops within one case of the cap | pass (cap not reached live) |

Left: the cap was never reached in a live run (R11, SC5 shown by design and selftest only). Open spec question in Surprises: R7 makes token-only edits on an all-pass case always DROP.

## Review

Date: 2026-12-06 · Verdict: Pass
Security check: ran (file paths and subprocess calls in improvetool.py apply and guard), 0 findings

Reran in this session: `improvetool.py selftest` printed 11 of 11 (also from `plugin/skills/improve/`). `build_plugin.py --check` reported up to date. py_compile and `node --check` passed. `claude plugin validate plugin` passed with warnings. `run_evals.py skills --case router-fix` gave `skills.tokens.router-fix` = 188371, `tokens_total` = 188371, `wall_seconds` = 36 and spent 0.33 USD. By hand on a repo copy: scratch, then edit `plugin/skills/plan/SKILL.md`, then guard refused `plugin/evals/plan-1/x.md` (exit 1). compare printed KEEP 0.00 -> 1.00 with tokens 1000 -> 900, then keep and diff ran. `.claude` and `plugin` checksums stayed the same before apply. apply wrote the line back with `/potato:spec` mapped to `/potato-spec`, and `build_plugin.py --check` reported up to date. I did not rerun the live S5 loop (about 2.5 USD and nested agents) because its artifacts are gone. SC1, SC3 and SC5 rest on the recorded S5 run plus the checks above.

| # | Severity | Where | Req | Finding |
|---|---|---|---|---|
| F1 | low | `.claude/skills/potato-improve/scripts/improvetool.py:214` | - | `rules/python.md`: "Add type hints to every public function signature". `load_builder(repo: str)` has no return type. The same gap is in `Mapper.__init__(self, bp)` (:225), `Mapper.source` (:235) and `quiet(fn, *args)` (:349). |
| F2 | low | `scripts/run_evals.py:78` | - | `rules/python.md`: "Keep comprehensions to one `for` and one condition". `usage_tokens` uses a generator with two `for` clauses (moved from `stream_metrics`). |
| F3 | low | `specs/014-self-improve/spec.md` R4, R7 | R4 | When every case passes (score 1.0), the score cannot go higher, so R7 drops every token-cutting edit that R4 proposes. US1 scenario 2 can never keep an edit. The code follows the spec. The spec question is still open in Surprises. fixed: keep rule for all-pass cases, specs/016-harden-the-flow R21 |
| F4 | low | `specs/014-self-improve/plan.md` Outcome | R11, SC5 | No live run reached the cost cap. The cap stop is shown only by design, the selftest partial-DROP check and the feature 12 cap in `run_evals.py`. |

Accepted F4 (tidy 2026-12-07): no live run reached the cap; covered by the selftest partial-DROP check.

## Evaluation

Date: 2026-12-06 · Result: Pass · Started with: `none (no app: CLI and library check)`

| # | Scenario | How | Result | Evidence |
|---|---|---|---|---|
| E1 | US1: Given a failing case, when improve runs, then it reads the transcript and edits the blamed skill | CLI, no browser | `improvetool.py selftest` printed `pick: failed before costly`; SKILL.md step 3 reads trace; recorded S5 run | Pass |
| E2 | US1: Given all pass, when it runs, then it picks the costliest case | CLI, no browser | selftest `pick: costliest when all pass` | Pass |
| E3 | US1: Given no user, then loop runs without asking until final approval | CLI, no browser | SKILL.md rule: ask nothing before step 5 | Pass |
| E4 | US2: Given an edit, then kept only if score higher and tokens not higher | CLI, no browser | selftest: higher/higher tokens DROP, higher/equal KEEP, equal score DROP, partial DROP | Pass |
| E5 | US3: Given loop finished, then report shows scores, tokens, time, diff; Apply/Discard | CLI, no browser | SKILL.md steps 4-5 read; selftest `apply: maps a plugin edit back to .claude/`; no live run (cost) | Pass |
| E6 | US4: Given a cost cap, then loop stops | CLI, no browser | SKILL.md passes cost left to each run; `run_evals.py` has `--max-cost-usd`; cap not reached live | Pass |
