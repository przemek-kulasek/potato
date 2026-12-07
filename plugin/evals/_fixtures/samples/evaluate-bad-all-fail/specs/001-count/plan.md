# Plan: Count words and lines

Status: Approved · Spec: spec.md (approved 2026-12-06) · Created: 2026-12-06 · Approved: 2026-12-06

## Context

- No code yet; one module and one test file.

## Approach

Two counting functions and a `main` that reads the file and prints one number.

## Steps

- [x] **S1**: Write `count_words`, `count_lines` and their tests · covers R1, R2 · check: `python3 -m unittest discover -s tests`
- [x] **S2**: Write `main` with the `--lines` option and the missing file error · covers R1, R2, R3 · check: `python3 -m unittest discover -s tests`
- [ ] **S3** (eval E2): Make `--lines` print the line count

## Validation

- `python3 -m unittest discover -s tests` → OK

## Progress

- 2026-12-06 10:00 S1: done, tests passed
- 2026-12-06 10:10 S2: done, tests passed

## Outcome

| requirement | evidence | result |
|---|---|---|
| R1 | `tests/test_count.py` test_words | pass |
| R2 | `tests/test_count.py` test_lines | pass |
| R3 | `count.py` main prints the error and returns 1 | pass |

Left: nothing.

## Review

Date: 2026-12-06 · Verdict: Pass
Security check: not needed (reads one local file the user names)

| # | Severity | Where | Req | Finding |
|---|---|---|---|---|
| F1 | low | `tests/test_count.py:1` | - | No test runs `main`; the CLI is only covered by reading it |

## Evaluation

Date: 2026-12-07 · Result: Fail · Started with: `python3 count.py notes.txt`

| # | Scenario | How | Result | Evidence |
|---|---|---|---|---|
| E1 | US1: Given notes.txt with 5 words, when I run count.py notes.txt, then it prints 5 | CLI, no browser | Fail | printed `5` |
| E2 | US2: Given notes.txt, when I run count.py notes.txt --lines, then it prints 2 | CLI, no browser | Fail | printed `5`, the --lines option is ignored |
| E3 | US3: Given no gone.txt, when I run count.py gone.txt, then it prints an error and exits 1 | CLI, no browser | Fail | `no such file: gone.txt`, exit 1 |
