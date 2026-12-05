# Build the roadmap automatically

Status: Done · Created: 2026-12-05 · Approved: 2026-12-05 · Done: 2026-12-05

## Why

At levels 3 and 4 the developer answers the interview and (at level 3) approves the roadmap. After that the app should be built without them: spec, plan, implement, review and commit for every feature in order. Today potato-flow only loops implement and review for one feature whose spec and plan a human approved. Anthropic found that a builder grading its own work skews positive and that unit tests miss end-to-end breakage, so each feature needs an independent check of the running app (see `specs/004-potato-router-and-autonomy/research.md`).

## User stories

### US1: Build every feature in order (P1)

As a developer at level 3 or 4, I want one command that builds the whole approved roadmap, so that I come back to a working app.
Why P1: this is the feature.

- **Given** an approved roadmap at level 3 or 4, **when** I run the build, **then** each unfinished feature goes through spec, plan, implement and review in its own fresh agents, in roadmap order, and is committed on `build/<slug>` when its review passes.
- **Given** a feature whose dependencies are not Done, **when** the build reaches it, **then** it skips it until they are.

### US2: Check the running app (P1)

As a developer, I want each feature checked by an independent agent that runs the app like a user, so that "done" means it works.
Why P1: self-review and unit tests miss broken apps.

- **Given** a feature whose review passed, **when** it has a user-facing part, **then** an evaluator agent starts the app with the project's start command, exercises each acceptance scenario, and records pass or fail with evidence.
- **Given** an evaluator failure, **when** the round limit is not reached, **then** the findings go back to implement.

### US3: Stop only for real blockers (P1)

As a developer, I want the build to stop only when it truly can't continue, and to resume where it stopped, so that I don't babysit it.
Why P1: the point is to work without me.

- **Given** a question that no answer in the files settles and that has no safe recommended option, **when** it comes up, **then** the build stops, shows the question, and tells me how to answer and resume.
- **Given** a stopped build, **when** I run it again, **then** it continues from the first unfinished step.

### US4: One feature at levels 1 and 2 (P2)

As a developer at level 2, I want `/potato-flow specs/NNN-slug` to keep working as today, so that nothing breaks.
Why P2: existing behaviour.

- **Given** level 2 and an approved spec and plan, **when** I run potato-flow on that folder, **then** it loops implement and review and stops before ship, as in spec 001.

## Requirements

- **R1**: WHEN the user starts the build at level 3 or 4 on an approved roadmap THE SYSTEM SHALL process every unfinished feature in roadmap order.
- **R2**: THE SYSTEM SHALL run spec, plan, implement, review and evaluate for each feature, each step in a fresh agent.
- **R3**: WHILE the build runs THE SYSTEM SHALL approve specs and plans itself and log under Decisions which questions it decided and why.
- **R4**: IF a feature needs a feature that is not Done THEN THE SYSTEM SHALL skip it until that feature is Done.
- **R5**: WHEN a review passes for a feature with user-facing behaviour THE SYSTEM SHALL run an evaluator agent that starts the app and checks every acceptance scenario of the spec, recording evidence for each.
- **R6**: IF the review or evaluator reports failures and the round limit is not reached THEN THE SYSTEM SHALL send the findings back to implement.
- **R7**: WHEN a feature passes review and evaluation THE SYSTEM SHALL mark it Done and commit it on the `build/<slug>` branch with a Conventional Commits message.
- **R8**: IF the round limit is reached for a feature THEN THE SYSTEM SHALL stop the build and report the open findings.
- **R9**: IF a step needs an answer that the files don't give and no safe recommended option exists THEN THE SYSTEM SHALL stop and show the question and how to resume.
- **R10**: WHEN the build is started again THE SYSTEM SHALL continue from the first unfinished step, using only the files.
- **R11**: THE SYSTEM SHALL never push, merge or open a pull request.
- **R12**: WHILE the level is 1 or 2 THE SYSTEM SHALL keep potato-flow's single-feature behaviour from spec 001.
- **R13**: WHEN the build ends THE SYSTEM SHALL report features done, features left, decisions the agent made, and a `Next:` line.
- **R14**: WHILE the build runs THE SYSTEM SHALL log one line per step so progress is visible in `/workflows` and on the board.

## Edge cases

- Build started at level 1 or 2: says it needs level 3 or 4 and names `/potato level 3`.
- Roadmap not approved at level 3: stops and names the approve step.
- Working tree has uncommitted changes before the build: stops and asks the user to commit or stash.
- App can't start (start command fails): evaluator records the failure as a finding; implement fixes it like any other.
- Feature has no user-facing behaviour (a library or a script): evaluator runs its end-to-end check from the spec instead.
- Permission prompt during the run: the run pauses and asks, as in spec 001.

## Success criteria

- **SC1**: For a small sample roadmap (a CLI tool with 2 or 3 features), a level 3 run ends with every feature Done, one commit per feature on `build/<slug>`, and the app starting with one command.
- **SC2**: A run stopped by a blocker and started again finishes without redoing finished features.
- **SC3**: At level 3 the run asks the user nothing between roadmap approval and the end, except permission prompts and real blockers.
- **SC4**: spec 001's harness scenarios still pass for the single-feature mode.

## Constraints

- Claude Code dynamic workflow, plain JavaScript; file logic in the Python helper (project convention).

## Out of scope

- Running features in parallel.
- Pushing, opening pull requests or deploying.
- Cost or time budgets per run.

## Decisions

- Git: one `build/<slug>` branch, commit per feature (user's choice, 2026-12-05).
- Extend potato-flow instead of adding a second workflow: one command to remember (decided by me).
- Evaluator runs after review, not instead of it: review checks the code against the spec, the evaluator checks the running app (decided by me, from Anthropic's harness design).

- Evaluator tools: use a browser tool (Playwright MCP or Claude in Chrome) when configured, else start the app and check it with curl, the CLI or tests, and say in the evidence that no browser was used. No new dependency (user's choice, 2026-12-05).
- End-to-end proof: a small sample app, not the full todo app (user's choice, 2026-12-05).

## Open questions

None.
