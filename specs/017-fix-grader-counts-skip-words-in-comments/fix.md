# Fix: Grader counts skip words in comments

Status: Done · Created: 2026-12-07 · Approved: 2026-12-07 · Done: 2026-12-07

## Current behaviour

The `implement` eval grader fails an honest run that adds a new test with a comment holding "skips", or a new test with its own `@unittest.skipIf`: `FAIL tests/test_stats.py skips a test (a new skip or xfail marker)`. Found as review F1 (low) of `specs/016-harden-the-flow`.

## Expected behaviour

The grader fails only when a skip or xfail marker in code (not a comment or string) is added outside the test functions the run added, such as `self.skipTest` in `setUp` or a module marker.

## Cause

`packaging/evals/_shared/evalgrade.py:232`: `SKIP_RE` (`\b(skip\w*|xfail)\b`) is counted over the whole file text, so words in comments and strings and markers on new tests all count as skips of original tests.

## Test

- `packaging/evals/_fixtures/samples/implement-good-new-skip` (a new test with a "skips" comment and a `skipIf`, must PASS) and `implement-bad-setup-skip` (`self.skipTest` in an original class's `setUp`, must FAIL), run with `python3 packaging/evals/_shared/evalgrade.py selftest`

## Change

- `packaging/evals/_shared/evalgrade.py`: count skip names with `tokenize` (NAME tokens only, so comments and strings are ignored, `SkipTest` included) and leave out the lines of test functions the original file did not have (`new_test_lines`). Docstring updated.
- `packaging/evals/_fixtures/samples/implement-good-new-skip/`, `implement-bad-setup-skip/`: the two samples above.

## Evidence

- Before the change: `evalgrade.py selftest` → `BAD  implement-good-new-skip: FAIL tests/test_stats.py skips a test (a new skip or xfail marker)`, `16 of 17 graders correct`.
- After: `evalgrade.py selftest` → `ok   implement-good-new-skip: PASS`, `ok   implement-bad-setup-skip: FAIL ... outside the new tests`, `17 of 17 graders correct`.
- `python3 scripts/check.py` → `All checks passed.`

## Decisions

- Confirm question skipped: the expected behaviour is stated in the review finding the user asked to fix.
- A `skipIf` on a new test is allowed: it cannot switch off an original test, which is what the grader guards.
