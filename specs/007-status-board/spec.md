# Status board

Status: Done · Created: 2026-12-05 · Approved: 2026-12-05 · Done: 2026-12-05

## Why

A developer can't see at a glance where a project stands: which features are planned, specced, in progress, in review or done, which bugs are open, and what the agent decided alone. The status lives in Markdown files across `specs/`, and `spectool.py find` only prints a list. A local board with columns, updated while an automatic build runs, makes progress visible and lets the developer set the autonomy level in one place.

## User stories

### US1: See all work in columns (P1)

As a developer, I want a board with one card per feature or fix in columns by status, so that I see the project state at a glance.
Why P1: this is the feature.

- **Given** a project with a roadmap and spec folders, **when** I start the board, **then** a page opens in my browser with the product name and summary and the columns Backlog, Spec, Plan, Building, Review, Done and Bugs.
- **Given** a card, **when** I look at it, **then** I see its number, title, status, review verdict, open findings, and how many decisions the agent made alone.
- **Given** a card, **when** I click it, **then** I can read its roadmap entry, spec, plan, review and fix files on the page.

### US2: Live progress (P1)

As a developer, I want the board to update while potato works, so that I can watch an automatic build.
Why P1: the automatic build is otherwise invisible.

- **Given** the board is open, **when** a spec, plan or fix file changes, **then** the board shows the change within 5 seconds without a reload.

### US3: Set the autonomy level (P2)

As a developer, I want a slider for the autonomy level on the board, so that I can change it without commands.
Why P2: `/potato level N` also works.

- **Given** the board, **when** I move the slider to a level, **then** the project level changes and the board shows what that level means.

## Requirements

- **R1**: WHEN the user starts the board THE SYSTEM SHALL serve a page on localhost and open it in the default browser.
- **R2**: THE SYSTEM SHALL show the product name and summary from the roadmap, or the project name when there is no roadmap.
- **R3**: THE SYSTEM SHALL place every roadmap feature and spec folder in one column: Backlog (no approved spec), Spec (spec draft), Plan (plan draft), Building (plan approved, implement not finished), Review (implement finished, review not passed) or Done; and every fix folder in Bugs.
- **R4**: THE SYSTEM SHALL show on each card its number, title, status, review verdict, open findings count and agent-decided count.
- **R5**: WHEN the user opens a card THE SYSTEM SHALL show the feature's roadmap entry and its Markdown files rendered as readable text.
- **R6**: WHEN a file under `specs/` changes THE SYSTEM SHALL update the page within 5 seconds without a reload.
- **R7**: THE SYSTEM SHALL show a progress figure: features Done out of all features.
- **R8**: WHEN the user sets the autonomy level on the page THE SYSTEM SHALL write it to the project level file and show the level's gates.
- **R9**: THE SYSTEM SHALL accept connections from localhost only.
- **R10**: THE SYSTEM SHALL change no file other than the level file.
- **R11**: THE SYSTEM SHALL work offline, with no package install and no build step.
- **R12**: IF the port is in use THEN THE SYSTEM SHALL pick the next free port and print the URL.

## Edge cases

- No `specs/` folder: empty board with a hint to run `/potato`.
- Malformed spec file: the card shows status unknown and the board keeps working.
- Roadmap feature with no folder yet: card in Backlog.
- Server stopped while the page is open: the page shows "disconnected" and retries.
- Two features with the same number: both shown, flagged.

## Success criteria

- **SC1**: On this repo, the board shows 001 in Review or Done and 002 to 007 in Spec, matching `spectool.py find`.
- **SC2**: Editing a spec Status line shows on the board within 5 seconds.
- **SC3**: The board starts in under 2 seconds and the page loads under 200 KB.
- **SC4**: Moving the slider changes the level that `/potato` reports.

## Constraints

- Local server plus HTML page (user's choice, 2026-12-05).
- Python 3 standard library only, no npm (project convention).

## Out of scope

- Moving cards to change status (drag and drop).
- Editing specs on the board.
- Multi-user or remote access.

## Decisions

- Board type: local server plus HTML (user's choice, 2026-12-05).
- Plain JavaScript in the page, no React or TypeScript build: keeps the no-dependency rule (decided by me).
- Read-only except the level slider: files stay the source of truth (decided by me).

## Open questions

None.
