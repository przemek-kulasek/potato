# Plan: Architect

Status: Approved · Spec: spec.md (approved 2026-12-05) · Created: 2026-12-05 · Approved: 2026-12-05

## Context

- `.claude/skills/potato-architect/` (new): `SKILL.md` and `template.md` for `specs/architecture.md`.
- `.claude/skills/potato-spec/scripts/spectool.py`: shared helper. `next` with no folder (`next_cmd`, around line 291) prints one line per unfinished folder as `<path>  <status>  <command>`, or `nothing open`. `status(path)` returns the `Status:` word, `-` for a missing file. This plan adds an architecture line to `next`. `state`, `build` and `roadmap` do not change (build mode does not run the architect, spec Out of scope).
- `.claude/skills/potato/SKILL.md`: the router. Step 4 "None" runs `T next --level L` and offers the first line as `(Recommended)`; at level 3-4 with an approved roadmap it offers `/potato-flow` first. Step 5 already runs any `/potato-<skill> <arg>` with the Skill tool, so `/potato-architect` needs no new branch there.
- `.claude/skills/potato-idea/SKILL.md`: step 8 ends with `Next: /potato specs/<first open folder>` or `Next: /potato-flow`. It changes to point at the architect first.
- `.claude/skills/potato-plan/SKILL.md`: steps 2 (read) and 4 (draft) change to follow an approved `specs/architecture.md` and log departures.
- `.claude/skills/potato-idea/template.md` and `potato-research/SKILL.md`: patterns to follow (status line, Decisions lines, research with sources, `decided by agent at level L`).
- `README.md`: "Under the hood" flow table, "Files" block. `.claude/CLAUDE.md`: Layout list and flow line.
- Checks (from CLAUDE.md): `python3 -m py_compile .claude/skills/*/scripts/*.py`, `node --check .claude/workflows/*.js`. No test suite in the repo: unit tests go in `$S`, a scratch directory outside the repo (`S=$(mktemp -d)`).

## Approach

A new skill, `potato-architect`, writes `specs/architecture.md` from a template. It has two modes, chosen like potato-idea chooses epic mode: the repo has source files (`git ls-files` lists code) → **record mode** (R8: the current architecture from the code, CLAUDE.md and the roadmap, no comparison); else **design mode** (R1-R7: 2-3 options in one scored table, then the chosen one in detail). No code and no `specs/roadmap.md` → reply `No roadmap or code yet. Run /potato <idea> first.` and stop.

**File format** (`specs/architecture.md`):

- `# Architecture: <product>` and `Status: Draft · Created: <date>` (`· Approved: <date>` when approved).
- `## Options` (design mode only; record mode writes `None. Recorded from the existing code.`): a table `| Option | Stack | Components | Data model | Hosting | Ease ×2 | Cost ×2 | Local env | Total |`, scores 1-5, Total = sum with Ease and Cost counted twice (max 45) (R2, R3). Under it, one line per option and the cited sources for each hosting and cost claim (R6). One realistic option: show it alone and say why there are no alternatives.
- `## Choice`: the chosen option and its reasons; when it is not the highest total, one line why (R4). Tie: higher Ease, then lower cost.
- `## Stack`, `## Components`, `## Data model`, `## Hosting` (host and estimated monthly cost for a small user base, with a source link; record mode may say `unknown`) (R5, R6).
- `## Local environment`: one tool (for example Docker Compose or .NET Aspire) and the one command that starts the app and its services (R10).
- `## Decisions`: one line per decision, `(decided by agent at level L)` where the agent picked (R9, R13).

**Skill steps** (at most 60 lines, SC4): 1 level and mode; 2 read CLAUDE.md, `specs/roadmap.md` (its stack and hosting decisions are fixed inputs, R7), the code in record mode, an existing `specs/architecture.md` (update mode, R14); 3 research hosting and cost on the web with sources, following potato-research step 4 Web; 4 one `AskUserQuestion` round (max 4, recommended first) for facts nothing settles, level 3-4 picks the recommended option or writes `unknown` and logs it (R9); 5 write from the template; existing file: change only what differs and set `Status: Draft`; nothing differs: say it is up to date, keep it approved and stop (R14); 6 approve: level 1-3 one `AskUserQuestion` `Approve` / `Changes` (R12), level 4 approve and log `Architecture approved by agent at level 4` (R13); 7 reply `Approved: specs/architecture.md. Next: /potato` (R18). Rules: never deploy, create cloud resources or call a hosting provider's API or CLI (R11); `allowed-tools` has no general Bash, only `Bash(python3 *)`, `Bash(git *)`, `Bash(ls *)`.

**Router (R16)**: `spectool.py next` with no folder prints, before the folder lines, `specs/architecture.md  architecture:<status>  /potato-architect` when `specs/roadmap.md` exists and `specs/architecture.md` is missing (`-`) or not `Approved`. The router's step 4 "None" puts this line first as `(Recommended)`, ahead of the build mode offer. potato-idea step 8 ends with `Next: /potato-architect` when the architecture is missing or not approved. `next FOLDER` is unchanged, so running one feature by number never detours.

**Plans (R15)**: potato-plan step 2 also reads `specs/architecture.md` when it says `Status: Approved`; step 4 Context names its local environment and data model, and every step that departs from it gets a Decision log line with the reason. The plan never edits `specs/architecture.md`. No file: the plan works as before.

Why this design: the route goes through the existing `next` output, so the router and the board need no new parser; the skill is plain Markdown in and out like every other potato step; no score checker is added because the spec does not ask for one and the totals are checked in the sample runs.

## Steps

- [x] **S1**: `spectool.py`: in `next_cmd` with no target, when `specs/roadmap.md` exists and `status(specs/architecture.md)` is not `Approved`, print `specs/architecture.md  architecture:<status>  /potato-architect` first and count it as open (so `nothing open` is not printed). Update the module docstring for `next`. Unit tests `$S/test_arch_next.py` (run spectool with `--root` on temp dirs): roadmap and no architecture file → first line ends with `/potato-architect` and shows `architecture:-`; `Status: Draft` file → line shown; `Status: Approved` file → no line; no roadmap → no line; `next 001` with a folder → unchanged. · covers R16 · check: `python3 -m py_compile .claude/skills/*/scripts/*.py && python3 -m unittest discover -s "$S" -p "test_arch_next.py" -v`
- [x] **S2**: Write `.claude/skills/potato-architect/template.md` with the sections and the scored table from Approach, an HTML comment per section saying what goes there (scores 1-5, Ease and Cost ×2, total max 45, tie rule, a source per hosting and cost claim, monthly cost for a small user base, one local start command, record mode writes `None. Recorded from the existing code.` under Options and `unknown` for facts it cannot find). · covers R1, R2, R3, R4, R5, R6, R8, R10 · check: `grep -c "^## " .claude/skills/potato-architect/template.md` → 8 (Options, Choice, Stack, Components, Data model, Hosting, Local environment, Decisions)
- [x] **S3**: Write `.claude/skills/potato-architect/SKILL.md` from the Approach skill steps and rules. Frontmatter: `name: potato-architect`; description with trigger words (architecture, design the system, tech stack, hosting, cost, local environment, Docker Compose, Aspire) and when to use it (after potato-idea, or by hand); `argument-hint: [level N]`; `allowed-tools: Bash(python3 *), Bash(git *), Bash(ls *), Read, Write, Edit, Glob, Grep, WebSearch, WebFetch, AskUserQuestion, Agent`. Short imperative style like `.claude/skills/potato-idea/SKILL.md`. · covers R1, R2, R3, R4, R5, R6, R7, R8, R9, R10, R11, R12, R13, R14, R17, R18 · check: `test $(wc -l < .claude/skills/potato-architect/SKILL.md) -le 60 && grep -q "^name: potato-architect" .claude/skills/potato-architect/SKILL.md`
- [x] **S4**: `potato-plan/SKILL.md`: step 2 adds "`specs/architecture.md` if it says `Status: Approved`"; step 4 Context adds "the architecture's local environment and data model when the file exists"; a Rule: "Follow an approved `specs/architecture.md`; log every step that departs from it in the Decision log with the reason; never edit that file." Keep the skill at most 60 lines. · covers R15 · check: `grep -n "architecture.md" .claude/skills/potato-plan/SKILL.md` shows the read step and the rule
- [x] **S5**: Router `.claude/skills/potato/SKILL.md` step 4 "None": when the first line of `T next` ends with `/potato-architect`, offer it as `(Recommended)` before the build mode offer. potato-idea step 8: when `T next` lists `/potato-architect`, end with `Next: /potato-architect` instead. · covers R16, R17 · check: `grep -n "potato-architect" .claude/skills/potato/SKILL.md .claude/skills/potato-idea/SKILL.md`
- [x] **S6**: README: add `/potato-architect` to the "Under the hood" table right after `/potato-idea` (renumber the rows; output `specs/architecture.md`), mention in "From an idea" that the architect runs after the roadmap, add `architecture.md` to the "Files" block. `.claude/CLAUDE.md` Layout: add `specs/architecture.md` (written by potato-architect, read by potato-plan) and put `architect` after `idea` in the flow line. · covers R17 · check: `grep -n "potato-architect\|architecture.md" README.md .claude/CLAUDE.md`
- [x] **S7**: Sample run, design mode (SC1): in `$S/sample-new` (`git init`, no code), write a short approved `specs/roadmap.md` for "a small web app to track book loans between friends" (from `.claude/skills/potato-idea/template.md`, one feature row and its folder). Run `claude -p "/potato-architect level 4"` there with the skills copied or symlinked into `$S/sample-new/.claude/skills/`. If `claude -p` cannot run the skill, record that under Surprises and ask an `Agent` to follow `.claude/skills/potato-architect/SKILL.md` at level 4 in that directory. · covers R1, R2, R3, R4, R5, R6, R10, R13, R18, SC1 · check: `$S/sample-new/specs/architecture.md` has `Status: Approved`, 2-3 table rows with all 7 scores, each Total equal to the sum with Ease and Cost doubled (recompute with a short `python3 -c` over the table), a monthly cost with a link, and one start command under Local environment
- [x] **S8**: Sample run, record mode (SC2): copy this repo to `$S/sample-potato` (`git clone` of the working tree), run the skill there at level 3 the same way as S7, with the instruction to stop at the approval question. Do not write `specs/architecture.md` in this repo (approval at level 3 needs the user). · covers R8, R9, R12, SC2 · check: `$S/sample-potato/specs/architecture.md` exists, says `None. Recorded from the existing code.` under Options, names Python 3 stdlib and Markdown files, and every unknown fact is logged under Decisions as decided by agent at level 3; the run asked nothing but the approval
- [x] **S9**: Sample plan (SC3, R15): in `$S/sample-new` from S7, run `T new "List loans"` with a short approved spec (one requirement), then run potato-plan at level 4 the same way as S7. · covers R15, SC3 · check: the plan's Context names the architecture's local environment and data model, or its Decision log names a departure with a reason
- [x] **S10** (review F1): Sample run of update mode (R14) in a scratch copy of `$S/sample-new`: (a) rerun `/potato-architect level 4` with no change and check the reply says `specs/architecture.md is up to date.` and the file stays `Status: Approved`; (b) add a roadmap decision that changes the design (for example "Database: Postgres"), rerun, and check the file changed only where it differs, went through `Status: Draft` and ends approved again with the decision logged. · covers R14 · check: diff of the file before and after each run, plus the run logs
- [x] **S11** (review F2): Sample run with fixed roadmap decisions (R7): in a fresh scratch copy of the S7 setup, add `Stack: Python with Django` and `Hosting: Fly.io` under the roadmap's Decisions, run `/potato-architect level 3` up to the approval question. · covers R7 · check: every option in the table uses Django and Fly.io, and the run asked nothing about stack or hosting before approval
- [x] **S12** (review F3): `spectool.py next_cmd`: show the architecture line only when `status(specs/roadmap.md)` is `Approved` (potato-idea has finished); add a unit test to `$S/test_arch_next.py` for a `Status: Draft` roadmap → no architecture line. · covers R16 · check: `python3 -m py_compile .claude/skills/*/scripts/*.py && python3 -m unittest discover -s "$S" -p "test_arch_next.py" -v`

## Validation

- `python3 -m py_compile .claude/skills/*/scripts/*.py && node --check .claude/workflows/*.js` → no output, exit 0.
- `python3 -m unittest discover -s "$S" -p "test_arch_next.py" -v` → all pass.
- `python3 .claude/skills/potato-spec/scripts/spectool.py next` in this repo → first line `specs/architecture.md  architecture:-  /potato-architect` (this repo has an approved roadmap and no architecture file).
- `python3 .claude/skills/potato-spec/scripts/spectool.py roadmap --check` → `OK: roadmap valid (14 features)` (unchanged).
- `wc -l .claude/skills/potato-architect/SKILL.md` → 60 or fewer (SC4).
- S7 output: 2-3 scored options, totals correct, cost cited, one start command (SC1). S8 output: record mode, no table, no question at level 3 besides approval (SC2). S9 output: the plan follows the architecture or logs the departure (SC3).
- `grep -rn "deploy\|cloud resources" .claude/skills/potato-architect/SKILL.md` → the never-deploy rule (R11); `allowed-tools` has no bare `Bash`.

## Progress

- 2026-12-05 17:40 S1: done, py_compile and test_arch_next.py (5 tests) passed
- 2026-12-05 17:43 S2: done, template has 8 `## ` sections
- 2026-12-05 17:45 S3: done, SKILL.md 34 lines, name check passed
- 2026-12-05 17:46 S4: done, grep shows the read step (line 17) and the rule (line 36); skill 40 lines
- 2026-12-05 17:47 S5: done, grep shows potato-architect in the router and potato-idea
- 2026-12-05 17:49 S6: done, grep shows README table row, Files block and CLAUDE.md Layout
- 2026-12-05 18:05 S7: done, `claude -p "/potato-architect level 4"` in `$S/sample-new` wrote an approved file: 3 options, all 7 scores, totals 39/36/31 recomputed equal, cost about $0/month with Cloudflare pricing links, start `npm run dev` (Wrangler)
- 2026-12-05 18:05 S8: done, level 3 run in `$S/sample-potato`: record mode, `None. Recorded from the existing code.`, Python 3 stdlib and Markdown named, public repo host `unknown` logged as decided by agent at level 3, no question asked before approval, file left Draft at the approval stop
- 2026-12-05 18:12 S9: done, `claude -p "/potato-plan specs/002-list-loans level 4"` in `$S/sample-new`: Context names Wrangler / `npm run dev` and the D1 data model; Decision log says `Departures from specs/architecture.md: none.`
- 2026-12-05 18:30 S12: done, py_compile and test_arch_next.py (6 tests, new Draft roadmap test) passed
- 2026-12-05 18:50 S11: done, `$S/sample-fixed` (roadmap fixes Django and Fly.io), level 3 run to the approval stop: all 3 options use Django on Fly.io (totals 43/39/36 recomputed equal), no question asked before approval, 4 open facts logged as decided by agent at level 3
- 2026-12-05 19:05 S10: done, (a) `$S/sample-update` rerun with no change: file byte-identical, still `Status: Approved`, reply `specs/architecture.md is up to date. Next: /potato`; (b) `$S/sample-update2` with `Database: Postgres` added to the roadmap: diff changes only the database-related lines (options, choice, stack, components, hosting, local environment, decisions), unchanged sections kept, Status went Draft then Approved, `Database: Postgres, replacing D1 (roadmap now fixes Postgres)` and `Architecture approved by agent at level 4` under Decisions

## Decision log

- Router hook: an architecture line in `spectool.py next` (no folder) plus potato-idea's last line, not a new router branch (decided by agent at level 3: reuses the existing `next` output the router already reads; `next FOLDER` and build mode stay unchanged as the spec asks) · 2026-12-05
- Mode detection: the same "repo has source files" test potato-idea uses for epic mode (decided by agent at level 3: one rule across skills, no new flag) · 2026-12-05
- No score checker in `spectool.py` (decided by agent at level 3: the spec does not ask for one; S7 recomputes the totals once) · 2026-12-05
- SC2 is proved in a scratch copy of this repo, not by writing this repo's `specs/architecture.md` (decided by agent at level 3: at level 3 the architecture needs the user's approval, and build mode has no user; the router will offer `/potato-architect` to the user afterwards) · 2026-12-05
- Plan approved by agent at level 3 · 2026-12-05
- SKILL.md step 5 up-to-date reply made exact: `specs/architecture.md is up to date. Next: /potato` as the only line (decided by agent at level 3: the first S10a run kept the file approved and unchanged but paraphrased the reply in several lines; the exact line also follows the one-line reply convention) · 2026-12-05

## Surprises

- `claude -p` runs the skills in a scratch repo, so no `Agent` fallback was needed for S7-S9. It prints a warning that the copied `.claude/settings.json` allow rule is ignored in an untrusted folder; the runs used `--allowedTools` instead. · 2026-12-05
- In the S9 sample the walking skeleton (feature 1) had no plan or code, so the sample plan set up the Worker project itself. Not a problem for this feature; it only shows the plan reads the architecture. · 2026-12-05
- The README note "`/potato-flow` replaces steps 5 and 6" had to change to steps 7 and 8 after the table was renumbered. · 2026-12-05
- S10b: after the architecture moved from D1 to Postgres, the sample `specs/002-list-loans/plan.md` still names D1. Expected: plans follow the architecture when written and the architect never edits them; a stale plan needs a replan. Noted only, out of scope. · 2026-12-05

## Outcome

Delivered: the `potato-architect` skill (`.claude/skills/potato-architect/SKILL.md`, 34 lines, and `template.md`), an architecture line in `spectool.py next`, router and potato-idea pointing at the architect, potato-plan following an approved `specs/architecture.md`, and README and CLAUDE.md updates. Unit tests: `$S/test_arch_next.py` (6 tests, scratch dir outside the repo). Review findings F1-F3 fixed in S10-S12.

| Requirement | Evidence | Result |
|---|---|---|
| R1 | S7: 3 options in one table; SKILL.md step 5 | Pass |
| R2 | S7: 7 criteria scored 1-5 per option; template header | Pass |
| R3 | S7: totals recomputed with Ease and Cost ×2 equal 39/36/31 | Pass |
| R4 | S7: Choice names A (highest total) with reasons; tie rule in SKILL.md and template | Pass |
| R5 | S7: Stack, Components, Data model, Hosting (~$0/month), Local environment sections | Pass |
| R6 | S7: source links on every host and cost line, prices dated 2026-12-05 | Pass |
| R7 | S11: roadmap fixes Django and Fly.io; all 3 options use both, no question before approval; SKILL.md step 2 | Pass |
| R8 | S8: record mode, no table, current facts from the code | Pass |
| R9 | S8: host `unknown` logged as decided by agent at level 3, no question asked | Pass |
| R10 | S7: Wrangler and `npm run dev`; S8: `claude` | Pass |
| R11 | SKILL.md rule "Never deploy, create cloud resources, or call a hosting provider's API or CLI"; allowed-tools has no bare Bash | Pass |
| R12 | S8: run stopped at the `Approve` / `Changes` question at level 3 | Pass |
| R13 | S7: `Architecture approved by agent at level 4` under Decisions, `Status: Approved` | Pass |
| R14 | S10a: no change, file identical, stays Approved, reply `specs/architecture.md is up to date. Next: /potato`; S10b: Postgres decision, only differing lines changed, Draft then Approved, decision logged | Pass |
| R15 | S9: plan Context names Wrangler / `npm run dev` and D1 model, logs departures (none); potato-plan SKILL.md lines 17, 36 | Pass |
| R16 | test_arch_next.py 6/6 (Draft roadmap shows no architecture line, S12); `spectool.py next` in this repo prints `specs/architecture.md  architecture:-  /potato-architect` first; router step 4 and potato-idea step 8 | Pass |
| R17 | skill `potato-architect` exists and runs by hand (S7, S8); README table row 3 | Pass |
| R18 | S7 reply: `Approved: specs/architecture.md. Next: /potato` | Pass |
| SC1 | S7 output (3 options, 7 scores, cited cost, one start command) | Pass |
| SC2 | S8 output (record mode, no table, no question at level 3 besides approval) | Pass |
| SC3 | S9 plan mentions local environment and data model | Pass |
| SC4 | SKILL.md 34 lines plus template; S7 file 691 words (under 3 minutes) | Pass |

Validation (rerun after S10-S12): `py_compile` and `node --check` exit 0; test_arch_next.py 6 tests OK; `spectool.py next` first line `specs/architecture.md  architecture:-  /potato-architect`; `roadmap --check` prints `OK: roadmap valid (14 features)`; SKILL.md 34 lines; never-deploy rule present, no bare `Bash` in allowed-tools.

Left: this repo has no `specs/architecture.md`; at level 3 it needs the user's approval, so `/potato` will offer `/potato-architect` next. R7 and R14 now have sample runs (S11, S10).

Ship: CLAUDE.md line on testing skills with `claude -p` added (decided by agent at level 3: recommended option, a future session would otherwise hit the ignored allow rules). Committed on the current branch feat/potato-v2, not the default branch, so no build/008-architect branch was created (decided by agent at level 3).

## Review

Date: 2026-12-05 · Verdict: Pass

No findings.

Second round. Reran in this session: `py_compile` and `node --check` exit 0; `test_arch_next.py` 6 tests OK (including `test_draft_roadmap`); `spectool.py next` first line `specs/architecture.md  architecture:-  /potato-architect`; `roadmap --check` prints `OK: roadmap valid (14 features)`; SKILL.md 34 lines; never-deploy rule present, no bare `Bash` in allowed-tools. Earlier findings checked: F1 (R14) `$S/sample-update/specs/architecture.md` is byte-identical to the S7 file, still `Status: Approved`, log ends `specs/architecture.md is up to date. Next: /potato`; `$S/sample-update2` diff touches only database-related lines, logs `Database: Postgres, replacing D1` and `Architecture approved by agent at level 4`, totals 40/38/34 recomputed correct. F2 (R7) `$S/sample-fixed` roadmap fixes Django and Fly.io; all 3 options use both, totals 43/39/36 recomputed correct, log says no questions before approval. F3 (R16) `next_cmd` now requires `status(specs/roadmap.md) == "Approved"`. No rule violations in changed lines.

## Evaluation

Date: 2026-12-05 · Result: Pass · Started with: `claude -p "<skill> <args>" --allowedTools ...` in scratch repos (potato has no app or start command; the skills run through the Claude Code CLI)

| # | Scenario | How | Result | Evidence |
|---|---|---|---|---|
| E1 | US1: Given a new app with an approved roadmap, when the architect runs, then `specs/architecture.md` has 2-3 options scored on 7 criteria and names the choice with reasons | CLI `claude -p "/potato-architect level 4"` in a scratch book-loans repo, no browser | Pass | 3 options, all 7 scores; totals 40/39/32 recomputed equal with Ease and Cost ×2; Choice "A: Cloudflare Workers + D1. Highest total: zero cost..."; start `npm run dev`; reply `Approved: specs/architecture.md. Next: /potato` |
| E2 | US1: Given an option, when it is scored, then its hosting and cost claims cite a source | Same run as E1, read the file | Pass | 8 sources "read 2026-12-05" (Cloudflare Workers/D1 pricing, Fly.io pricing and volumes, Supabase pausing, Resend); Hosting cost line "about 0 USD per month" with links |
| E3 | US1: Given stack or hosting in the roadmap, when options are drafted, then every option keeps them and nothing is asked about them | CLI, level 3, roadmap fixes `Stack: Python with Django` and `Hosting: Fly.io` | Pass | All 3 options Django on Fly.io (totals 43/38/36 recomputed equal); only question listed was the approval |
| E4 | US2: Given a repo with code and no architecture file, when the architect runs, then it records the current architecture without a table | CLI, level 3, scratch copy of this repo | Pass | Options `None. Recorded from the existing code.`, Choice `Current architecture.`; Python 3 stdlib scripts, Markdown state, board on 127.0.0.1:8765; Status Draft |
| E5 | US2: Given a fact the code and CLAUDE.md don't show, when drafted at level 3, then it is marked unknown and logged | CLI, level 3, scratch Flask + SQLite repo with no deploy config | Pass | `Host: unknown`, `Cost: unknown`; Decisions `Hosting: unknown (...) (decided by agent at level 3)`; no question asked besides approval |
| E6 | US3: Given an approved architecture, when potato-plan runs, then the plan follows it and logs departures | CLI `claude -p "/potato-plan specs/002-list-loans level 4"` in the E1 repo | Pass | Plan Context: "The stack comes from `specs/architecture.md` (Approved)", D1 binding, `npm run dev`; Decision log: lender taken from `books.owner_id` "because the architecture's `loans` table has no lender column" |
| E7 | US3: Given no architecture file, when potato-plan runs, then it works as today | CLI, level 4, scratch repo without the file | Pass | Plan written and `Status: Approved`; Decision log picks the stack "no `specs/architecture.md` exists to follow" |
| E8 | US4: Given potato-idea has finished and the architecture is missing, when the router picks the next step, then it is the architect | `spectool.py next` on scratch roots, and `claude -p "/potato"` at level 4 with an approved roadmap | Pass | `next` first line `specs/architecture.md  architecture:-  /potato-architect` (also `architecture:Draft`); no line when Approved or roadmap Draft; this repo prints the line first; router ran the architect (not `/potato-flow`), file `Status: Approved` |
| E9 | US4: Given an approved architecture and an epic that changes it, when the architect runs, then it updates the file, sets Draft and asks for approval again | CLI, level 3 and level 4, roadmap gains `Database: Postgres` | Pass | Level 3: `Status: Draft`, stopped at "Approve the updated architecture?"; Data model section unchanged except "All tables in Postgres"; level 4: updated, tie 40/40 broken on lower cost, approved again |
| E10 | US5: Given level 1-3, when the file is complete, then I am asked to approve or request changes | CLI, level 3 runs (E3, E4, E5, E9) | Pass | Each stopped at `Approve` / `Changes` with the file left `Status: Draft` |
| E11 | US5: Given level 4, when the file is complete, then the agent approves it and logs it | CLI, level 4 (E1) | Pass | `Status: Approved · Created: 2026-12-05 · Approved: 2026-12-05`; Decisions `Architecture approved by agent at level 4` |
