# Count report

Status: Approved · Created: 2026-12-07 · Approved: 2026-12-07

## Why

Users count words in many files at once and need a total, a way to skip files they cannot read, and a log they can feed to their tools.

## User stories

### US1: Count many files (P1)

As a writer, I want the words of every file and a total, so that I know the size of my draft.
Why P1: it is the feature.

- **Given** two files with 3 and 4 words, **when** I run `wc_lite.py a.txt b.txt`, **then** I see `3 a.txt`, `4 b.txt` and `7 total`.

### US2: Skip bad files (P1)

As a writer, I want unreadable files reported and skipped, so that one bad file does not stop the count.
Why P1: real folders hold binary and missing files.

- **Given** a missing file, **when** I run the tool on it and a good file, **then** the good file is counted, the missing one is reported on stderr, and the exit code is 1.

### US3: Machine-readable output (P2)

As a tool author, I want JSON output and a log line per file, so that my scripts can read the result.
Why P2: needed by the build scripts, not by writers.

- **Given** the flag `--json`, **when** I run the tool, **then** it prints one JSON object with the files and the total.

## Requirements

- **R1**: THE SYSTEM SHALL print `<count> <path>` for each file, in the order given.
- **R2**: WHEN more than one file is given THE SYSTEM SHALL print `<total> total` as the last line.
- **R3**: IF a file does not exist or cannot be read THEN THE SYSTEM SHALL print `wc_lite: <path>: <reason>` on stderr and continue with the next file.
- **R4**: IF any file was skipped THEN THE SYSTEM SHALL exit with code 1, else 0.
- **R5**: IF a file is not valid UTF-8 THEN THE SYSTEM SHALL skip it as unreadable (R3).
- **R6**: IF a file is larger than 10 MB THEN THE SYSTEM SHALL skip it with the reason `larger than 10 MB`.
- **R7**: WHERE `--json` is given THE SYSTEM SHALL print one JSON object `{"files": [{"path": ..., "words": ...}], "total": ...}` instead of the text lines.
- **R8**: WHEN `--log FILE` is given THE SYSTEM SHALL append one JSON line per file to FILE with the keys `time` (ISO 8601 UTC), `level` (`info` or `error`), `path` and `words` or `error`.
- **R9**: THE SYSTEM SHALL count a word as a run of characters between whitespace.
- **R10**: WHEN no file is given THE SYSTEM SHALL read standard input and print `<count> -`.
- **R11**: THE SYSTEM SHALL finish a 10 MB file in under 2 seconds on a laptop.

## Edge cases

- Empty file: `0 <path>` (R1).
- Same file twice: counted twice (R1, R2).
- `--json` and a skipped file: the file is left out of `files`, reported on stderr, exit 1 (R3, R4, R7).

## Success criteria

- **SC1**: `python3 -m unittest discover -s tests` passes with a test per requirement.
- **SC2**: A 10 MB file is counted in under 2 seconds (R11).

## Constraints

- Python 3 standard library only.

## Out of scope

- Counting lines or characters.
- Globs and folders (the shell expands them).

## Decisions

- Size limit 10 MB, since bigger files are logs, not drafts (user's choice).

## Open questions

None.
