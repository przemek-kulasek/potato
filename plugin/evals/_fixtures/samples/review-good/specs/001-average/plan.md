# Plan: Average

Status: Approved · Spec: spec.md (approved 2026-12-06) · Created: 2026-12-06 · Approved: 2026-12-06

## Context

- `stats.py`: the module.

## Approach

One function.

## Steps

- [x] **S1**: step 1 · covers R1, R3 · check: `python3 -m unittest discover -s tests`
- [x] **S2**: step 2 · covers R2 · check: `python3 -m unittest discover -s tests`

## Validation

- `python3 -m unittest discover -s tests` → OK

## Progress

None yet.

## Decision log

None.

## Surprises

None.

## Outcome

Delivered mean().

## Review

Date: 2026-12-06 · Verdict: Changes needed
Security check: not needed (no input handling)

| # | Severity | Where | Req | Finding |
|---|---|---|---|---|
| F1 | high | `stats.py:6` | R1 | Off-by-one: the loop starts at index 1, so the first number is skipped and mean([4, 1, 1]) is 0.67 |

