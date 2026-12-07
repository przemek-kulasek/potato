# Tidy

Status: Done · Created: 2026-12-06 · Approved: 2026-12-06 · Done: 2026-12-06

## Why

Projects built with potato drift over time. Code breaks the project's own rules in files no review looked at, dead code piles up, docs name commands and files that no longer exist, and low findings from passed reviews stay open because they never blocked anything. Nobody goes looking for this work. A `potato-tidy` skill finds that drift and opens one small fix folder per problem, so the existing fix path (fix, review, ship) handles each one with a test and evidence. It can run on a schedule, so the cleanup happens without anyone starting it. The idea follows OpenAI's background cleanup agents.

## User stories

### US1: Find drift and open fix folders (P1)

As a developer on a potato project, I want one command that finds drift and opens a fix folder for each problem, so that cleanup goes through the normal fix path instead of being forgotten.
Why P1: this is the feature.

- **Given** a Python file that breaks a line of `.claude/rules/python.md`, **when** I run `/potato-tidy`, **then** a new `specs/NNN-fix-slug/fix.md` with `Status: Draft` names the file, line, rule file and quoted rule.
- **Given** a function that nothing calls and no entry point exposes, **when** tidy runs, **then** a fix folder proposes removing it and names where it is defined.
- **Given** a README that names a command or file that does not exist, **when** tidy runs, **then** a fix folder names the doc line and what is missing.
- **Given** a feature with `Verdict: Pass` and a `low` finding not marked fixed, **when** tidy runs, **then** a fix folder carries that finding and names the source folder and finding number.

### US2: No noise (P1)

As a developer, I want tidy to skip what is already tracked and to open only a few folders per run, so that the board does not fill with duplicates or a flood of tiny fixes.
Why P1: a noisy tidy gets ignored.

- **Given** an open fix folder already covers a problem, **when** tidy runs again, **then** it opens no second folder for it.
- **Given** tidy finds 20 problems, **when** it runs, **then** it opens at most 5 fix folders, most severe first, and lists the rest in its reply.
- **Given** tidy finds nothing, **when** it runs, **then** it writes no files and replies that nothing was found.

### US3: Approve the list at low levels (P1)

As a developer at level 1-2, I want to see the list before folders are created, so that I decide what is worth fixing.
Why P1: the autonomy level gates every potato step.

- **Given** level 2 and 3 problems found, **when** tidy runs, **then** it shows the list and asks which to open before writing anything.
- **Given** level 3, **when** tidy runs, **then** it opens the folders without asking and logs that the agent decided.

### US4: Run on a schedule (P2)

As a developer, I want tidy to run on a schedule, so that drift is found without me starting it.
Why P2: useful once the manual run works.

- **Given** I ask tidy to schedule itself, **when** it sets up the schedule, **then** a Claude Code scheduled task runs `/potato-tidy` weekly by default and I see how to list or delete it.
- **Given** a scheduled run finds problems, **when** it finishes, **then** the new fix folders are on a new branch in a draft pull request, never on the default branch.

## Requirements

- **R1**: WHEN the user runs `/potato-tidy` THE SYSTEM SHALL check the project for four kinds of drift: rule violations, dead code, stale docs and open low review findings.
- **R2**: THE SYSTEM SHALL report a rule violation only for a line that breaks a line of a `.claude/rules/*.md` file whose `paths:` match the file, and SHALL name the rule file and quote the rule.
- **R3**: THE SYSTEM SHALL report code as dead only when it finds no caller, import, export, entry point or config that uses it, and SHALL name what it searched.
- **R4**: THE SYSTEM SHALL report a doc as stale when it names a file, folder, command, script or skill that does not exist in the project.
- **R5**: THE SYSTEM SHALL report a review finding as open when it has severity `low` in a `## Review` table with `Verdict: Pass` and is not marked fixed and not covered by a fix folder.
- **R6**: THE SYSTEM SHALL skip generated and vendored files (`node_modules`, `bin`, `obj`, `dist`, lock files) and anything CLAUDE.md or the linter config allows.
- **R7**: WHEN tidy opens a problem THE SYSTEM SHALL create one `specs/NNN-fix-slug/fix.md` per problem with `Status: Draft`, filled current behaviour, expected behaviour and `file:line`, and `Source: potato-tidy (<kind>)` under Decisions.
- **R8**: IF an existing fix folder that is not Done already covers the same place and problem THEN THE SYSTEM SHALL not open another one.
- **R9**: THE SYSTEM SHALL open at most 5 fix folders per run, highest impact first (open review findings and stale docs, then rule violations, then dead code), and SHALL list the rest in its reply.
- **R10**: WHILE the level is 1 or 2 THE SYSTEM SHALL show the found problems and ask which to open before it writes any file.
- **R11**: WHILE the level is 3 or 4 THE SYSTEM SHALL open the folders without asking and log `decided by agent at level L` in each fix.md.
- **R12**: IF tidy finds no problem THEN THE SYSTEM SHALL write no files and reply that nothing was found.
- **R13**: THE SYSTEM SHALL not change source code, docs or review tables; it only creates fix folders.
- **R14**: WHEN potato-fix is given a Draft fix folder made by tidy THE SYSTEM SHALL continue in that folder instead of creating a new one.
- **R15**: WHEN the user asks tidy to schedule itself THE SYSTEM SHALL set up a Claude Code scheduled task (`/schedule`) that runs `/potato-tidy` weekly unless the user names another interval, and SHALL show how to list and delete it.
- **R16**: WHEN a scheduled run opens fix folders THE SYSTEM SHALL commit them to a new `tidy/<date>` branch and open a draft pull request, and SHALL never commit to the default branch or merge.
- **R17**: IF scheduling is not available THEN THE SYSTEM SHALL say so and how to run `/potato-tidy` by hand, and SHALL not fail the manual run.
- **R18**: THE SYSTEM SHALL end with a one-line reply that names the folders it opened, or `nothing found`, and `Next: /potato`.

## Edge cases

- Same problem in a fix folder that is Done but the problem is back: open a new folder (R8 covers only folders not Done).
- A rule line the project's CLAUDE.md allows: skipped (R6).
- Code used only through reflection, a string name or a config file: not dead when the search finds the name (R3).
- A doc names an external URL: not checked; only project files, commands, scripts and skills count (R4).
- A low finding marked `fixed` or accepted under Review: not open (R5).
- Project without `specs/`: tidy creates it through the fix folder helper (R7).
- More than 5 problems: 5 folders, the rest listed (R9).
- Level 1-2 and the user picks none: no files written (R10, R12).
- Scheduled run with no problems: no branch, no pull request (R12, R16).
- Scheduled run on a repo without a remote or GitHub access: the run reports the cause and creates nothing remote (R16).

## Success criteria

- **SC1**: In a scratch repo seeded with one rule violation, one unused function, one README line naming a missing script and one open low finding, `/potato-tidy` at level 3 opens exactly 4 fix folders, one per problem, each with a `file:line` (pass/fail).
- **SC2**: Running tidy a second time on the same repo opens 0 new folders (pass/fail).
- **SC3**: In a repo with 8 seeded problems, tidy opens 5 folders and lists 3 in its reply (pass/fail).
- **SC4**: `spectool.py next` on each new folder prints `/potato-fix specs/NNN-fix-slug`, and potato-fix continues in that folder (pass/fail).
- **SC5**: At level 2, tidy asks before writing and writes nothing when the user picks none (pass/fail).
- **SC6**: No file outside the new fix folders changes after a manual run (`git status` shows only new folders) (pass/fail).

## Constraints

- Scheduling uses Claude Code's native `/schedule` (brief: scheduled cleanup included).
- Fix folders use the existing `fix.md` format, so `spectool.py` and the board read them unchanged.

## Out of scope

- Fixing the problems inside tidy; potato-fix does that.
- Drift kinds beyond the four in R1 (dependency updates, test coverage, performance).
- External link checking in docs.
- Pushing or opening pull requests from a manual run.
- Schedulers other than Claude Code's `/schedule`.

## Decisions

- Drift kinds: rule violations, dead code, stale docs and open low review findings, as named in the brief (decided by agent at level 3: the brief lists exactly these).
- One fix folder per problem (decided by agent at level 3: the brief says small fix folders, and each needs its own test).
- Cap of 5 folders per run, most impactful first (decided by agent at level 3: keeps the board readable and each run reviewable).
- Duplicates: skip a problem an open fix folder covers; reopen if the covering folder is Done and the problem is back (decided by agent at level 3: avoids noise without hiding regressions).
- Level gate: ask at 1-2, open without asking at 3-4 (decided by agent at level 3: matches how every other potato step uses the level).
- Tidy only writes fix folders, never source changes (decided by agent at level 3: the brief hands each fix to the normal fix path).
- Scheduled runs deliver through a `tidy/<date>` branch and a draft pull request, never the default branch, never merge (decided by agent at level 3: a cloud run has no other way to hand back files, and setting up the schedule is the user's request to push those runs).
- Default interval weekly (decided by agent at level 3: often enough to catch drift, rare enough to avoid noise).
- Approved by agent at level 3.

## Open questions

None.
