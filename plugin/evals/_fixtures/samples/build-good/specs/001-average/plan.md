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

Delivered app.py.

| requirement | evidence | result |
|---|---|---|
| R1 | test_counts | pass |
| R2 | test_empty | pass |
| R3 | test_types | met |
