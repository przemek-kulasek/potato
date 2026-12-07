# Fix: Flag arguments, one-letter names and a two-for comprehension

Status: Done · Created: 2026-12-07 · Approved: 2026-12-07 · Done: 2026-12-07

## Current behaviour

`spectool.py` names roadmap rows `r` (lines 480, 519, 607-613); `tidytool.py` switches behaviour on `dry_run` in `open_problems` (:360) and `in_fence` in `path_candidates` (:167); `run_evals.py:79` `usage_tokens` has two for clauses. Also specs/011-tidy F2, specs/014-self-improve F2.

## Expected behaviour

`rules/clean-code.md`: one-letter names only for short loop indexes, no boolean flag that switches behaviour; `rules/python.md`: comprehensions keep one for and one condition.

## Cause

`specs/005-idea-to-roadmap F5`: Read 2026-12-07.

## Test

- `tests/test_code_rules.py` `ComprehensionTest`: no comprehension in the helper scripts has more than one `for`; run with `python3 -m unittest tests.test_code_rules`.
- Flag arguments and names have no exact check; the existing suites (`tests/test_spectool.py` brief and build tests, `tests/test_tidytool.py`) cover the split functions.

## Change

- `tidytool.py`: `open_problems(..., dry_run)` split into `plan_open()` and `open_problems()`; `path_candidates(line, in_fence)` split into `fence_candidates()` and `prose_candidates()`; `brace_expand` uses a loop.
- `spectool.py`: `brief_cmd(root, check_only)` split into `brief_json()` and `brief_check()` (shared `roadmap_briefs()`); the row variable `r` renamed `feature` in `briefs`, `count_agent_decisions` and `build`.
- `run_evals.py` `usage_tokens`, `mdtool.py`, `langtool.py` `report`, `check.py`: two-`for` comprehensions rewritten as loops (`USAGE_KEYS` constant added).

## Evidence

- Before: `python3 -m unittest tests.test_code_rules` → FAILED, 4 comprehensions with two `for` (after `usage_tokens` was already fixed).
- After: OK; `python3 scripts/check.py` → all passed; `tidytool.py open --dry-run` and `spectool.py brief --check` run as before; mdtool and langtool smoke-tested on scratch files.

## Decisions

- Source: potato-tidy (finding) · Where: specs/005-idea-to-roadmap F5
