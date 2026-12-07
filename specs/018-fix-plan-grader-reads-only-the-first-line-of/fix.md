# Fix: Plan grader reads only the first line of a step

Status: Done · Created: 2026-12-07 · Approved: 2026-12-07 · Done: 2026-12-07

## Current behaviour

The first run of eval case `plan-4` scored 0.50: `EVALGRADE: FAIL specs/001-count-report/plan.md has no step covering R3, R4, R5, R6, R7, R8`, although every requirement was covered. Steps S2, S3 and S4 listed their test cases as indented sub-bullets, with `· covers R# · check:` on the last indented line of the step (trace `.eval-results/new-cases/plan/skills/traces/plan-4-with-1.jsonl`).

## Expected behaviour

The plan grader counts `covers R#` anywhere in a step, including the indented lines (and blank lines between them) that continue it.

## Cause

`packaging/evals/_shared/evalgrade.py` `grade_plan`: it matched `**S#** ... covers` on one line at a time, so a step that goes on over several lines lost its `covers`.

## Test

- `packaging/evals/_fixtures/samples/plan-good-multiline` (a step with sub-bullets, a blank line and `covers` on the last line, must PASS) and `plan-bad-multiline` (an R# named only in prose outside the steps, must FAIL), run with `python3 packaging/evals/_shared/evalgrade.py selftest`

## Change

- `packaging/evals/_shared/evalgrade.py`: `step_blocks()` joins each step with its indented continuation lines and the blank lines between them; `grade_plan` searches `covers` in the whole block. Docstring updated.
- `docs/formats.md`: a step may continue on indented lines.
- The two samples above.

## Evidence

- Before: `evalgrade.py selftest` → `BAD  plan-good-multiline: FAIL specs/001-average/plan.md has no step covering R2`, `18 of 19 graders correct`; the plan from the plan-4 trace graded `FAIL ... no step covering R3, R4, R5, R6, R7, R8`.
- After: `evalgrade.py selftest` → `19 of 19 graders correct`; the same plan from the trace grades `EVALGRADE: PASS`; `plan-bad-multiline` still FAIL.
- `python3 scripts/check.py` → `All checks passed.`

## Decisions

- Fix the grader, not the plan skill: no potato script reads `covers`, and long steps read better with sub-bullets; the eval should measure coverage, not line layout.
- Confirm question skipped: the plan was correct and the grader wrong, shown by the trace.
