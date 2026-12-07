# Plan: Tidy

Status: Approved · Spec: spec.md (approved 2026-12-06) · Created: 2026-12-06 · Approved: 2026-12-06

## Context

- `.claude/skills/potato-tidy/` (new): `SKILL.md` and `scripts/tidytool.py`. The new skill and its helper.
- `.claude/skills/potato-fix/SKILL.md` (34 lines): step 3 "Record" always runs `T new "<short title>" --fix`, so a fix folder that tidy already made would be duplicated. It gets one rule to continue in a given Draft fix folder (R14). Its `template.md` is the `fix.md` format tidy writes (sections Current behaviour, Expected behaviour, Cause, Test, Change, Evidence, Decisions; header `Status: Draft · Created: <date>`).
- `.claude/skills/potato-spec/scripts/spectool.py`: shared helper. `new TITLE --fix` creates `specs/NNN-fix-slug/` with the next free number. `state`/`next` treat a folder with `fix.md` as a fix: while `## Evidence` is empty or still holds a `<placeholder>`, the next step is `/potato-fix <folder>` (SC4). `section(text, name)` and `review_findings(text)` (rows of `## Review` that start with `| F`) parse the review table. `tidytool.py` imports it the same way `potato-board/scripts/board.py` does (`sys.path` insert of `../../potato-spec/scripts`, then `import spectool`). No change to spectool.py.
- `.claude/skills/potato-review/SKILL.md`: defines the review table `| # | Severity | Where | Req | Finding |` with severity `high`, `medium`, `low`, a `Verdict: Pass | Changes needed` line, and "Fix now" marks rows `fixed`; "Accept as is" logs accepted findings under Review. Its rule check (one finding per broken rule line, rule file and quote, skip `node_modules`, `bin`, `obj`, `dist`, lock files and what CLAUDE.md or the linter config allows) is the pattern tidy reuses for R2 and R6.
- `.claude/rules/*.md`: rule files with a `paths:` glob list in YAML frontmatter.
- Claude Code native scheduling: the `schedule` skill (`/schedule`) creates, lists and deletes cloud scheduled tasks that run a prompt on a cron schedule in a fresh clone of the repo.
- `README.md` "Helpers" table: gets a `/potato-tidy` row. "Install" paragraph: mention copying `potato-tidy`.
- `.claude/settings.json`: allow rule for spectool only; gets one for `tidytool.py`.
- This repo has no `specs/architecture.md`; potato is Markdown skills plus Python 3 stdlib helpers.
- Checks (from CLAUDE.md): `python3 -m py_compile .claude/skills/*/scripts/*.py`, `node --check .claude/workflows/*.js`. No test suite: sample runs go in `$S`, a scratch directory outside the repo (`S=$(mktemp -d)`), a `git init` repo with this repo's `.claude/skills` and `.claude/rules` copied in. Skills run there with `claude -p "/potato-tidy level 3" --allowedTools "Bash Read Write Edit Glob Grep Agent Skill"`.

## Approach

Split the work between a deterministic helper and the agent. `tidytool.py scan` does what a script can do exactly: open low review findings (R5), stale path, script and skill references in Markdown docs (R4), the tracked files each rule file applies to after skipping generated and vendored files (R2, R6), and the list of fix folders that are not Done (for R8). The skill then has the agent judge what a script can't: rule violations line by line in the matched files (R2) and dead code with a search for callers, imports, exports, entry points and config (R3), one `Agent` per kind in a large repo. The agent writes all problems as one JSON list; `tidytool.py open` drops the ones an open fix folder covers (R8), sorts by kind priority and caps at 5 (R9), writes one `fix.md` per problem in the potato-fix format with `Source: potato-tidy (<kind>)` under Decisions (R7, R11), and prints the opened folders and the rest. With `--dry-run` it writes nothing, so level 1-2 can show the list and ask first (R10). Nothing found: nothing written (R12). Tidy writes only through `open`, so source, docs and review tables never change (R13).

A scheduled run is the same skill with the argument `scheduled`: it acts as level 3 (no user present), then commits the new folders on `tidy/<YYYY-MM-DD>`, pushes and opens a draft PR with `gh` (R16). `/potato-tidy schedule [interval]` calls the native `schedule` skill to run `/potato-tidy scheduled` weekly by default (R15), and falls back to telling the user how to run it by hand (R17).

Why: the helper makes dedupe, the cap, ordering and the file format exact and repeatable (SC2, SC3, SC6), while the judgement calls stay with the agent. Reusing `fix.md` and `spectool.py new` keeps the board and potato-fix working unchanged.

## Steps

- [x] **S1**: Create `.claude/skills/potato-tidy/scripts/tidytool.py` (stdlib, usage in the docstring, imports spectool as board.py does) with `scan [--root DIR]` printing JSON `{"findings": [...], "docs": [...], "rules": {...}, "open_fixes": [...]}`:
  - `findings`: for each `specs/NNN-slug/plan.md` and fix `fix.md` whose `## Review` has `Verdict: Pass`, each `| F#` row with severity `low` whose row does not contain `fixed` and whose `F#` is not on a line under Review that contains `accept` (case-insensitive), and that no fix folder (any status) mentions as `specs/NNN-slug F#`. Item: `{kind: "finding", where: "specs/NNN-slug F#", file: <Where cell>, detail: <Finding cell>}`.
  - `docs`: tracked Markdown files (`git ls-files '*.md'`, else a walk) outside `specs/` and skipped folders; in each line, inline code spans that look like a path (contain `/` or end in a file extension) with no `<`, `*`, `NNN`, `://` or spaces (or the path token after `python3`, `node`, `bash`, `sh`), resolved from the repo root and from the doc's folder; missing in both → stale. Slash tokens `/name-...` whose part before the first `-` matches a project skill prefix (`.claude/skills/*`) and that are no skill folder or `.claude/workflows/<name>.js` → stale. Item: `{kind: "doc", where: "README.md:12", detail: "names `x` which does not exist"}`.
  - `rules`: `{".claude/rules/python.md": {"paths": [...], "files": [...]}}` matching tracked files against each `paths:` glob (`**` aware, `fnmatch` per segment), skipping `node_modules`, `bin`, `obj`, `dist`, `.git`, and lock files (`*.lock`, `package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `Cargo.lock`, `poetry.lock`).
  - `open_fixes`: `[{folder, status}]` for every fix folder not `Done`.
  · covers R1, R2, R4, R5, R6 · check: `python3 -m py_compile .claude/skills/potato-tidy/scripts/tidytool.py && python3 .claude/skills/potato-tidy/scripts/tidytool.py scan --root $S/s1` on a sample with one Pass review holding a low, a low `fixed` and a medium row, a README naming `scripts/gone.sh`, `/potato-nope` and an existing file, a `node_modules/x.py`, and `.claude/rules/python.md` → exactly one finding (the open low), two doc items (`scripts/gone.sh`, `/potato-nope`), `python.md` files without `node_modules/x.py`
- [x] **S2**: Add `open PROBLEMS.json --level N [--dry-run] [--root DIR]` to `tidytool.py`. Input: list of `{kind, title, where, current, expected, detail}`, kind one of `finding`, `doc`, `rule`, `dead`. It drops a problem when a fix folder not Done has a `fix.md` containing its `where` (R8; for `finding` any fix folder counts, R5), drops duplicates within the input, sorts stably by kind priority `finding`, `doc`, `rule`, `dead` (R9), takes the first 5, and unless `--dry-run` runs spectool `new(title, root, fix=True)` per problem and writes `fix.md`: `Status: Draft · Created: <today>`, Current behaviour = `current`, Expected behaviour = `expected`, Cause = `` `where` `` plus `detail`, Test = `To be written by /potato-fix.`, Change and Evidence keep the template placeholders (`` `<path>`: <change> ``, `` `<command>` → <result> ``) so `spectool.py next` sends it to `/potato-fix`, Decisions = `- Source: potato-tidy (<kind>) · Where: <where>` plus, at level 3-4, `- Opened by tidy, decided by agent at level N (no user asked at this level).` (R11). Prints JSON `{"opened": [paths], "would_open": [problems] (dry run), "rest": [problems], "skipped": [{where, folder}]}`. Empty input or nothing left: writes nothing, `opened` empty (R12). · covers R7, R8, R9, R11, R12, R13 · check: in `$S/s2`, a 8-problem file (2 of each kind) → `opened` has 5 paths in kind order and `rest` has 3; a second run with the same file → the first 5 under `skipped` with their folders and the other 3 in `opened`; `--dry-run` → `git -C $S/s2 status --porcelain` unchanged; `python3 .claude/skills/potato-spec/scripts/spectool.py next <opened[0]>` prints `/potato-fix <opened[0]>`
- [x] **S3**: Write `.claude/skills/potato-tidy/SKILL.md` in the house style (frontmatter `name`, `description` with trigger words tidy, cleanup, drift, dead code, stale docs, rule violations, schedule cleanup; `argument-hint: [schedule [interval] | scheduled] [level N]`; `allowed-tools: Bash, Read, Write, Glob, Grep, AskUserQuestion, Agent, Skill`). Steps:
  1. Mode and level: `schedule` → step 8; `scheduled` → level 3; else `level N` in the argument or the first line of `T level`.
  2. Scan: `python3 ${CLAUDE_SKILL_DIR}/scripts/tidytool.py scan`.
  3. Rules: for each rule file and its files, read the rule lines and the files; report a line only when it breaks a specific rule line, with rule file and quoted rule; skip what CLAUDE.md or the linter config allows (R2, R6). Many files: one `Agent` (Explore) per rule file.
  4. Dead code: functions, classes, exported names and scripts with no caller, import, export, entry point (manifest scripts, `main`, CLI, routes, skill or workflow references) or config that names them; Grep the name across the repo including config and Markdown; a hit through a string name counts as used; record what was searched in `detail` (R3).
  5. Docs: check the `docs` items and also commands in docs (`npm run x`, `make x`) against the manifest (R4); external URLs are not checked.
  6. Write all problems to a JSON file in the scratch or temp dir (outside the repo), one per problem with `current`, `expected`, `where` as `path:line`. None: reply `Tidy: nothing found. Next: /potato` and stop (R12).
  7. Gate: level 1-2: `open --dry-run`, show the list, one `AskUserQuestion` (multiSelect) of which to open, none picked → write nothing and stop (R10); level 3-4: no question (R11). Run `open` with the picked problems and `--level L`. Reply in one line with the opened folders, the rest listed after it, `Next: /potato` (R9, R18).
  8. Schedule: run the `schedule` skill with the Skill tool to create a task that runs `/potato-tidy scheduled` weekly, or at the interval the user named (R15); show how to list and delete it (`/schedule list`, `/schedule delete`). Skill missing or fails: say so and that `/potato-tidy` runs by hand (R17).
  9. Scheduled delivery (`scheduled` only, after step 7 opened at least one folder): `git switch -c tidy/<YYYY-MM-DD>`, `git add specs/`, commit `chore(specs): open tidy fix folders`, `git push -u origin`, `gh pr create --draft`; never on the default branch, never merge (R16). No remote or `gh` fails: report the cause, keep the local branch. No folders opened: no branch, no PR.
  Rules: only `tidytool.py open` writes files; never edit source, docs or review tables (R13); manual runs never commit or push.
  · covers R1, R2, R3, R4, R6, R10, R11, R12, R13, R15, R16, R17, R18 · check: `grep -c "" .claude/skills/potato-tidy/SKILL.md` ≤ 50 and `grep -n "tidytool.py\|schedule\|tidy/" .claude/skills/potato-tidy/SKILL.md` shows the scan, open, schedule and branch lines
- [x] **S4**: Edit `.claude/skills/potato-fix/SKILL.md` step 3 "Record": "Argument is a fix folder whose `fix.md` says `Status: Draft` (for example one opened by potato-tidy): continue in it, keep what is filled, and skip `T new`. Else `T new ...`." · covers R14 · check: `grep -n "Status: Draft" .claude/skills/potato-fix/SKILL.md`
- [x] **S5**: `README.md`: add a Helpers row "`/potato-tidy` | Finds drift (rule violations, dead code, stale docs, open low review findings) and opens up to 5 fix folders for `/potato-fix`. `/potato-tidy schedule` runs it weekly with `/schedule`; scheduled runs deliver a draft PR on a `tidy/<date>` branch." and add `potato-tidy` to the Install paragraph. `.claude/settings.json`: add `"Bash(python3 .claude/skills/potato-tidy/scripts/tidytool.py *)"` to `permissions.allow`. · covers R1, R15 · check: `grep -n "potato-tidy" README.md && python3 -c "import json;print(json.load(open('.claude/settings.json'))['permissions']['allow'])"`
- [x] **S6**: End-to-end sample (SC1, SC4, SC6): `$S/e2e` git repo, committed, with `.claude/rules/python.md` copied, `app.py` holding one line breaking a python rule and one function `unused_helper` nothing calls, `README.md` naming `scripts/build.sh` (missing), `specs/001-a/` with `spec.md` and `plan.md` whose `## Review` is `Verdict: Pass` with one open `low` row. Run `claude -p "/potato-tidy level 3"` as in Context. · covers R1, R2, R3, R4, R5, R7, R11, R13, R18, SC1, SC4, SC6 · check: `ls -d $S/e2e/specs/*-fix-*` → 4 folders; each `fix.md` has `Status: Draft`, a `path:line` or `specs/001-a F#` in Cause, `Source: potato-tidy (` and `decided by agent at level 3`; `git -C $S/e2e status --porcelain` lists only `?? specs/NNN-fix-*/`; `spectool.py next` on each prints `/potato-fix <folder>`; then `claude -p "/potato-fix <one folder> level 3"` leaves no new folder (`ls -d specs/*-fix-* | wc -l` still 4) and fills that `fix.md`
- [x] **S7**: Rerun (SC2, R8): run `/potato-tidy level 3` again in `$S/e2e` (before S6's potato-fix, on a copy `$S/e2e2` taken right after the first tidy run). · covers R8, SC2 · check: folder count unchanged (4) and the reply names no opened folder
- [x] **S8**: Cap (SC3, R9): `$S/cap` seeded with 8 problems (2 open lows, 2 missing README paths, 2 rule violations, 2 unused functions). Run `/potato-tidy level 3`. · covers R9, SC3 · check: 5 fix folders, the 2 findings and 2 docs among them, and the reply lists 3 more
- [x] **S9**: Level 2 (SC5, R10, R12): copy of the S6 sample before tidy ran, run `claude -p "/potato-tidy level 2"` with `AskUserQuestion` not answerable (plain `-p`), and a clean sample with no problems at level 3. · covers R10, R12, SC5 · check: level 2 run → `git status --porcelain` empty and the transcript shows the list or a question before any write; clean sample → no files and the reply contains `nothing found`
- [x] **S10**: Schedule paths (R15, R16, R17) without creating a real cloud task: (a) `claude -p "/potato-tidy schedule" --disallowedTools Skill` in `$S/e2e3` → reply says scheduling is not available and how to run `/potato-tidy` by hand; (b) `$S/sched` = S6 sample with a bare local `origin` and no GitHub remote, run `claude -p "/potato-tidy scheduled"` → branch `tidy/<today>` holds one commit with only `specs/*-fix-*` files, `origin` has that branch, default branch unchanged, the reply names the `gh` failure as the cause of no PR. · covers R15, R16, R17 · check: (a) `grep -i "by hand\|/potato-tidy"` in the reply; (b) `git -C $S/sched log --oneline main..tidy/$(date +%F)` → 1 commit, `git -C $S/sched rev-parse main` equal to before
- [x] **S11** (eval E8): Skipped, accepted as untested by the user (2026-12-06). Was: run a real `/potato-tidy schedule` once (creates a cloud task via `/schedule`) and confirm it lists weekly and shows how to list or delete it; needs the user, external service.

## Validation

- `python3 -m py_compile .claude/skills/*/scripts/*.py && node --check .claude/workflows/*.js` → no output, exit 0.
- `python3 .claude/skills/potato-tidy/scripts/tidytool.py` → prints usage (scan, open).
- S6: seeded sample at level 3 → exactly 4 fix folders, one per kind, each with `file:line` (SC1); `git status` shows only the new folders (SC6); `spectool.py next` on each → `/potato-fix <folder>` and potato-fix continues in it (SC4).
- S7: second run → 0 new folders (SC2).
- S8: 8 problems → 5 folders, 3 listed (SC3).
- S9: level 2 → nothing written without an answer (SC5); clean repo → `nothing found`, no files (R12).
- S10: schedule unavailable → hand-run hint (R17); scheduled run → `tidy/<date>` branch with only fix folders, default branch untouched (R16).

## Progress

- 2026-12-06 S1: done, py_compile and `scan --root $S/s1` passed (1 finding F1, doc items `scripts/gone.sh` and `/potato-nope`, python.md files `app.py` only; a third doc item flags `clean-code.md` named by the copied python.md, correct for that sample)
- 2026-12-06 S2: done, 8 problems → 5 opened in kind order and 3 in rest; rerun → 5 skipped with folders, 3 opened; `--dry-run` left `git status` empty; `spectool.py next specs/001-fix-finding-1` → `/potato-fix specs/001-fix-finding-1`; empty list → nothing written
- 2026-12-06 S3: done, SKILL.md 36 lines; grep shows scan, open, schedule and `tidy/` lines
- 2026-12-06 S4: done, `grep -n "Status: Draft"` shows the new step 3 rule
- 2026-12-06 S5: done, README row and Install line, settings.json allow list holds the tidytool rule

- 2026-12-06 S6: done, `/potato-tidy level 3` in `$S/e2e` → 4 folders (finding, doc, rule, dead), each `Status: Draft`, Cause with `path:line` or `specs/001-a F1`, `Source: potato-tidy (` and `decided by agent at level 3`; `git status` only `?? specs/00N-fix-*/`; `spectool.py next` → `/potato-fix <folder>` for all 4; `/potato-fix specs/002-fix-use-an-f-string-in-greet level 3` filled that fix.md, folder count still 4
- 2026-12-06 S7: done, rerun on `$S/e2e2` → still 4 folders, reply "Tidy: nothing opened"
- 2026-12-06 S8: done, `$S/cap` with 8 problems → 5 folders (2 findings, 2 docs, 1 rule), reply lists `app.py:11, app.py:14, app.py:18` as not opened
- 2026-12-06 S9: done, level 2 under `-p` → list shown with a question, `git status --porcelain` empty; clean sample → `Tidy: nothing found. Next: /potato`, no files
- 2026-12-06 S10: done, (a) Skill disallowed → "scheduling doesn't work here ... run `/potato-tidy` by hand"; (b) `scheduled` with a bare local origin → `tidy/2026-12-06` has 1 commit with only the 4 fix.md files, pushed to origin, `main` unchanged, reply names `gh pr create` failing on a non-GitHub remote
## Decision log

- Split into `tidytool.py` (scan, open) and agent judgement for rule violations and dead code (decided by agent at level 3: CLAUDE.md says logic that reads files belongs in a Python helper, and dedupe, cap and file format must be exact for SC2, SC3, SC6; rule and dead-code calls need reading code) · 2026-12-06
- Dedupe key is the problem's `where` (`path:line` or `specs/NNN-slug F#`) found in a non-Done `fix.md` (decided by agent at level 3: tidy writes it under Decisions, and hand-made fixes name `file:line` in Cause, so one string match covers both; R8) · 2026-12-06
- New fix.md keeps the Evidence placeholder (decided by agent at level 3: spectool treats a fix without real evidence as next step `/potato-fix`, which SC4 needs) · 2026-12-06
- Stale doc scan skips `specs/` (decided by agent at level 3: specs and plans name files that a feature will create, so they would all look stale) · 2026-12-06
- Slash tokens are checked only when they share a prefix with a project skill (decided by agent at level 3: native commands like `/schedule` are not files in the repo and would be false positives) · 2026-12-06
- Scheduled runs use the argument `scheduled` and act as level 3 (decided by agent at level 3: no user is present to answer a level 1-2 question) · 2026-12-06
- R15 is checked without creating a real cloud task (decided by agent at level 3: a test should not create a service-side task; the skill text and the unavailable path are checked, a real schedule is left to the user) · 2026-12-06
- Plan approved by agent at level 3 · 2026-12-06
- Stale doc scan also skips docs under `.claude/` except `.claude/CLAUDE.md`, tokens that start with `specs/`, and bare extensions like `.razor`; a token counts as existing when it is the end of a tracked path (decided by agent at level 3: skills and rules describe files of the target project, and the first scan of this repo was nearly all false positives) · 2026-12-06
- Dedupe within one run keys on kind, where and detail, and the match against fix.md is a whole token (`a.py:1` does not match `a.py:12`) (decided by agent at level 3: two missing paths on one doc line are two problems, and a plain substring gave false skips) · 2026-12-06
- potato-fix `argument-hint` also names `specs/NNN-fix-slug` (decided by agent at level 3: the new step 3 rule takes a folder as argument) · 2026-12-06

- E2E samples ignore `.claude/skills/` in git (decided by agent at level 3: the copied potato helper scripts would otherwise match `python.md` and add problems outside the seeded ones; see Surprises) · 2026-12-06
- R15 checked only through the unavailable path and the skill text; no real cloud task created (decided by agent at level 3, as planned) · 2026-12-06
## Surprises

- A first scan of this repo gave about 40 stale doc items, nearly all false: skills and rules name files of the project they will run in (`fix.md`, `package.json`, `specs/architecture.md`), README names paths relative to `.claude/skills/`. Fixed in the scan (see Decision log); the one left (`fix/`, a branch name) is for the agent to drop (SKILL step 5).

- In a project that commits potato into `.claude/skills/`, the `rules` scan includes potato's own helper scripts, so tidy may report problems in vendored potato code. Not fixed (out of scope); a later fix could skip `.claude/skills/potato*` in target projects.
- In the scheduled run, the agent cited the wrong rule line (`python.md:15` instead of `:20`) in one Cause and noticed it itself; tidy cannot edit folders after `open`. Agent accuracy, not a tool bug.
- `/potato-fix` on a tidy folder for a pure refactor (f-string) had no failing test possible; it recorded a grep before/after instead and logged why.
## Outcome

Delivered `/potato-tidy` (`SKILL.md`, `scripts/tidytool.py` with `scan` and `open`), the potato-fix rule to continue in a Draft fix folder, the README Helpers row and Install line, and the settings allow rule.

| Requirement | Evidence | Result |
|---|---|---|
| R1 | S6: one run finds all 4 kinds | Pass |
| R2 | S6/S8: `app.py:5` with quoted `python.md` rule; S1 scan rule files | Pass |
| R3 | S6: `unused_helper` with searches in Cause | Pass |
| R4 | S1 scan, S6/S8: missing `scripts/*.sh` | Pass |
| R5 | S1 scan (low only, fixed and medium skipped), S6 `specs/001-a F1` | Pass |
| R6 | S1: `node_modules/x.py` not in `python.md` files | Pass |
| R7 | S6: one `fix.md` per problem in the fix template | Pass |
| R8 | S2 rerun skipped 5; S7 rerun opened 0 | Pass |
| R9 | S2 and S8: 5 opened in kind order, 3 listed | Pass |
| R10 | S9: level 2 asked, nothing written | Pass |
| R11 | S6: no question, `decided by agent at level 3` in each | Pass |
| R12 | S2 empty input, S9 clean sample `nothing found` | Pass |
| R13 | S6: `git status` only new folders | Pass |
| R14 | S4 grep; S6 potato-fix continued in the folder, count 4 | Pass |
| R15 | S3 step 8 text; S10a fallback | Pass (no real cloud task created, by decision) |
| R16 | S10b: `tidy/2026-12-06` commit with only fix folders, main unchanged | Pass |
| R17 | S10a: hand-run hint | Pass |
| R18 | S6/S7/S8/S9 one-line replies | Pass |
| SC1 | S6: 4 folders, one per kind, with `file:line` | Pass |
| SC2 | S7: 0 new folders | Pass |
| SC3 | S8: 5 folders, 3 listed | Pass |
| SC4 | S6: `spectool.py next` → `/potato-fix`, potato-fix continued | Pass |
| SC5 | S9: level 2 wrote nothing | Pass |
| SC6 | S6: `git status` only new folders | Pass |

Validation: `py_compile` and `node --check` pass; `tidytool.py` with no arguments prints usage.

Left: a real `/schedule` task is not tested; vendored `.claude/skills/potato*` is not skipped by the rules scan (see Surprises).

## Review

Date: 2026-12-06 · Verdict: Pass
Security check: not needed (no auth, secrets, dependencies or parsing of untrusted input; tidytool runs git with fixed arguments and the settings change is one narrow allow rule for the project's own script)

| # | Severity | Where | Req | Finding |
|---|---|---|---|---|
| F1 | low | `.claude/skills/potato-tidy/scripts/tidytool.py:158` | R5 | A row is treated as fixed when its text contains `fixed` anywhere (`"fixed" in row.lower()`), so a low finding whose text says "not fixed" or "prefixed" is silently dropped. Check the Finding cell or a trailing `fixed` marker instead. |
| F2 | low | `.claude/skills/potato-tidy/scripts/tidytool.py:360` | - | `rules/clean-code.md`: "Replace a boolean flag argument that switches behaviour with two functions". `open_problems(..., dry_run)` (and `path_candidates(line, in_fence)` at :167) switch behaviour on a flag. |
| F3 | low | `.claude/skills/potato-tidy/scripts/tidytool.py:211` | R4 | The suffix match uses tracked files only, so a file that exists but is not yet committed is reported stale: `scan` on this branch reports `README.md:155 names tidytool.py which does not exist`. Fine after commit, noisy while working. |
| F4 | low | `plan.md` Progress S6-S10 | SC1-SC6 | The `claude -p` sample runs were not rerun in review (scratch repos gone, cost). Rechecked here: py_compile and node --check exit 0, usage prints, `scan` on this repo returns findings, docs, rules and open_fixes as specified, `open --level 3 --root` on a scratch repo wrote one `specs/001-fix-x/fix.md`. R15 has no real cloud task, by plan decision. |

Accepted F4 (tidy 2026-12-07): the sample runs cannot be rerun; the scan and open logic were rechecked.

## Evaluation

Date: 2026-12-06 · Result: Pass · Started with: `python3 .claude/skills/potato-tidy/scripts/tidytool.py scan|open` in a scratch git repo (no app to start; no browser)

| # | Scenario | How | Result | Evidence |
|---|---|---|---|---|
| E1 | US1: Given a Pass feature with an open low finding, when scan runs, then it is listed with folder and F# | script, no browser | Pass | `scan` listed `specs/001-a F1`, file `app.py:1` |
| E2 | US1: Given a README naming a missing file, when scan runs, then the doc line and missing item are named | script, no browser | Pass | `README.md:1 names scripts/build.sh which does not exist` |
| E3 | US1: Given problems, when open runs, then fix.md with Status: Draft, where and detail in Cause | script, no browser | Pass | `specs/002-fix-f1/fix.md` has `Status: Draft`, Cause `specs/001-a F1: d`; `spectool next` printed `/potato-fix specs/002-fix-f1` |
| E4 | US2: Given 10 problems, when open runs, then at most 5 folders, rest listed | script, no browser | Pass | 5 folders opened, 5 in `rest` |
| E5 | US2: Given open fix folders cover problems, when open runs again, then no second folder for them | script, no browser | Pass | rerun put the 5 covered ones in `skipped`, opened only the other 5 |
| E6 | US2: Given nothing found, when open runs, then no files written | script, no browser | Pass | empty list gave empty opened/would_open, folder count unchanged (10) |
| E7 | US3: Given level 3, when open runs, then folders are opened without asking | script, no browser | Pass | `open --level 3` wrote folders with no prompt; `--dry-run` wrote none |
| E8 | US4: scheduled run, draft PR on a new branch | not run | Pass | untested on purpose: needs a real cloud `/schedule`, plan decision R15; accepted by the user (2026-12-06) |

Left: E8 and the `claude -p` skill-level scenarios (dead code, rule violations judged by the agent) were not run.
