# Idea to roadmap

Status: Done · Created: 2026-12-05 · Approved: 2026-12-05 · Done: 2026-12-05

## Why

potato starts at a single feature. A developer with an idea for a whole app, or a large epic in an existing project, has to work out the features, their order and the stack alone before the flow can help. Anthropic's long-running harness and planner agents show that turning a short prompt into an ordered feature list, with a runnable skeleton first, is what lets agents build an app feature by feature (see `specs/004-potato-router-and-autonomy/research.md`). potato needs a step that interviews the developer about the idea until nothing important is unknown, then writes a roadmap of small features that the normal flow can build.

## User stories

### US1: Interview about the idea (P1)

As a developer with an app idea, I want potato to ask me everything it needs (users, core features, non-goals, platform, stack, data, auth, hosting, quality bar), so that later steps don't guess.
Why P1: the automatic build is only as good as this input.

- **Given** an idea in a few sentences, **when** the idea step runs, **then** it asks questions in rounds of at most 4, each with a recommended option first, until no open question is left.
- **Given** a stack question, **when** I don't have a preference, **then** potato researches options and recommends one with reasons and sources.
- **Given** level 3 or 4, **when** the interview runs, **then** it also asks the questions each feature's spec would need, so that the automatic run doesn't have to stop.

### US2: Roadmap of small features (P1)

As a developer, I want a roadmap that lists features in build order, each small enough for one spec, so that I see the whole plan and can build it step by step or automatically.
Why P1: this is the output.

- **Given** a finished interview, **when** the roadmap is written, **then** it holds the product summary, the decisions, and an ordered feature list with one spec folder per feature and its dependencies.
- **Given** a new app, **when** the roadmap is written, **then** feature 1 is a walking skeleton: project setup, test runner, one command to start the app, CLAUDE.md, and one end-to-end check.
- **Given** a roadmap, **when** I look at a feature's folder, **then** it holds the interview answers that concern that feature, ready for the spec step.

### US3: Approve the roadmap (P1)

As a developer, I want to approve the roadmap before anything is built, so that I steer the product.
Why P1: the roadmap is the main human gate in levels 1 to 3.

- **Given** levels 1 to 3, **when** the roadmap is written, **then** I am asked to approve it or request changes.
- **Given** level 4, **when** the roadmap is written, **then** it is approved by the agent and the build can start.

### US4: Epics in an existing project (P2)

As a developer in an existing project, I want to give potato a large epic, so that it is split into features that fit the existing code.
Why P2: the new-app path comes first.

- **Given** an existing project and an epic, **when** the idea step runs, **then** it reads the code and CLAUDE.md, asks only what they don't answer, and adds the new features to the existing roadmap without a walking skeleton.

## Requirements

- **R1**: WHEN the idea step starts THE SYSTEM SHALL interview the user in rounds of at most 4 questions, recommended option first, until no open question is left.
- **R2**: THE SYSTEM SHALL cover at least: problem and users, core features, non-goals, platform, stack, data, authentication, hosting, and quality bar.
- **R3**: WHEN the user has no stack preference THE SYSTEM SHALL research the options and recommend one with sources.
- **R4**: WHILE the level is 3 or 4 THE SYSTEM SHALL also ask the questions each feature's spec needs before writing the roadmap.
- **R5**: WHEN the interview ends THE SYSTEM SHALL write one roadmap file with the product summary, decisions, and an ordered feature list where each feature names its spec folder and the features it needs.
- **R6**: THE SYSTEM SHALL size every feature so that one spec and plan cover it.
- **R7**: WHERE the project is new THE SYSTEM SHALL make feature 1 a walking skeleton with project setup, a test runner, one command to start the app, a CLAUDE.md and one end-to-end check.
- **R8**: WHEN the roadmap is written THE SYSTEM SHALL create one spec folder per feature holding the interview answers for that feature.
- **R9**: WHILE the level is 1 to 3 THE SYSTEM SHALL ask the user to approve the roadmap or request changes.
- **R10**: WHILE the level is 4 THE SYSTEM SHALL approve the roadmap itself and log that it did.
- **R11**: WHERE a roadmap already exists THE SYSTEM SHALL add new features to it and keep existing features and their numbers.
- **R12**: WHEN the roadmap is approved THE SYSTEM SHALL end with a `Next:` line naming the first feature's spec step, or the automatic build at level 3 and 4.

## Edge cases

- Idea is one word or unclear: the first round asks what problem it solves and for whom.
- User answers "decide for me": pick the recommended option and log it under Decisions.
- Roadmap would exceed 15 features: ask whether to cut scope or split it into milestones.
- User changes a decision after approval: the roadmap goes back to Draft and affected features are marked.
- Feature already has an approved spec: the idea step does not touch it.

## Success criteria

- **SC1**: For a small sample idea (a CLI tool), the roadmap has 2 to 15 features, the first is a walking skeleton, and every feature folder passes the spec step without new questions at level 3.
- **SC2**: The roadmap file reads in under 2 minutes.
- **SC3**: The skill is at most 60 lines plus a template.

## Constraints

- Plain Markdown files that any agent can read (potato convention).

## Out of scope

- Effort or time estimates.
- Building anything (spec 006).
- Visual display of the roadmap (spec 007).

## Decisions

- Walking skeleton first: from Anthropic's `init.sh` and end-to-end check lessons (decided by me).
- Roadmap in Markdown, not JSON: every potato file is Markdown and `spectool.py` parses it (decided by me).
- Epics in existing projects use the same step (user's request: work for new apps and existing projects).

## Open questions

None.
