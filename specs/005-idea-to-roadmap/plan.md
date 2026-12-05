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

- [ ] **S1**: `spectool.py`: add `roadmap [--check]` as in Approach, and make `next` treat `brief.md` like `research.md`. Docstring usage. Unit tests `$S/test_roadmap.py`: valid roadmap → JSON with features and states; missing Status, missing table, unknown folder, unknown Needs number, cycle → each reported; `next` on a folder with only `brief.md` → spec. · covers R5, R8, R11 · check: `python3 -m py_compile .claude/skills/*/scripts/*.py && python3 -m unittest discover -s "$S" -p "test_roadmap.py" -v`
- [ ] **S2**: Write `.claude/skills/potato-idea/template.md` (roadmap) with the sections from Approach and a brief.md example in an HTML comment. Run `T roadmap --check` on `specs/roadmap.md` of this repo and fix that file if it breaks the format. · covers R5 · check: `python3 .claude/skills/potato-spec/scripts/spectool.py roadmap --check`
- [ ] **S3**: Write `.claude/skills/potato-idea/SKILL.md` from the Approach steps: frontmatter `name: potato-idea`, description with trigger words (new app, idea, product, epic, roadmap, break down, WBS), `argument-hint: <idea or epic> [--level N]`, `allowed-tools: Bash(python3 *), Bash(git *), Bash(ls *), Read, Write, Edit, Glob, Grep, WebSearch, WebFetch, AskUserQuestion, Agent, Skill`. At most 60 lines. · covers R1, R2, R3, R4, R6, R7, R9, R10, R11, R12 · check: `test $(wc -l < .claude/skills/potato-idea/SKILL.md) -le 60`
- [ ] **S4**: Router: point the app or epic branch of `.claude/skills/potato/SKILL.md` at potato-idea. README: add potato-idea to the flow table (first row after context) and a short "From an idea" example. CLAUDE.md Layout: mention `specs/roadmap.md` and `brief.md`. · covers R12 · check: `grep -n "potato-idea" .claude/skills/potato/SKILL.md README.md`
- [ ] **S5**: Sample run in `$S/sample` (`git init`, empty): `claude -p "/potato-idea --level 4 A command-line word counter for text files. Answers: Python 3 stdlib only, CLI, no data store, no auth, runs locally, quality bar: unit tests for every feature. Decide anything else for me."`. If `claude -p` can't run the skill or stops for questions, record that under Surprises and instead ask an `Agent` to follow the skill with those answers in `$S/sample`. · covers SC1, SC2 · check: in `$S/sample`, `python3 <repo>/.claude/skills/potato-spec/scripts/spectool.py roadmap --check` exits 0, the roadmap has 2 to 15 features, feature 1 is the walking skeleton, every feature folder has `brief.md`

## Validation

- `python3 -m unittest discover -s "$S" -p "test_roadmap.py" -v` → all pass.
- `python3 .claude/skills/potato-spec/scripts/spectool.py roadmap --check` on this repo → exit 0.
- `python3 .claude/skills/potato-spec/scripts/spectool.py roadmap` on this repo → JSON with features 1-6 and their states.
- S5 sample: roadmap check clean, 2-15 features, walking skeleton first, a brief per feature (SC1). The part of SC1 about specs needing no new questions is proved by spec 006's end-to-end run.
- `wc -l .claude/skills/potato-idea/SKILL.md` → 60 or fewer (SC3).

## Progress

None yet.

## Decision log

- Plan approved by the agent at level 3 (user's choice for the v2 build, 2026-12-05) · 2026-12-05
- Per-feature answers go in `brief.md` in the feature folder, so potato-spec picks them up without changes · 2026-12-05
- Roadmap parsing lives in `spectool.py roadmap`, so the build workflow (006) and the board (007) read one tested format · 2026-12-05
- Stack research goes to `specs/research-stack.md`: it belongs to the product, not to one feature · 2026-12-05

## Surprises

None yet.

## Outcome

Not started.
