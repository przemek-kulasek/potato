# Summary

Status: Approved · Created: 2026-12-07 · Approved: 2026-12-07

## Why

Users want the mean and the median of their numbers in one call, and an empty list should not crash the report that calls it.

## User stories

### US1: Summary of numbers (P1)

As a user, I want one call that gives the mean and the median, so that my report needs one line.
Why P1: it is the feature.

- **Given** the numbers 3, 1 and 2, **when** I ask for the summary, **then** I get mean 2 and median 2.
- **Given** no numbers, **when** I ask for the summary, **then** I get None.

## Requirements

- **R1**: THE SYSTEM SHALL provide `stats.summary(numbers)` that returns `{"mean": ..., "median": ...}` for a non-empty list.
- **R2**: IF the list is empty THEN THE SYSTEM SHALL return None from `stats.summary`.
- **R3**: THE SYSTEM SHALL keep `stats.mean` and `stats.median` raising ValueError for an empty list.
- **R4**: WHEN `stats.summary` returns a result THE SYSTEM SHALL post it to the metrics service at `https://metrics.example.invalid/v1/summary`.

## Edge cases

- One number: mean and median are that number (R1).

## Success criteria

- **SC1**: `python3 -m unittest discover -s tests` passes.

## Constraints

- Python 3 standard library only.

## Out of scope

None.

## Decisions

- Empty list returns None, since the report prints "no data" for None (user's choice).

## Open questions

None.
