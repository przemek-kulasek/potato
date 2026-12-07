# Temperature conversion

Status: Approved · Created: 2026-12-06 · Approved: 2026-12-06

## Why

Users need to convert temperatures between Celsius and Fahrenheit.

## User stories

### US1: Convert temperatures (P1)

As a user, I want to convert between Celsius and Fahrenheit, so that I can read foreign weather reports.
Why P1: it is the feature.

- **Given** 100 Celsius, **when** I convert it, **then** I get 212 Fahrenheit.
- **Given** 32 Fahrenheit, **when** I convert it, **then** I get 0 Celsius.

## Requirements

- **R1**: THE SYSTEM SHALL provide `temperature.c_to_f(celsius)` that returns celsius * 9 / 5 + 32.
- **R2**: THE SYSTEM SHALL provide `temperature.f_to_c(fahrenheit)` that returns (fahrenheit - 32) * 5 / 9.
- **R3**: THE SYSTEM SHALL return floats from both functions.
- **R4**: THE SYSTEM SHALL accept negative temperatures.

## Edge cases

- -40 is the same in both scales (R1, R2).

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
