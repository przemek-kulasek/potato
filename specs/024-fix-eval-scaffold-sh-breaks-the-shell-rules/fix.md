# Fix: Eval scaffold.sh breaks the shell rules

Status: Done · Created: 2026-12-07 · Approved: 2026-12-07 · Done: 2026-12-07

## Current behaviour

packaging/evals/_shared/scaffold.sh uses [ ] tests, runs top-level code and has non-readonly constants (also F3, F4)

## Expected behaviour

[[ ]] tests, logic in functions with main "$@", readonly constants, as rules/shell.md says

## Cause

`specs/013-process-evals F2`: specs/013-process-evals F2, F3, F4

## Test

- `tests/test_scaffold.py`: review mode puts the code on `feat/001` with only specs on main; fix mode keeps `.eval/orig` without `.eval`; a missing fixture exits 1 with the message on stderr; the script uses no `[ ]` test, keeps `EVALS` readonly and ends with `main "$@"`. Run with `python3 -m unittest tests.test_scaffold`.

## Change

- `packaging/evals/_shared/scaffold.sh`: logic in `copy_tools`, `seed_review`, `seed_fix` and `main`; `[[ ]]` tests; readonly `EVALS` and `SPECTOOLS`; a usage message on stderr when no fixture is given. Same behaviour otherwise.
- `tests/test_scaffold.py`: the tests above.

## Evidence

- Before: `python3 -m unittest tests.test_scaffold` → behaviour tests OK, `test_follows_shell_rules` FAILED.
- After: OK (4 tests). The plugin copy (`plugin/evals/review-3/scaffold.sh`) seeds `feat/001` and `.eval/`. Every case's grader on a fresh scaffold with no agent run prints `EVALGRADE: FAIL`, none ERROR (15 cases). ShellCheck is not installed here, so it was not run.

## Decisions

- Source: potato-tidy (finding) · Where: specs/013-process-evals F2
