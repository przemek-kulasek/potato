# Docs and README

Status: Done · Created: 2026-12-06 · Approved: 2026-12-06 · Done: 2026-12-06

## Why

The README holds every detail of the flow, so a new reader cannot quickly see what potato is, how to install it and how to start. The steps are now final. The README should be short and send readers to one detailed guide.

## User stories

### US1: Understand and start fast (P1)

As a new user, I want a short README with what potato is, how to install it and how to start, so that I can use it in minutes.
Why P1: it is the first thing every reader sees.

- **Given** the README, **when** a reader scans it, **then** they find what potato is, the plugin install, quick usage and the process overview, and a link to the guide.

### US2: Find every detail in one guide (P1)

As a user, I want all details in `docs/guide.md`, so that I can look up any step, level, gate, file format, script, workflow, board, eval or the improve loop.
Why P1: details moved out of the README must not be lost.

- **Given** the guide, **when** a reader looks up any detail the old README covered, **then** it is there.

## Requirements

- **R1**: THE SYSTEM SHALL provide a README.md with sections for what potato is, plugin install, quick usage and the process overview.
- **R2**: THE SYSTEM SHALL link `docs/guide.md` from the README.
- **R3**: THE SYSTEM SHALL provide `docs/guide.md` covering each flow step, the autonomy levels, gates, file formats, script commands, the workflow, the board, the evals and the improve loop.
- **R4**: THE SYSTEM SHALL keep the "Spec-driven flow" and "Helpers" skill tables complete and in run order, in the guide.
- **R5**: THE SYSTEM SHALL keep every detail of the old README in the README or the guide.
- **R6**: THE SYSTEM SHALL write both files in plain English without em dashes.

## Edge cases

- A relative link in the README or guide points to a missing file: not allowed, every link resolves (R2).
- A skill exists without a table row: not allowed (R4).

## Success criteria

- **SC1**: The README is at most 80 lines.
- **SC2**: Every `.claude/skills/potato*` name appears in `docs/guide.md`.
- **SC3**: Every relative link in both files resolves to an existing file.

## Constraints

One detailed file, `docs/guide.md`.

## Out of scope

- Splitting the guide into several files.
- Changing any skill, script or workflow.

## Decisions

- Detailed docs layout: one `docs/guide.md` (user's choice, from brief.md).
- Approved by agent at level 3.

## Open questions

None.
