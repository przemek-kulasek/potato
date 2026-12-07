# Walking skeleton: local env and observability

Status: Done · Created: 2026-12-05 · Approved: 2026-12-05 · Done: 2026-12-06

## Why

The walking skeleton of a new app sets up the project, a test runner and a start command, but not the local environment the architect chose, and it gives no view of what the running app does. Agents and potato-evaluate then start services by hand, guess when the app is ready, and debug failures without logs. The skeleton should start the app and all its services with one command, write structured logs, and answer a health check, so every later feature is built and checked on a running, observable app. Nothing is deployed.

## User stories

### US1: One command starts the app and its services (P1)

As a developer starting a new app with potato, I want the walking skeleton to set up the local environment from the architecture, so that one command starts the app and every service it needs.
Why P1: every later feature and every evaluation runs the app this way.

- **Given** a new app whose approved `specs/architecture.md` names a local environment and a start command, **when** potato-idea writes the roadmap, **then** feature 1 (the walking skeleton) lists the local environment, structured logging and a health check in its brief.
- **Given** the walking skeleton is planned, **when** the plan is written, **then** it sets up the architecture's local environment and its start command, or logs the departure with the reason.
- **Given** the walking skeleton is built, **when** the developer runs the start command on a clean checkout with the tool installed, **then** the app and its services start.

### US2: Structured logs (P1)

As an agent or developer, I want the app to write structured logs, so that I can see what it did when something fails.
Why P1: agents debug from logs; the brief asks for logging in the skeleton.

- **Given** the skeleton is running, **when** it handles a request or command, **then** it writes one log entry per event with time, level and message in a machine-readable form.

### US3: Health check (P1)

As potato-evaluate or a developer, I want a health check, so that I know when the app is up before I test it.
Why P1: without it the evaluator guesses when the app is ready.

- **Given** the skeleton of an app that runs as a service (web app, API), **when** the health check is called after start, **then** it answers healthy.
- **Given** a dependency the app needs is down, **when** the health check is called, **then** it answers unhealthy and names the failing dependency.
- **Given** CLAUDE.md names a health check, **when** potato-evaluate starts the app, **then** it waits until the health check answers healthy before checking scenarios.

### US4: The facts are in CLAUDE.md (P2)

As an agent in a later session, I want CLAUDE.md to name the start command, the health check and where logs go, so that I don't have to search for them.
Why P2: the skeleton works without it, but every later session pays the search cost.

- **Given** the walking skeleton is built, **when** CLAUDE.md is written through potato-context, **then** it names the start command, the health check and where to read the logs.

## Requirements

- **R1**: WHEN potato-idea writes a roadmap for a new project THE SYSTEM SHALL describe feature 1 (the walking skeleton) as including the local environment from `specs/architecture.md`, structured logging and a health check, in the roadmap template comment and in its `brief.md`.
- **R2**: WHEN potato-plan plans the walking skeleton and an approved `specs/architecture.md` exists THE SYSTEM SHALL include steps that set up the architecture's local environment so its one start command starts the app and its services.
- **R3**: IF no approved `specs/architecture.md` exists when the walking skeleton is planned THEN THE SYSTEM SHALL pick the simplest local environment that starts the app and its services with one command and log the choice in the plan's Decision log.
- **R4**: THE SYSTEM SHALL make the walking skeleton write logs as one structured entry per event with at least time, level and message, to standard output or standard error.
- **R5**: WHERE the app runs as a service THE SYSTEM SHALL make the walking skeleton expose a health check that answers healthy when the app and its services are ready.
- **R6**: IF a service the app needs is not reachable THEN the health check SHALL answer unhealthy and name the failing service.
- **R7**: WHERE the app does not run as a service (CLI, library, script) THE SYSTEM SHALL skip the health check and record that in the plan's Decision log.
- **R8**: WHEN the walking skeleton is built THE SYSTEM SHALL record the start command, the health check (if any) and where to read the logs in CLAUDE.md.
- **R9**: WHEN potato-evaluate starts the app and CLAUDE.md names a health check THE SYSTEM SHALL wait until the health check answers healthy, up to a time limit, before checking scenarios.
- **R10**: IF the health check does not answer healthy within the time limit THEN potato-evaluate SHALL record a failed scenario with the health check answer and the last log lines.
- **R11**: THE SYSTEM SHALL never deploy the skeleton, create cloud resources or call a hosting provider's API.
- **R12**: WHERE potato-idea runs in epic mode (existing repo) THE SYSTEM SHALL not add a walking skeleton or these steps.

## Edge cases

- The local environment tool (for example Docker) is not installed: the start command fails; potato-evaluate records it as a failed scenario with the error (R10, existing step 4 of potato-evaluate).
- App with no services besides itself: the local environment may be the plain start command; the health check still answers healthy (R2, R5).
- CLI app: no health check, logs to standard error, decision logged (R4, R7).
- Health check never turns healthy: evaluate stops waiting at the limit and records the failure with the last log lines (R10).
- CLAUDE.md names no health check: potato-evaluate works as it does today (R9).
- Roadmap for an existing repo (epic mode): no skeleton, nothing changes (R12).

## Success criteria

- **SC1**: For a small sample web app idea, the walking skeleton brief lists the local environment, structured logging and the health check (pass/fail).
- **SC2**: In the built sample skeleton, the start command from CLAUDE.md starts the app and the health check answers healthy within 60 seconds.
- **SC3**: Every log line the sample skeleton writes for one request parses as a structured entry with time, level and message.
- **SC4**: The changed skills stay within their current length plus 5 lines each.

## Constraints

- No deploy; local environment only (user's choice in the roadmap).
- Structured logging and a health check in the skeleton (user's choice in the roadmap).
- The local environment is the one named by potato-architect (roadmap decision).
- Plain Markdown that any agent can read (potato convention).

## Out of scope

- Deploying, provisioning or creating cloud resources.
- Metrics, tracing, dashboards or log shipping.
- Adding logging or a health check to existing repos or epics.
- Changing how potato-architect chooses the local environment.

## Decisions

- Log format: one structured entry per event (for example JSON lines) with time, level and message, to standard output or standard error (decided by agent at level 3: machine-readable for agents, works with every local environment tool without extra setup).
- Health check only for apps that run as a service; CLI, library and script skip it and log why (decided by agent at level 3: a health check has no meaning for a process that exits).
- Health check names the failing service when unhealthy (decided by agent at level 3: the evaluator and agents need the cause, not only the status).
- potato-evaluate waits on the health check with a time limit and records the last log lines on failure (decided by agent at level 3: this is what the brief means by "so agents and the evaluator can see what the app does").
- No architecture file: the plan picks the simplest one-command local environment and logs it (decided by agent at level 3: keeps the skeleton working when the architect was skipped).
- CLAUDE.md records start command, health check and log location (decided by agent at level 3: later sessions read CLAUDE.md first; potato-evaluate reads the start command there).
- Epic mode unchanged (decided by agent at level 3: the roadmap scopes this to the new-app skeleton).
- Approved by agent at level 3.

## Open questions

None.
