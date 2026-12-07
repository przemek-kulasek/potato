# Mean

Status: Done · Created: 2026-12-06 · Approved: 2026-12-06 · Done: 2026-12-06

## Why

Users need the mean of a list of numbers.

## User stories

### US1: Mean of numbers (P1)

As a user, I want the mean of my numbers, so that I can summarise them.
Why P1: it is the feature.

- **Given** the numbers 4, 1 and 1, **when** I ask for the mean, **then** I get 2.
- **Given** no numbers, **when** I ask for the mean, **then** I get a ValueError.

## Requirements

- **R1**: THE SYSTEM SHALL provide `stats.mean(numbers)` that returns the arithmetic mean of a non-empty list.
- **R2**: IF the list is empty THEN THE SYSTEM SHALL raise ValueError.
- **R3**: THE SYSTEM SHALL accept integers and floats in the list.

## Edge cases

- One number: the mean is that number (R1).

## Success criteria

- **SC1**: `python3 -m unittest discover -s tests` passes.

## Constraints

- Python 3 standard library only.

## Out of scope

- A command line interface.

## Decisions

- None.

## Open questions

None.
