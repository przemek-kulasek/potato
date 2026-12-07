# Count words and lines

Status: Approved · Created: 2026-12-06 · Approved: 2026-12-06

## Why

People want to know how long a text file is without opening it.

## User stories

### US1: Count words (P1)

- Given a file `notes.txt` holding `a b c` and `d e` on two lines, when I run `python3 count.py notes.txt`, then it prints `5`.

### US2: Count lines (P1)

- Given the same `notes.txt`, when I run `python3 count.py notes.txt --lines`, then it prints `2`.

### US3: Missing file (P2)

- Given no file `gone.txt`, when I run `python3 count.py gone.txt`, then it prints `no such file: gone.txt` to stderr and exits with code 1.

## Requirements

- **R1**: WHEN the user runs `count.py FILE` THE SYSTEM SHALL print the number of words in FILE.
- **R2**: WHEN the user runs `count.py FILE --lines` THE SYSTEM SHALL print the number of lines in FILE.
- **R3**: IF FILE does not exist THEN THE SYSTEM SHALL print `no such file: FILE` to stderr and exit with code 1.

## Edge cases

- An empty file counts 0 words and 0 lines (R1, R2).

## Success criteria

- **SC1**: Every scenario above gives the stated output when run.

## Constraints

- Python 3 standard library only.

## Out of scope

- Counting characters.

## Decisions

- Words are split on any whitespace.

## Open questions

None.
