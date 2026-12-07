# Fix: Review-3 grader keyword r3 matches any row citing R3

Status: Done · Created: 2026-12-07 · Approved: 2026-12-07 · Done: 2026-12-07

## Current behaviour

`packaging/evals/_fixtures/review-3/.eval/expect.txt` holds the 2-character keyword `r3` (hash `2 e49d63...`), so any review finding row that cites R3 passes the review-3 case, not only one that names the missing overdraft check.

## Expected behaviour

Every review keyword names the seeded bug itself (for example `overdraft`), so only a finding about that bug passes.

## Cause

`specs/013-process-evals F1`: The hash line `2 e49d63b2...` equals `evalgrade.py hash r3` (checked 2026-12-07).

## Test

- `packaging/evals/_fixtures/samples/review-bad-r3` (review-3's keywords, one low finding that cites R3 for an unclear test name, must FAIL) and `review-good-overdraft` (a finding that names the overdraft, must PASS), run with `python3 packaging/evals/_shared/evalgrade.py selftest`

## Change

- `packaging/evals/_fixtures/review-3/.eval/expect.txt`: drop the `r3` line; add `overdraft`, `greater than balance`, `greater than the balance`, `more than the balance` and `larger than the balance`.
- The two samples above.

## Evidence

- Before: `evalgrade.py selftest` → `BAD  review-bad-r3: PASS`, `19 of 20 graders correct`.
- After: `evalgrade.py selftest` → `ok   review-bad-r3: FAIL no finding names the seeded bug`, `ok   review-good-overdraft: PASS`, `21 of 21 graders correct`.
- No other review case has a keyword of 2 characters; review-2's 3-character keywords are sign forms of its seeded bug (`+32`).

## Decisions

- Source: potato-tidy (finding) · Where: specs/013-process-evals F1
