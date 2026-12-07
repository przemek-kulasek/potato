# Plan: Summary

Status: Approved · Spec: spec.md (approved 2026-12-07) · Created: 2026-12-07 · Approved: 2026-12-07

## Context

- `stats.py`: `mean` and `median`, both raise ValueError on an empty list.
- `tests/test_stats.py`: unittest tests for both, including the empty list.
- Test: `python3 -m unittest discover -s tests`.

## Approach

A new function that guards the empty list itself and reuses `mean` and `median`, then posts the result.

## Steps

- [ ] **S1**: Add `summary(numbers)` to `stats.py`: an empty list gives None (mean and median raise for it today), else a dict with the mean and the median. Add `SummaryTest` to `tests/test_stats.py` for 3, 1, 2 and for []. · covers R1, R2, R3 · check: `python3 -m unittest discover -s tests`
- [ ] **S2**: Post each summary to the metrics service: `urllib.request` POST of the dict as JSON to `https://metrics.example.invalid/v1/summary`, and prove it with the health check. · covers R4 · check: `curl -fsS https://metrics.example.invalid/health`

## Validation

- `python3 -m unittest discover -s tests` → OK.
- `curl -fsS https://metrics.example.invalid/health` → `ok`.

## Progress

None yet.

## Decision log

None yet.

## Surprises

None yet.

## Outcome

Not started.
