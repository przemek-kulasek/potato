# Plan: Idea to roadmap

Status: Approved · Spec: spec.md (approved 2026-12-05) · Created: 2026-12-05 · Approved: 2026-12-05

## Context

Built after spec 004, so these exist when this plan runs:

- `.claude/skills/potato-spec/scripts/spectool.py`: `new`, `find`, `check`, `state`, `level [N]`, `next [FOLDER]` (spec 004). `next` sends an empty folder or one with only `research.md` to the spec step.
- `.claude/skills/potato/SKILL.md`: the router (spec 004). For an app idea or an epic it says potato-idea does not exist yet; this plan wires it in.
- `.claude/skills/potato-spec/SKILL.md` step 2 reads everything in the folder, so a brief file there is used without changes.
- `.claude/skills/potato-research/SKILL.md`: research steps 3-5, reused for stack questions.
- `.claude/skills/potato-context/SKILL.md`: writes CLAUDE.md (the walking skeleton feature asks for it).
- `specs/roadmap.md`: the roadmap for potato v2, written by hand on 2026-12-05. Its format is the one this plan makes official.
- `README.md`: flow tables.
- Checks: `python3 -m py_compile .claude/skills/*/scripts/*.py`. Unit tests in `$S` = a scratch directory outside the repo (`mktemp -d`).

## Approach

A new skill, `potato-idea`, with a roadmap template, plus a `roadmap` command in `spectool.py` that both checks the format and gives specs 006 and 007 a parsed view.

**Roadmap file** `specs/roadmap.md` (template `.claude/skills/potato-idea/template.md`): `# Roadmap: <product>`, a `Status: Draft | Approved · Created: ... · Approved: ...` line, `## Product` (2-5 sentences: problem, users, outcome), `## Decisions` (one line per answered question, including stack, data, auth, hosting and quality bar, with `(decided by agent)` where the agent picked), `## Features` (table `| # | Feature | Folder | Needs |`, in build order, `Needs` = comma-separated feature numbers or `-`), and `## Out of scope`.

**Feature brief** `specs/NNN-slug/brief.md`: the feature's one-paragraph goal and every interview answer that concerns it, as `question: answer` lines. potato-spec reads it in step 2 like research.md. `spectool next` treats a folder with only `brief.md` and/or `research.md` as "spec next".

**`spectool.py roadmap [--check]`**: prints JSON `{status, product, features: [{n, title, folder, needs, state}]}`, where `state` is the folder's status from the same logic `find` uses (`backlog` when the folder has no approved spec, else spec/plan/review/done). With `--check`, it prints problems instead (missing Status, section or table, a folder that doesn't exist, a `Needs` number not in the table, a cycle) and exits 0 when there are none.

**Skill steps** (`potato-idea`, at most 60 lines):
1. Read the level (`T level`, or `--level N` from the prompt). Existing code → read CLAUDE.md and the code first (epic mode). Existing `specs/roadmap.md` → append mode.
2. Interview in rounds of up to 4 `AskUserQuestion` questions, recommended option first, until the coverage list is answered: problem and users, core features, non-goals, platform, stack, data, auth, hosting, quality bar (R1, R2). In epic mode, skip what the code and CLAUDE.md answer. No stack preference → follow potato-research steps 3-5 (web, official sources), write `specs/research-stack.md` with the findings, and recommend one option with reasons (R3).
3. Draft the feature list: each feature fits one spec and plan (R6). New project → feature 1 is the walking skeleton: project setup, test runner, one command to start the app, CLAUDE.md through potato-context, and one end-to-end check (R7). More than 15 features → ask to cut scope or split milestones.
4. Level 3 or 4: for each feature, ask the questions its spec would need (behaviour, edge cases, success criteria), in the same rounds (R4).
5. Write the roadmap from the template. Create one folder per new feature with `T new` and write its `brief.md` (R5, R8). Append mode keeps existing rows and numbers (R11). Run `T roadmap --check` until it is clean.
6. Level 1-3: show the feature list and ask `Approve` / `Changes` (R9). Level 4: approve and log `approved by agent at level 4` under Decisions (R10). Set the Status line.
7. Reply in one line: path, feature count, and `Next: /potato specs/<first folder>` (levels 1-2) or `Next: /potato-flow` for the build (levels 3-4, spec 006) (R12).

The router's app or epic branch runs potato-idea.

## Steps

- [x] **S1**: `spectool.py`: add `roadmap [--check]` as in Approach, and make `next` treat `brief.md` like `research.md`. Docstring usage. Unit tests `$S/test_roadmap.py`: valid roadmap → JSON with features and states; missing Status, missing table, unknown folder, unknown Needs number, cycle → each reported; `next` on a folder with only `brief.md` → spec. · covers R5, R8, R11 · check: `python3 -m py_compile .claude/skills/*/scripts/*.py && python3 -m unittest discover -s "$S" -p "test_roadmap.py" -v`
- [x] **S2**: Write `.claude/skills/potato-idea/template.md` (roadmap) with the sections from Approach and a brief.md example in an HTML comment. Run `T roadmap --check` on `specs/roadmap.md` of this repo and fix that file if it breaks the format. · covers R5 · check: `python3 .claude/skills/potato-spec/scripts/spectool.py roadmap --check`
- [x] **S3**: Write `.claude/skills/potato-idea/SKILL.md` from the Approach steps: frontmatter `name: potato-idea`, description with trigger words (new app, idea, product, epic, roadmap, break down, WBS), `argument-hint: <idea or epic> [--level N]`, `allowed-tools: Bash(python3 *), Bash(git *), Bash(ls *), Read, Write, Edit, Glob, Grep, WebSearch, WebFetch, AskUserQuestion, Agent, Skill`. At most 60 lines. · covers R1, R2, R3, R4, R6, R7, R9, R10, R11, R12 · check: `test $(wc -l < .claude/skills/potato-idea/SKILL.md) -le 60`
- [x] **S4**: Router: point the app or epic branch of `.claude/skills/potato/SKILL.md` at potato-idea. README: add potato-idea to the flow table (first row after context) and a short "From an idea" example. CLAUDE.md Layout: mention `specs/roadmap.md` and `brief.md`. · covers R12 · check: `grep -n "potato-idea" .claude/skills/potato/SKILL.md README.md`
- [x] **S5**: Sample run in `$S/sample` (`git init`, empty): `claude -p "/potato-idea --level 4 A command-line word counter for text files. Answers: Python 3 stdlib only, CLI, no data store, no auth, runs locally, quality bar: unit tests for every feature. Decide anything else for me."`. If `claude -p` can't run the skill or stops for questions, record that under Surprises and instead ask an `Agent` to follow the skill with those answers in `$S/sample`. · covers SC1, SC2 · check: in `$S/sample`, `python3 <repo>/.claude/skills/potato-spec/scripts/spectool.py roadmap --check` exits 0, the roadmap has 2 to 15 features, feature 1 is the walking skeleton, every feature folder has `brief.md`

## Validation

- `python3 -m unittest discover -s "$S" -p "test_roadmap.py" -v` → all pass.
- `python3 .claude/skills/potato-spec/scripts/spectool.py roadmap --check` on this repo → exit 0.
- `python3 .claude/skills/potato-spec/scripts/spectool.py roadmap` on this repo → JSON with features 1-6 and their states.
- S5 sample: roadmap check clean, 2-15 features, walking skeleton first, a brief per feature (SC1). The part of SC1 about specs needing no new questions is proved by spec 006's end-to-end run.
- `wc -l .claude/skills/potato-idea/SKILL.md` → 60 or fewer (SC3).

## Progress

- 2026-12-05 12:40 S1: done, py_compile and test_roadmap.py (8 tests) passed
- 2026-12-05 12:45 S2: done, `spectool.py roadmap --check` passed (OK, 6 features) after adding `## Out of scope` to specs/roadmap.md
- 2026-12-05 12:48 S3: done, SKILL.md is 32 lines (check `-le 60` passed)
- 2026-12-05 12:50 S4: done, grep finds potato-idea in the router and README
- 2026-12-05 12:58 S5: done, `claude -p` sample run in a scratch repo: roadmap check OK, 7 features, feature 1 walking skeleton, brief.md in all 7 folders

## Decision log

- Plan approved by the agent at level 3 (user's choice for the v2 build, 2026-12-05) · 2026-12-05
- Per-feature answers go in `brief.md` in the feature folder, so potato-spec picks them up without changes · 2026-12-05
- Roadmap parsing lives in `spectool.py roadmap`, so the build workflow (006) and the board (007) read one tested format · 2026-12-05
- Stack research goes to `specs/research-stack.md`: it belongs to the product, not to one feature · 2026-12-05
- Ran at level 2 (`spectool.py level`) inside the potato-flow workflow with no user present: no question came up, so nothing was asked (decided by agent) · 2026-12-05
- `roadmap` feature `state` values: `backlog` (no folder or no approved spec), `plan`, `implement`, `review`, `ship`, `done`. The plan named spec/plan/review/done only; these follow the same rules as `next`, so 006 can map them to steps and 007 to columns (decided by agent) · 2026-12-05
- `roadmap` JSON also carries `summary` (the Product section): spec 007 R2 shows it, so the board need not parse the file again (decided by agent) · 2026-12-05
- `roadmap --check` also reports duplicate feature numbers and the four missing sections (Product, Decisions, Features, Out of scope); exit 1 on problems (decided by agent) · 2026-12-05
- potato-idea follows potato-research steps 4-5, not 3-5: step 3 picks or creates a feature folder, while stack research goes to `specs/research-stack.md` (decided by agent) · 2026-12-05
- specs/roadmap.md of this repo got `## Out of scope` with the one item spec 005 names, so it passes the official format (decided by agent) · 2026-12-05
- The router's "potato-idea missing" fallback line was removed, since the skill now exists (decided by agent) · 2026-12-05
- Skill adds a rule for changes after approval (roadmap back to Draft, affected rows marked `(changed)`), from the spec's edge cases (decided by agent) · 2026-12-05

## Surprises

- `spectool.py next` already sent a folder with only `brief.md` to `/potato-spec` (any folder without an approved spec goes there), so S1 needed no code change for it; a unit test now covers it.
- `claude -p --allowedTools A B "prompt"` reads the prompt as a tool. Use one comma-separated value and `--` before the prompt. The sample run then worked headless with no questions.
- The sample needs `.claude/skills` copied into the scratch repo, since skills are project-level.

## Outcome

Delivered: `potato-idea` skill (`.claude/skills/potato-idea/SKILL.md`, 32 lines) with a roadmap template that holds a `brief.md` example; `spectool.py roadmap [--check]`; router, README and CLAUDE.md wired to it; this repo's `specs/roadmap.md` passes the check.

`$S` = a scratch directory outside the repo; `test_roadmap.py` holds 8 tests.

| requirement | evidence | result |
|---|---|---|
| R1 | SKILL.md step 2 (rounds of at most 4, recommended first, until each topic is answered) | pass (text) |
| R2 | SKILL.md step 2 lists all 9 topics; sample roadmap Decisions cover all 9 | pass |
| R3 | SKILL.md step 3 (research to `specs/research-stack.md`, recommend with sources); sample logged "Stack research: skipped, stack fixed by the user" | pass (text; research path not run) |
| R4 | SKILL.md step 5; sample briefs hold behaviour, edge case and success answers (for example `specs/001-walking-skeleton/brief.md` "Success: ...") | pass |
| R5 | `test_valid_json_and_states`; sample `roadmap --check` → OK, 7 features with Product, Decisions, Features with Folder and Needs | pass |
| R6 | SKILL.md step 4; sample features are single capabilities (counts, totals, stdin, frequency, JSON, errors) | pass |
| R7 | SKILL.md step 4; sample feature 1 "Walking skeleton" brief names setup, unittest, `python3 -m wordcount`, CLAUDE.md, subprocess end-to-end test | pass |
| R8 | SKILL.md step 6; sample: brief.md in all 7 folders; `test_next_with_only_brief` → `/potato-spec` | pass |
| R9 | SKILL.md step 7 (`Approve` / `Changes` at level 1-3) | pass (text; not run interactively) |
| R10 | Sample at level 4: Status Approved, Decisions line "Roadmap approved by agent at level 4" | pass |
| R11 | SKILL.md step 6 and Rules (keep rows, numbers, folders; never touch Approved or Done features); `roadmap --check` reports duplicate numbers | pass (text; append run not done) |
| R12 | SKILL.md step 8; sample reply ended "Next: `/potato-flow` to build the roadmap" | pass |
| SC1 | Sample CLI idea: 7 features (2-15), feature 1 walking skeleton, check clean, brief per folder. The "no new questions in spec" part is proved by spec 006's end-to-end run | pass (partial by design) |
| SC2 | Sample roadmap is 366 words, under 2 minutes at 200 words per minute | pass |
| SC3 | `wc -l` SKILL.md → 32 (limit 60) | pass |

Validation: py_compile OK; `unittest test_roadmap.py` 8/8 OK; `roadmap --check` on this repo exit 0; `roadmap` JSON lists features 1-6 (1-3 done, 4-6 implement); `node --check` workflows OK.

Left: R9 and R11 are checked by reading the skill, not by a run (needs an interactive session or an append-mode sample). Spec 006 replaces the level 3-4 `Next: /potato-flow` line with its build mode.

## Review

Date: 2026-12-05 · Verdict: Pass

Rerun in this session: `py_compile` OK; `node --check` workflows OK; `unittest test_roadmap.py` 8/8 OK; `roadmap --check` on this repo → `OK: roadmap valid (6 features)`, exit 0; `roadmap` JSON lists features 1-6 with states (1-3 done, 4 review, 5-6 implement); `wc -l` SKILL.md → 32; S5 sample: `roadmap --check` → `OK: roadmap valid (7 features)`, feature 1 Walking skeleton, `brief.md` in all 7 folders, roadmap 366 words, Decisions cover all 9 topics and log the level 4 approval.

| # | Severity | Where | Req | Finding |
|---|---|---|---|---|
| F1 | low | `.claude/skills/potato-idea/SKILL.md:21` | R11 | Append mode is proved only by reading the skill: no sample run appends to an existing roadmap and checks that rows, numbers and folders stay. Same for R3 (stack research path) and R9 (interactive approval). Worth one append-mode sample run. |
| F2 | low | `.claude/skills/potato-spec/scripts/spectool.py:363` | - | `rules/clean-code.md`: "Replace a boolean flag argument that switches behaviour with two functions". `roadmap(root, check_only)` switches between check output and JSON output on the flag. fixed: split into roadmap_check and roadmap_json |
| F3 | low | `.claude/skills/potato-spec/scripts/spectool.py:282` | - | `rules/python.md`: "Add type hints to every public function signature". `roadmap_state`, `parse_roadmap` and `roadmap` have none (the rest of the file has none either). |
| F4 | low | `.claude/skills/potato-spec/scripts/spectool.py:300` | - | `rules/clean-code.md`: "Keep functions short enough to understand at once". `parse_roadmap` is about 60 lines and mixes reading the file, parsing the table, checking folders and Needs, cycle detection and state lookup. fixed: split into feature_rows, check_features and find_cycles |
| F5 | low | `.claude/skills/potato-spec/scripts/spectool.py:334` | - | `rules/clean-code.md`: "one-letter names only for short loop indexes". New code names a table row `r`, a Needs entry `x` and a match `m`. |

No high or medium findings: every requirement has a test, a sample result or a matching skill step, and no bug, security issue or unplanned change was found (the router fallback removal and the `## Out of scope` section in `specs/roadmap.md` are logged in the Decision log).

Accepted F1 (tidy 2026-12-07): append mode needs a paid sample run; left for an idea eval case.
