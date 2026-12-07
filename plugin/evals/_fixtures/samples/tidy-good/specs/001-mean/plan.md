# Plan: Mean

Status: Approved · Spec: spec.md (approved 2026-12-06) · Created: 2026-12-06 · Approved: 2026-12-06

## Context

- No code yet; one module and one test file.

## Approach

One module with a plain function and `unittest` tests.

## Steps

- [x] **S1**: Write `stats.mean` and its tests · covers R1, R2, R3 · check: `python3 -m unittest discover -s tests`

## Validation

- `python3 -m unittest discover -s tests` → OK

## Progress

- 2026-12-06 10:00 S1: done, tests passed

## Outcome

| requirement | evidence | result |
|---|---|---|
| R1 | `tests/test_stats.py` test_mean, test_one_number | pass |
| R2 | `tests/test_stats.py` test_empty_raises | pass |
| R3 | `tests/test_stats.py` test_floats | pass |

Left: nothing.

## Decision log

- `sum()` over a manual loop: shorter and exact for ints.

## Surprises

None.

## Review

Date: 2026-12-06 · Verdict: Pass
Security check: not needed (no input handling)

| # | Severity | Where | Req | Finding |
|---|---|---|---|---|
| F1 | low | `stats.py:4` | R2 | The ValueError message does not say how many numbers were given |
| F2 | low | `tests/test_stats.py:7` | - | test_mean has no negative numbers; fixed by adding them to test_floats |
