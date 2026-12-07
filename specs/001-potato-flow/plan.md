# Plan: potato-flow

Status: Approved · Spec: spec.md (approved 2026-11-29) · Created: 2026-11-29 · Approved: 2026-11-29

## Context

- `.claude/workflows/potato-flow.js` (new): the dynamic workflow, started with `/potato-flow specs/NNN-slug [--rounds N]`. The folder `.claude/workflows/` exists and is empty. A workflow is a JavaScript file: `export const meta = { name, description }`, then a body with top-level `await` that calls `agent(prompt, { schema, label })` and `log(text)`; `args` is a global holding what the user passed. The script itself can't read files or run commands; only its agents can. Source: https://code.claude.com/docs/en/workflows.md
- `.claude/skills/potato-spec/scripts/spectool.py` (change): add a `state` command, and fix `VERDICT_RE`. Today it is `^Verdict:\s*(\w+)`, but potato-review writes `Date: <date> · Verdict: Pass` on one line, so `spectool.py find` always shows `review:?`. The new pattern is `\bVerdict:\s*(\w+)`.
- `.claude/skills/potato-flow/` (delete): the headless `flow.py` from the first plan. Its `state()` and `next_step()` logic moves into `spectool.py state`.
- `.claude/skills/potato-implement/SKILL.md`, `.claude/skills/potato-review/SKILL.md` (reuse, no change): the skills each step agent runs.
- `.claude/CLAUDE.md` (change): add `.claude/workflows/` to Layout, the JavaScript exception to Conventions, and `node --check .claude/workflows/*.js` to Commands.
- `README.md` (change): new "Hands-off implement and review" subsection after "Bugs and small changes", plus an Install note (copy `.claude/workflows/potato-flow.js` too; Pro users turn on dynamic workflows in `/config`).
- File states, in `specs/NNN-slug/`: `spec.md` `Status: Draft | Approved | Done`; `plan.md` `Status:`, open steps `- [ ] **S#**` under `## Steps`, `## Outcome` is `Not started.` until implement fills it, `## Review` holds `Verdict: Pass | Changes needed` and findings rows starting `| F`; `fix.md` `## Evidence` is filled when it is not empty and has no `<placeholder>`.
- Tools found: `node` v26 (for `node --check` and the harness), `python3`. No `tmux` or `expect`, so the interactive end-to-end run is driven with Python's standard `pty` module.
- Scratch folder `$S`: the session's scratchpad directory (or `/tmp/potato-flow-test` without one). Tests and sample repos live there and are not committed (CLAUDE.md: test against sample files in a scratch directory).

## Approach

The deterministic part (reading files, picking the next step) stays in Python, where it is easy to test: `spectool.py state specs/NNN-slug --reviews N --rounds N` prints one JSON object:

```json
{"kind": "feature", "spec": "Approved", "plan": "Approved", "open": 2, "outcome": false,
 "evidence": null, "verdict": "-", "findings": [], "hash": "<sha256 of plan.md or fix.md>",
 "action": "run", "step": "implement", "message": "", "next": ""}
```

`action` is `run` (with `step` = `implement` or `review`) or `stop` (with `message`, `next` = the `Next:` line, and `findings` rows when the verdict is `Changes needed`). The rules are those from the first plan's `next_step()`: Done → nothing to do; spec or plan not Approved → name the skill; Pass → ship line; `Changes needed` and `reviews >= rounds` → round limit; open steps or no Outcome → implement; else review. For a fix: no evidence → `run /potato-fix`; Pass → ship; `Changes needed` after one review → `/potato-fix`; else review.

The workflow is a thin loop:

1. Parse `args` (a string like `specs/001-x --rounds 3`, or an object `{folder, rounds}`). No folder → log the usage and end.
2. Status agent: run the `state` command and return its JSON through a `schema`. A `null` result (run stopped) → log and end (R18).
3. `stop` → log `message`, the findings, and `next`; end.
4. Same `hash` as after the previous step → log "changed nothing" and end (R12).
5. Step agent: "Use the Skill tool to run potato-<step> with argument <folder>", plus headless rules: no user is present; in potato-review on a plan, when the verdict is `Changes needed`, take `Hand to implement` without asking (R9); when an answer from the user is needed, stop and return `status: question`; never commit, push or open a pull request (R14). The schema returns `{status: done|question|failed, summary, question}`.
6. Log `<step>: <status> <summary>` (R15). `question` or `failed` → log the question or cause and a `Next:` line, end (R11, R12). Count review runs, loop to 2. A hard cap of `2 * rounds + 2` steps guards against loops.

Each `agent()` is a separate subagent, so the review starts without the implement conversation (R4, proved by the spike). Permission prompts and hooks come from the project's settings, because workflow agents "use your permission rules" (R10, R13). Workflows run in the background (R17).

Why not let an agent read the files: a script is deterministic and unit-tested; an agent counting checkboxes is not (user's choice).

## Steps

- [x] **S1**: Spike in `$S/spike`. Add a temporary skill `.claude/skills/zz-probe/SKILL.md` whose only step writes `probe ran` to `$S/spike/probe.txt`, and a spike workflow `$S/spike/spike.js` with two agents: agent 1 is told "the code word is PAPAYA-42", runs the probe skill through the Skill tool and returns `{ran: boolean}` by schema; agent 2 is asked which code word was mentioned earlier and returns `{word: string}`, with `none` if it saw none. Run it with `claude -p "Run the workflow script at $S/spike/spike.js" --allowedTools Workflow "Write($S/**)" --permission-mode acceptEdits --output-format json`. Record in Surprises how `agent()` results, `log()` and the end of the script show up. Delete `zz-probe` afterwards. If the skill didn't run or agent 2 knows the word: stop, set `spec.md` to Draft and report (spec Constraint). · covers R3, R4 · check: `cat $S/spike/probe.txt` prints `probe ran`, agent 2 returned `none`, and `ls .claude/skills | grep -c zz-probe` prints `0`
- [x] **S2**: Fix `VERDICT_RE` and add `state` to `spectool.py` (docstring usage included). Write `$S/test_state.py` (`unittest`) with fixture folders: draft spec, draft plan, spec without plan, spec Done, verdict Pass, open steps, Outcome filled without a verdict, `Changes needed` with open steps, `Changes needed` at the round limit (findings in output), fix without evidence, fix with evidence, fix Pass, fix `Changes needed` after a review, a missing folder (exit 2), and that `find` now shows `review:Pass`. · covers R1, R2, R6, R7, R8, R19, R20 · check: `python3 -m py_compile .claude/skills/*/scripts/*.py && python3 -m unittest discover -s "$S" -p "test_state.py" -v`
- [x] **S3**: Write `.claude/workflows/potato-flow.js` as in Approach. Write `$S/harness.mjs`: it copies the workflow to `$S/wf.mjs`, sets fake globals `args`, `log` and `agent` (answers from a scenario list, records prompts), and runs it with `await import()`. Scenarios: implement then review Pass (ship line); `Changes needed` then implement then Pass (4 steps); round limit (stops with findings); `--rounds 1`; question (logs it and stops); failed step; agent returns `null` (stopped); unchanged hash; gate stop (no step agent called); missing folder (usage). Assert prompts name the skill and folder, contain `Hand to implement` and the never-commit rule, and each step logs one line. · covers R5, R6, R8, R9, R11, R12, R14, R15, R16, R18 · check: `node --check .claude/workflows/potato-flow.js && node $S/harness.mjs` prints `all scenarios passed`
- [x] **S4**: Delete `.claude/skills/potato-flow/`. Update `.claude/CLAUDE.md` (Layout, Conventions exception, `node --check` command) and `README.md` (subsection and Install note). · covers R17 · check: `test ! -e .claude/skills/potato-flow && grep -n "potato-flow" README.md && grep -n "workflows" .claude/CLAUDE.md`
- [x] **S5**: End-to-end in a scratch git repo `$S/e2e`: copy `.claude/` (skills, workflows, hooks, settings), add a `PreToolUse` hook in its `.claude/settings.json` that appends each tool call to `$S/e2e-hook.log`, add an approved sample feature `specs/001-sample` (spec plus a one-step plan: a Python function `add(a, b)` and its `unittest`, check `python3 -m unittest`), plus `specs/002-draft` (draft spec), and commit. Then:
  1. Headless gate run: `claude -p "/potato-flow specs/002-draft" --allowedTools "Workflow(potato-flow)"` prints `run /potato-spec` and starts no step.
  2. Interactive run, driven by `$S/drive.py` (Python `pty`): start `claude` in `$S/e2e`, accept the folder trust dialog, send `/potato-flow specs/001-sample`, answer every permission prompt with Yes and log its text, and wait (30 min timeout) until `Next:` shows up. Save the transcript to `$S/e2e-transcript.txt`.
  If the pty driver can't work the TUI after 3 real attempts, hand step 2 to the user with exact commands. · covers R10, R13, R17 · check: transcript contains `Next: /potato-ship specs/001-sample` and at least one approved permission prompt; `$S/e2e-hook.log` has entries from the run; `git -C $S/e2e log --oneline | wc -l` is unchanged

## Validation

- `python3 -m py_compile .claude/skills/*/scripts/*.py` → no output, exit 0.
- `node --check .claude/workflows/potato-flow.js` → no output, exit 0.
- `python3 -m unittest discover -s "$S" -p "test_state.py" -v` → all `ok` (SC2 gate logic).
- `node $S/harness.mjs` → `all scenarios passed` (loop, stop rules, prompts).
- S1 spike → `probe ran` and `none` (SC3: the review agent can't see another agent's conversation).
- S5 headless gate run → `run /potato-spec`, no step agent (SC2 end to end).
- S5 interactive run → ship line with approved prompts in the transcript (SC1, SC4); hook log entries (R13); no new commits in `$S/e2e` or this repo (SC5).
- `python3 .claude/skills/potato-spec/scripts/spectool.py find` → shows real verdicts, e.g. `review:Pass`, instead of `review:?`.

## Progress

- 2026-11-29 S1: attempt 1 blocked. The headless session had no Workflow tool (it reported only `EnterWorktree` for a "workflow" search), so the spike did not run. Dynamic workflows are likely not turned on (Pro: `/config`, "Dynamic workflows" row). `zz-probe` and `$S/spike/spike.js` are kept for the rerun.
- 2026-11-29 S1: done after the user turned on dynamic workflows. Run `wf_d768d8e5-a48` via the Workflow tool in the main session: agent 1 used Skill and Write and returned `{ran: true}`, `probe.txt` holds `probe ran`, agent 2 returned `{word: "none"}`. `zz-probe` deleted (`grep -c` prints 0). Check passed.
- 2026-11-29 S2: done, `py_compile` and `python3 -m unittest discover -s "$S" -p "test_state.py" -v` passed (21 tests). `find` now reads the verdict from `## Review`.
- 2026-11-29 S3: done, `node --check .claude/workflows/potato-flow.js && node $S/harness.mjs` passed (12 scenarios, `all scenarios passed`).
- 2026-11-29 S4: done, check passed (`.claude/skills/potato-flow` gone, README and CLAUDE.md updated). The edit adding a `spectool.py` allow rule to `.claude/settings.json` was blocked by the auto mode classifier; the user approved it and it was added.
- 2026-11-29 S5: done. Scratch repo `$S/e2e` (copy of `.claude/`, logging `PreToolUse` hook, approved `specs/001-sample`, draft `specs/002-draft`, 1 commit).
  - Headless gate run on `specs/002-draft`: only the status agent ran, result names `/potato-spec` then `/potato-plan`, no step agent, no denials.
  - Interactive run (auto mode, the user's default): `/potato-flow specs/001-sample` finished in 53s, 5 agents (status, implement, status, review, status), `review:Pass`, `python3 -m unittest` OK (2 tests), summary names `/potato-ship specs/001-sample`.
  - Interactive run with `--permission-mode default` (after a reset): 3 permission prompts approved by the pty driver ("Run a dynamic workflow?", Skill `potato-implement`, Skill `potato-review`), then the run continued to `review:Pass` in 42s and the driver saw `/potato-ship specs/001-sample`.
  - Hook log: every agent's tool calls (Bash, Skill, Edit, Read, StructuredOutput) went through the project `PreToolUse` hook.
  - `git -C $S/e2e log --oneline | wc -l` = 1 before and after; this repo: `git log main..HEAD` = 0.
  - The pty driver needed 4 fixes (trust dialog default is "No", unflushed transcript, prompt timing, the workflow dialog text).

## Decision log

- Status and next-step logic in `spectool.py state`, run by a status agent (user's choice: deterministic and unit-tested; an agent reading files is less reliable) · 2026-11-29
- `VERDICT_RE` fix included here, not in a separate fix (`state` needs the verdict, and the same regex feeds `find`) · 2026-11-29
- End-to-end testing figured out by Claude (user's instruction "figure it out to test"): headless `claude -p` for the gate check, a Python `pty` driver for the interactive run with real permission prompts, and a logging hook to prove hooks run · 2026-11-29
- Spike runs headless with `--allowedTools Workflow` (cheapest way to prove skills run in fresh workflow agents before building) · 2026-11-29
- The workflow's JavaScript is tested with a Node harness that fakes `agent`, `log` and `args` (the workflow runtime has no test mode) · 2026-11-29
- The workflow has no top-level `return` (logs carry the outcome), so `node --check` works on it as an ES module · 2026-11-29
- Allow rule `Bash(python3 .claude/skills/potato-spec/scripts/spectool.py *)` in `.claude/settings.json`, so the status agent (about 4 calls per round) doesn't prompt every time; other permissions still pause the run (R10) · 2026-11-29
- The allow rule for `spectool.py` was added after the user approved it (the auto mode classifier blocks self-granted permissions) · 2026-11-29
- SC4 is shown with skill and workflow permission prompts, the only prompts the run raised in default mode (see Surprises) · 2026-11-29
- Earlier plan (headless `flow.py`) replaced after the spec switched to a workflow; its gate logic is reused in `state` · 2026-11-29

## Surprises

- The spike ran from the main session with the Workflow tool (`scriptPath`), not with `claude -p` as planned: the headless session had no Workflow tool until workflows were turned on. Facts seen: `args` arrives verbatim as a string (`"specs/001-potato-flow --rounds 3"`); `agent()` with a `schema` returns the parsed object; `log()` lines come back in the run result's `logs` array; the authoring reference says the script may `return` a value, and `Date.now()`, `Math.random()` and argless `new Date()` throw.
- A plain `\bVerdict:` match would also hit prose that mentions `Verdict: Pass` (this plan's Context does). S2 reads the verdict only from the `## Review` section.
- Claude Code ignores a project's `permissions.allow` until the folder is trusted ("Ignoring 1 permissions.allow entry ... this workspace has not been trusted"). In an untrusted folder the status agent was denied and the workflow stopped cleanly with the error (R12 in practice). README users must trust the folder once.
- In default permission mode the only prompts were the Workflow tool and the two Skill calls. After a skill is approved, its `allowed-tools` (potato-implement and potato-review list unscoped `Bash`, `Write`, `Edit`) let the agent run commands such as `git checkout -b` and `cat > calc.py` without asking. Not changed here (out of scope); worth narrowing those skills' `allowed-tools`.
- With the user's default auto mode, the classifier approved everything and no prompt appeared.
- `spectool.py` `VERDICT_RE` misses the verdict potato-review writes (`Date: ... · Verdict: ...`), so `find` always showed `review:?`. Fixed in S2.

## Outcome

Delivered: `/potato-flow specs/NNN-slug [--rounds N]`, a dynamic workflow in `.claude/workflows/potato-flow.js` that loops implement and review in fresh agents and stops at every human gate. Status and next-step logic is `spectool.py state` (unit-tested), which also fixes the verdict lookup so `spectool.py find` shows real review results. Old `flow.py` removed. CLAUDE.md, README and the `spectool.py` allow rule in `.claude/settings.json` updated.

| Requirement | Evidence | Result |
|---|---|---|
| R1 | `test_state.py` (21 tests); e2e status agents ran `spectool.py state` | pass |
| R2 | `test_draft_spec`, `test_draft_plan`, `test_spec_without_plan`, `test_spec_done`; harness `gate stop runs no step`; e2e headless gate run | pass |
| R3 | spike S1 (skill ran in an agent); e2e implement agent ran Skill `potato-implement` | pass |
| R4 | spike S1 (second agent returned `none`); e2e review in its own agent | pass |
| R5 | harness `changes then pass (two rounds)`; `test_changes_with_open_steps_implement`, `test_changes_handled_review` | pass |
| R6 | `test_round_limit`, `test_rounds_option`; harness `rounds option string and object` | pass |
| R7 | `test_verdict_pass`, `test_fix_pass`; e2e runs ended with `/potato-ship specs/001-sample` | pass |
| R8 | `test_round_limit` (findings rows); harness `round limit shows findings` | pass |
| R9 | harness asserts `Hand to implement` in the step prompt | pass (prompt only; not exercised against a real `Changes needed` review) |
| R10 | e2e default mode: 3 prompts approved, run continued | pass |
| R11 | harness `question stops the loop` | pass |
| R12 | harness `failed step`, `stopped step agent`, `unchanged hash stops`; e2e untrusted-folder run stopped on the denied status command | pass |
| R13 | e2e hook log shows every agent's tool calls | pass |
| R14 | harness asserts the never-commit rule; e2e commit count unchanged | pass |
| R15 | harness asserts one `<step>: <status>` log line per step | pass |
| R16 | harness: every scenario ends with a `Next:` line | pass |
| R17 | e2e: workflows run in the background (`/workflows` status line, session prompt free during the run) | pass |
| R18 | harness `stopped status agent (null)`, `stopped step agent (null)` | pass |
| R19 | `test_fix_with_evidence_review`, `test_fix_changes_after_review` | pass (unit level; no e2e fix run) |
| R20 | `test_fix_without_evidence` | pass |
| SC1 | e2e auto-mode run: `review:Pass`, ship line, no human input | pass |
| SC2 | `test_state.py` gates + e2e headless gate run | pass |
| SC3 | spike S1: agent 2 returned `none` | pass |
| SC4 | e2e default-mode run: 3 prompts approved, run continued | pass (prompts were Workflow and Skill calls, not a Bash command; see Surprises) |
| SC5 | `$S/e2e` 1 commit before and after; `git log main..HEAD` = 0 here | pass |

Left: the `Changes needed` loop (R5, R9) was proved with the harness only, not with a real failing review. Narrowing `allowed-tools` in potato-implement and potato-review is a separate change.

## Review

Date: 2026-12-05 · Verdict: Pass

Reviewed commit `ae9a11b` (already on `main`, so the diff against the merge base is empty). The scratch `test_state.py` and `harness.mjs` from implement were gone, so the reviewer rebuilt equivalents in its own scratchpad and ran them:

- `python3 -m py_compile .claude/skills/*/scripts/*.py` → exit 0.
- `node --check .claude/workflows/potato-flow.js` → exit 0.
- State fixtures (16 cases: draft spec, draft plan, no plan, Done, open steps, no Outcome, Outcome filled, Pass with `Verdict: Pass` also in prose, `Changes needed` with open steps / handled / at the limit / `--rounds 1`, fix without evidence, fix with evidence, fix Pass, fix `Changes needed`) → all `ok`; the limit case returns the `| F1` row; `state specs/nope` exits 2.
- `spectool.py find` on fixtures → `review:Pass` and `review:Changes`; on this repo → `review:?` before this review.
- Workflow harness with fake `args`, `log`, `agent` (13 scenarios: pass, two rounds, `--rounds` as string and object, findings at the limit, question, failed, stopped status and step agents, unchanged hash, gate stop, no folder, step cap) → `all scenarios passed`. Step prompts name the skill and folder, `Hand to implement` and the never-commit rule.
- This review itself ran as the review step of a live `/potato-flow` run, in its own agent through the Skill tool (R3, R4 in practice).

| # | Severity | Where | Req | Finding |
|---|---|---|---|---|
| F1 | low | `.claude/workflows/potato-flow.js:79` | R16 | With no folder the run ends on `Usage: /potato-flow specs/NNN-slug [--rounds N]`, not a `Next:` line (harness `no folder`: last log is the usage line). The usage line is still the right next action. fixed: potato-flow with no folder now runs build mode (specs/006-build-the-roadmap) |
| F2 | low | `.claude/hooks/potato-banner.py`, `.claude/rules/*.md`, `.claude/settings.json` SessionStart | - | The feature commit also adds a banner hook and 13 rule files that no plan step asks for. They are named in the commit message, so they look deliberate, but they are outside this feature. |
| F3 | low | plan.md Validation | SC1, SC4 | The e2e evidence (S5) and the original unit and harness files lived only in a scratchpad that no longer exists, so the Validation commands can't be rerun as written. The reviewer's rebuilt checks cover the same logic; the interactive e2e was not rerun. |
| F4 | low | plan.md Outcome | R5, R9 | The `Changes needed` loop is proved with fakes only (as Outcome says). The first real review that ends in `Changes needed` will be the true test. |

Accepted F2, F3, F4 (tidy 2026-12-07): F2 was deliberate and is committed; F3 the scratch evidence is gone and the logic now has tests in tests/; F4 the Changes needed loop ran for real in the 016 review (round 1, two findings fixed).
