# Withdraw

Status: Approved · Created: 2026-12-06 · Approved: 2026-12-06

## Why

Account holders take money out of an account, and the balance must never go below zero.

## User stories

### US1: Withdraw money (P1)

As an account holder, I want to withdraw money, so that I can pay for things.
Why P1: it is the feature.

- **Given** a balance of 100, **when** I withdraw 30, **then** the balance is 70.
- **Given** a balance of 100, **when** I withdraw 150, **then** I get a ValueError and the balance stays 100.

## Requirements

- **R1**: THE SYSTEM SHALL provide `bank.withdraw(balance, amount)` that returns balance minus amount.
- **R2**: IF amount is zero or negative THEN THE SYSTEM SHALL raise ValueError.
- **R3**: IF amount is greater than balance THEN THE SYSTEM SHALL raise ValueError.
- **R4**: THE SYSTEM SHALL never return a negative balance.

## Edge cases

- Withdraw the whole balance: the result is 0 (R1, R4).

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
