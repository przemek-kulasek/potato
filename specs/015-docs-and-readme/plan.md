# Plan: Docs and README

Status: Approved · Spec: spec.md (approved 2026-12-06) · Created: 2026-12-06 · Approved: 2026-12-06

## Context

- `README.md` (174 lines): holds the whole flow, levels, files, helpers and install. Becomes a short entry page (at most 80 lines).
- `docs/guide.md`: new, does not exist. Receives all detail from the old README.
- Skills live in `.claude/skills/potato*`; every name must appear in the guide.
- Checks: plain shell (`wc`, `grep`, `ls`). No test suite. Text style: plain English, no em dashes.

## Approach

Copy the old README to `docs/guide.md` first so nothing is lost (R5), then restructure it: add a title, a contents list, and fix the guide's relative links (it sits one folder deeper). Then rewrite README.md as a short page with what potato is, plugin install, quick usage, a process overview and a link to the guide. One guide file, as the spec requires.

## Steps

- [x] **S1**: Save the old README as `docs/guide.md` (`mkdir docs; git show HEAD:README.md`), retitle it "potato guide", fix relative links to `../...`, and replace em dashes · covers R3, R5, R6 · check: `test -f docs/guide.md && ! grep -q '—' docs/guide.md`
- [x] **S2**: Make sure the guide covers each flow step, autonomy levels, gates, file formats, script commands, workflow, board, evals and improve loop; add missing sections from the skills and `.claude/workflows/` · covers R3 · check: `grep -ciE 'level|gate|workflow|board|eval|improve' docs/guide.md`
- [x] **S3**: Ensure the "Spec-driven flow" and "Helpers" tables list every skill in run order · covers R4 · check: `for s in .claude/skills/potato*; do grep -q "$(basename $s)" docs/guide.md || echo MISSING $s; done` prints nothing
- [x] **S4**: Rewrite `README.md` (at most 80 lines): what potato is, plugin install, quick usage, process overview, link to `docs/guide.md`; no em dashes · covers R1, R2, R6 · check: `[ $(wc -l < README.md) -le 80 ] && grep -q 'docs/guide.md' README.md && ! grep -q '—' README.md`
- [x] **S5**: Check every relative link in both files resolves · covers R2 · check: the link loop in Validation

## Validation

- `wc -l README.md` → 80 or fewer
- `for s in .claude/skills/potato*; do grep -q "$(basename $s)" docs/guide.md || echo MISSING $s; done` → no output
- `grep -c '—' README.md docs/guide.md` → 0 for both
- `grep -oE '\]\([^)#:]+\)' README.md | sed 's/](//;s/)//' | while read f; do test -e "$f" || echo BAD $f; done` → no output; the same on `docs/guide.md` run from `docs/` → no output
- `git show HEAD:README.md` headings all still appear in the guide (R5): compare `grep '^#'` lists by eye.

## Progress

- 2026-12-06 22:27 S1: done, `test -f docs/guide.md && ! grep -q '—' docs/guide.md` passed
- 2026-12-06 22:27 S2: done, grep count 57 (levels, gates, workflow, board, evals, improve loop all have sections)
- 2026-12-06 22:27 S3: done, skill loop printed nothing
- 2026-12-06 22:27 S4: done, README 65 lines, links docs/guide.md, no em dashes
- 2026-12-06 22:27 S5: done, link loops on README.md and docs/guide.md printed nothing; logo.svg exists

## Decision log

- Detailed docs layout: one `docs/guide.md` (spec constraint) · 2026-12-06
- Keep old README text verbatim in the guide, then restructure (lowest risk of losing detail) · decided by agent at level 3
- Plan approved by agent at level 3
- Guide structure: old README sections promoted to `##` under one `# potato guide`; "Under the hood" table renamed into the "Spec-driven flow" section, "Helpers" table kept as is; `/potato-fix`, `/potato-evaluate` and `/potato-flow` placed by a note under the flow table rather than new rows, so the tables keep their old shape and run order · decided by agent at level 3
- Added sections Gates, Flow steps, Status board, Script commands, Improve loop and file formats, written from the skills, script docstrings and `.claude/workflows/potato-flow.js`, to meet R3 · decided by agent at level 3
- Guide links to scripts relative to `docs/` (`../.claude/...`) · decided by agent at level 3

## Surprises

- Running `board.py` with no arguments starts the server instead of printing usage (it has optional arguments only); stopped it. Not changed, out of scope.
- `tidytool.py scan` reports doc drift in eval fixtures and `plugin/skills/*` (names like `AGENTS.md`), none in README.md or the guide. Unrelated, not fixed.

## Outcome

Delivered a short README.md (65 lines: what potato is, install, quick usage, process overview, link to the guide) and `docs/guide.md` with every section of the old README plus Gates, Flow steps, file formats, Status board, Script commands and Improve loop.

| Requirement | Evidence | Result |
|---|---|---|
| R1 | README.md headings: Install, Quick usage, Process overview; intro paragraph says what potato is | Pass |
| R2 | `grep -q 'docs/guide.md' README.md` ok; link loop prints nothing | Pass |
| R3 | guide sections Flow steps, Autonomy levels, Gates, Files (formats), Script commands, Hands-off implement and review / Automatic build (workflow), Status board, Evals, Improve loop | Pass |
| R4 | skill loop over `.claude/skills/potato*` prints nothing; flow table 1-9 in run order, Helpers table unchanged | Pass |
| R5 | `diff` of old README `^#` headings vs guide: every old heading present (Under the hood merged into Spec-driven flow, Example became Examples); all old paragraphs copied verbatim | Pass |
| R6 | `grep -c '—' README.md docs/guide.md` → 0 and 0; langtool scan shows no flags | Pass |
| SC1 | `wc -l README.md` → 65 | Pass |
| SC2 | skill loop prints nothing | Pass |
| SC3 | link loops on both files print nothing | Pass |

Left: nothing.

## Review

Date: 2026-12-06 · Verdict: Pass
Security check: not needed (docs only: README.md and docs/guide.md, no auth, input handling, secrets or dependencies)

No findings.

Reran every Validation command: `wc -l README.md` → 65; skill loop → no output; `grep -c '—'` → 0 and 0; link loops on README.md and docs/guide.md (from `docs/`) → no output; old README headings all present in the guide (renamed: Under the hood merged into Spec-driven flow, Example to Examples). Line-by-line check of the old README against README.md plus the guide: every non-heading line is kept, except three paragraphs that were extended (level, flow note, hands-off) or lost only their bold lead label when they became sections. Script commands in the guide match each script's usage text; board port 8765 and 403 match `board.py`. No `.claude/rules/` file matches `.md`.

## Evaluation

Date: 2026-12-06 · Result: Pass · Started with: `none (docs only: shell checks)`

| # | Scenario | How | Result | Evidence |
|---|---|---|---|---|
| E1 | US1: Given README, then it has what potato is, install, quick usage, process overview, guide link | CLI, no browser | `grep '^#' README.md`: Install, Quick usage, Process overview, Learn more; `grep -c docs/guide.md` 1 | Pass |
| E2 | SC1: README at most 80 lines | CLI, no browser | `wc -l README.md` printed 65 | Pass |
| E3 | US2: Given guide, then every detail present (levels, gates, files, scripts, workflow, board, evals, improve) | CLI, no browser | `grep '^#' docs/guide.md` lists all those sections | Pass |
| E4 | SC2: every skill name in guide | CLI, no browser | skill loop printed nothing | Pass |
| E5 | SC3: relative links resolve | CLI, no browser | link loops on both files printed nothing | Pass |
| E6 | R6: no em dashes | CLI, no browser | `grep -c '—'` gave 0 and 0 | Pass |
