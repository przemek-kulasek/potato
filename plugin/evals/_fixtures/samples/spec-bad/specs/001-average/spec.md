# Average

Status: Approved · Created: 2026-12-06 · Approved: 2026-12-06

## Why

Users need the mean of a list of numbers.

## User stories

### US1: Mean of numbers (P1)

As a user, I want the mean of my numbers, so that I can summarise them.
Why P1: it is the feature.

- **Given** the numbers 1, 2 and 3, **when** I ask for the mean, **then** I get 2.
- **Given** no numbers, **when** I ask for the mean, **then** I get an error.

## Requirements

- **R1**: THE SYSTEM SHALL return the arithmetic mean of a non-empty list of numbers.
- **R2**: IF the list is empty THEN THE SYSTEM SHALL raise ValueError.
- **R3**: THE SYSTEM SHALL accept integers and floats.

## Edge cases

- One number: the mean is that number (R1).

## Success criteria

- **SC1**: The unit tests pass.

## Constraints

- Python 3 standard library only.

## Out of scope

- Median and mode.

## Decisions

- None.

## Open questions

- Should the mean round? [NEEDS CLARIFICATION: rounding]
