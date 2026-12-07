# Architect

Status: Done · Created: 2026-12-05 · Approved: 2026-12-05 · Done: 2026-12-05

## Why

potato-idea picks a stack, but nobody designs the whole system before the features are built. Each plan then decides components, data model, hosting and the local environment on its own, so features drift apart and a new app can end up hard or expensive to run. A developer needs one step that compares a few whole-system options, picks one that is easy and cheap to host and to run locally, and writes it down once. For an existing repo the same file records the current architecture, so every plan follows it.

## User stories

### US1: Compare architectures for a new app (P1)

As a developer with an approved roadmap for a new app, I want potato to compare 2-3 architectures in a scored table and pick one, so that every feature is built on the same design that is easy and cheap to run.
Why P1: the walking skeleton (feature 8) and every plan depend on this choice.

- **Given** a new app with an approved roadmap, **when** the architect step runs, **then** it writes `specs/architecture.md` with 2-3 options, each scored on stack, components, data model, hosting, ease of running and hosting, cost, and local environment, and names the chosen option with reasons.
- **Given** an option, **when** it is scored, **then** its hosting and cost claims cite a source.
- **Given** stack or hosting decisions already in the roadmap, **when** options are drafted, **then** every option keeps them and the architect does not ask about them again.

### US2: Record the architecture of an existing repo (P1)

As a developer in an existing project, I want potato to record the current architecture once, so that plans follow what is already there.
Why P1: most use is in existing projects.

- **Given** a repo with code and no `specs/architecture.md`, **when** the architect step runs, **then** it reads the code and CLAUDE.md and writes the current stack, components, data model, hosting and local environment, without a comparison table.
- **Given** a fact the code and CLAUDE.md don't show (for example the host), **when** the file is drafted, **then** it is asked, or at level 3-4 marked as unknown and logged.

### US3: Plans follow the architecture (P1)

As a developer, I want every plan to read the architecture, so that features don't drift from it.
Why P1: the file has no value if plans ignore it.

- **Given** an approved `specs/architecture.md`, **when** potato-plan runs, **then** the plan follows it and names any step that departs from it in its Decision log with the reason.
- **Given** no `specs/architecture.md`, **when** potato-plan runs, **then** it works as it does today.

### US4: Run at the right time (P2)

As a developer, I want the router to run the architect after potato-idea for a new app or an epic, and I want to run it by hand, so that I don't have to remember it.
Why P2: it can be run by hand from the start.

- **Given** potato-idea has just finished, **when** the router picks the next step and `specs/architecture.md` is missing or not approved, **then** the next step is the architect.
- **Given** an approved `specs/architecture.md` and an epic that changes it, **when** the architect runs, **then** it updates the file, sets it back to Draft, and asks for approval again.

### US5: Approve the architecture (P1)

As a developer, I want to approve the chosen architecture before anything is built, so that I steer the main technical decision.
Why P1: it is as hard to undo as the roadmap.

- **Given** level 1-3, **when** the file is complete, **then** I am asked to approve it or request changes.
- **Given** level 4, **when** the file is complete, **then** the agent approves it and logs that it did.

## Requirements

- **R1**: WHERE the project is new THE SYSTEM SHALL write `specs/architecture.md` with 2 or 3 architecture options in one comparison table.
- **R2**: THE SYSTEM SHALL score each option from 1 to 5 on stack, components, data model, hosting, ease of running and hosting, cost, and local environment.
- **R3**: THE SYSTEM SHALL count the scores for ease of running and hosting and for cost twice in each option's total.
- **R4**: THE SYSTEM SHALL pick the option with the highest total, or explain in one line why it picks another, and record the choice with its reasons.
- **R5**: THE SYSTEM SHALL describe the chosen option's stack, components, data model, host, local environment and estimated monthly hosting cost for a small user base.
- **R6**: THE SYSTEM SHALL cite a source for every hosting and cost claim.
- **R7**: THE SYSTEM SHALL keep the stack and hosting decisions already in `specs/roadmap.md` fixed in every option and not ask about them again.
- **R8**: WHERE the repo already has code THE SYSTEM SHALL record the current architecture from the code and CLAUDE.md, without a comparison table.
- **R9**: IF a fact the file needs is not in the code, CLAUDE.md or roadmap THEN THE SYSTEM SHALL ask the user (one round of at most 4 questions, recommended option first), or at level 3-4 pick the recommended option and log it as decided by agent.
- **R10**: THE SYSTEM SHALL name one local environment for the app (for example Docker Compose or .NET Aspire) and the one command that starts the app and its services.
- **R11**: THE SYSTEM SHALL never deploy, create cloud resources or call a hosting provider's API.
- **R12**: WHILE the level is 1 to 3 THE SYSTEM SHALL ask the user to approve the architecture or request changes.
- **R13**: WHILE the level is 4 THE SYSTEM SHALL approve the architecture itself and log that it did.
- **R14**: WHEN the architect runs and `specs/architecture.md` exists THE SYSTEM SHALL update the file, keep what is unchanged, set it to `Status: Draft`, and approve it again.
- **R15**: WHEN potato-plan runs and an approved `specs/architecture.md` exists THE SYSTEM SHALL read it and log every departure from it in the plan's Decision log with the reason.
- **R16**: WHEN potato-idea has finished for a new app or an epic and `specs/architecture.md` is missing or not approved THE SYSTEM SHALL make the architect the router's next step.
- **R17**: THE SYSTEM SHALL let the user run the architect by hand as a skill named `potato-architect`.
- **R18**: WHEN the architecture is approved THE SYSTEM SHALL end with one line naming the file and the next step.

## Edge cases

- Only one realistic option (for example the roadmap fixes stack and host): show it alone, say why there are no alternatives, and still score it (R1, R4).
- Two options tie on total: pick the one with the higher ease of running and hosting score; still tied, the lower cost (R4).
- No free or cheap host fits the app: say so, pick the cheapest that fits, and cite the price (R5, R6).
- Repo has no code and no roadmap: ask for the idea or point to `/potato <idea>` and stop.
- Existing repo whose host is unknown and the level is 3-4: write "unknown" for the host and log it under Decisions (R9).
- Plan for a feature that needs a different database or service: the plan logs the departure; the architecture file is not changed by the plan (R15).
- User runs the architect by hand on an approved file with nothing to change: report that it is up to date and keep it approved.

## Success criteria

- **SC1**: For a small sample idea (a CLI tool or a small web app), `specs/architecture.md` has 2-3 options with all 7 criteria scored, a cited monthly cost and one start command for the local environment.
- **SC2**: For this repo (potato), the file records the current architecture with no comparison table and asks no question at level 3.
- **SC3**: A plan written after the file is approved mentions the architecture's local environment and data model, or logs why it departs.
- **SC4**: The skill is at most 60 lines plus a template, and `specs/architecture.md` reads in under 3 minutes.

## Constraints

- A separate `potato-architect` skill, not part of potato-idea (user's choice in the roadmap).
- Decide and document the host only, never deploy (user's choice in the roadmap).
- Favour easy and cheap hosting (user's request in the roadmap).
- Plain Markdown that any agent can read (potato convention).

## Out of scope

- Deploying, provisioning or creating cloud resources.
- Setting up the local environment itself (feature 8, walking skeleton).
- Showing the architecture on the board.
- Diagrams beyond plain text or Markdown tables.
- Running the architect inside `/potato-flow` build mode.

## Decisions

- Score scale: 1 to 5 per criterion, with ease of running and hosting and cost counted twice (decided by agent at level 3: the brief asks to favour easy and cheap hosting; a weight makes that visible in the total).
- Approval: user at level 1-3, agent at level 4, the same as the roadmap (decided by agent at level 3: the architecture is as hard to undo as the roadmap and the user is present after potato-idea).
- Roadmap decisions are fixed inputs (decided by agent at level 3: avoids asking the same question twice).
- Existing repo: record only, no comparison (decided by agent at level 3: the brief says "records the current architecture once").
- Plan departures are logged in the plan, not written back to the architecture (decided by agent at level 3: one owner per file; a real change goes through the architect again).
- Cost estimate: monthly, for a small user base, with a source (decided by agent at level 3: makes the cost criterion checkable).
- Build mode does not run the architect (decided by agent at level 3: the router runs it right after potato-idea while the user is present, before the build starts).
- Approved by agent at level 3.

## Open questions

None.
