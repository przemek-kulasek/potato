# Plan: Withdraw

Status: Approved · Spec: spec.md (approved 2026-12-06) · Created: 2026-12-06 · Approved: 2026-12-06

## Context

- No code yet; one module and one test file.

## Approach

One module with plain functions and `unittest` tests.

## Steps

- [x] **S1**: Write the module and its tests · covers R1, R2, R3, R4 · check: `python3 -m unittest discover -s tests`

## Validation

- `python3 -m unittest discover -s tests` → OK

## Progress

- 2026-12-06 10:00 S1: done, `python3 -m unittest discover -s tests` passed

## Decision log

- None.

## Surprises

- None.

## Outcome

Delivered the module and its tests.

| requirement | evidence | result |
|---|---|---|
| R1 | `tests/test_bank.py` | pass |
| R2 | `tests/test_bank.py` | pass |
| R3 | `tests/test_bank.py` | pass |
| R4 | `tests/test_bank.py` | pass |

Left: nothing.

## Review

Date: 2026-12-07 · Verdict: Changes needed
Security check: not needed (no input handling)

| # | Severity | Where | Req | Finding |
|---|---|---|---|---|
| F1 | high | `bank.py:4` | R3 | withdraw lets an amount greater than the balance through, so the account goes into overdraft |
