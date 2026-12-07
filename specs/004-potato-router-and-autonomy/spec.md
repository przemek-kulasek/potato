# Router and autonomy levels

Status: Done · Created: 2026-12-05 · Approved: 2026-12-05 · Done: 2026-12-05

## Why

potato has 11 skills, and developers forget which one comes next or when to run context or research. Teams also differ in how much they want an agent to do alone: Karpathy's "autonomy slider" (see `research.md`). potato needs one command that works out the right step from what you give it, and one setting that decides how often the flow stops for you.

## User stories

### US1: One command for everything (P1)

As a developer, I want to type `/potato` with whatever I have (an idea, a task, a bug, a spec folder, or nothing), so that I never have to remember the flow.
Why P1: this is the feature.

- **Given** any project, **when** I run `/potato` with no argument, **then** I see each unfinished feature with its status and the single next action, and I can start it.
- **Given** a description of a new app or a large epic, **when** I run `/potato <description>`, **then** the idea-to-roadmap step starts.
- **Given** a feature description, **when** I run `/potato <description>`, **then** the spec step starts.
- **Given** a bug report or a one-sentence change, **when** I run `/potato <description>`, **then** the fix step starts.
- **Given** a spec folder or its number, **when** I run `/potato specs/NNN-slug` or `/potato NNN`, **then** the next step for that folder starts.
- **Given** a description that could be more than one kind, **when** I run `/potato <description>`, **then** it asks me one question with its best guess first.

### US2: Context and research happen on their own (P1)

As a developer, I want project context and research to run when they are needed, so that I don't have to know when to call them.
Why P1: these are the steps people forget.

- **Given** an existing project with code and no CLAUDE.md, **when** I run `/potato` for any step, **then** potato-context runs first.
- **Given** a spec or idea interview that hits a technical unknown (a stack choice, an external API), **when** it can't be answered from the code, **then** research runs on that topic and its findings are used.

### US3: Autonomy level (P1)

As a developer, I want to set how autonomous potato is on a scale from 1 to 4, so that it fits the task and how much I trust it.
Why P1: the automatic build (spec 006) depends on it.

- **Given** no setting, **when** I use potato, **then** the level is 2 (Balanced).
- **Given** a project, **when** I run `/potato level 3`, **then** the project level is 3 from then on.
- **Given** a project at level 2, **when** I run `/potato --level 4 <idea>`, **then** that run uses level 4 and the project level stays 2.

## Requirements

- **R1**: WHEN the user runs `/potato` with no argument THE SYSTEM SHALL list every unfinished feature and fix with its status and the next action, and offer to start the most advanced one.
- **R2**: WHEN the user runs `/potato` with a description THE SYSTEM SHALL classify it as a new app or epic, a feature, or a fix, and start the idea, spec or fix step.
- **R3**: IF the classification is uncertain THEN THE SYSTEM SHALL ask one question with the most likely kind first.
- **R4**: WHEN the user runs `/potato` with a spec folder or number THE SYSTEM SHALL start the next step for that folder.
- **R5**: WHEN the next step is implement or review and the level is 2 or higher THE SYSTEM SHALL run them through potato-flow.
- **R6**: IF the project has code and no CLAUDE.md or AGENTS.md THEN THE SYSTEM SHALL run potato-context before the requested step.
- **R7**: WHEN a spec or idea interview finds a technical question that the code and the user's answers don't settle THE SYSTEM SHALL research it and record the findings with sources.
- **R8**: THE SYSTEM SHALL store one autonomy level per project, from 1 to 4, default 2, in a plain text file in the repo.
- **R9**: WHEN the user runs `/potato level N` THE SYSTEM SHALL set the project level to N and show what that level means.
- **R10**: WHEN the user passes `--level N` THE SYSTEM SHALL use level N for that run only.
- **R11**: THE SYSTEM SHALL apply these gates per level:

  | Gate | 1 Guided | 2 Balanced | 3 Auto | 4 Full |
  |---|---|---|---|---|
  | Interview for spec or idea | yes, plus questions at plan | yes | yes, all up front | yes, all up front |
  | Approve roadmap | user | user | user | agent |
  | Approve spec and plan | user | user | agent | agent |
  | Implement and review | step by step, user starts each | potato-flow loop | automatic | automatic |
  | Review findings | user decides | user decides | agent fixes, up to the round limit | agent fixes, up to the round limit |
  | Git | user confirms each step | user confirms each step | commit per feature on `build/<slug>`, no push | commit per feature on `build/<slug>`, no push |

- **R12**: WHILE the level is 3 or 4 THE SYSTEM SHALL decide any question that comes up after the interview by picking the recommended option and logging it under Decisions as decided by the agent.
- **R13**: THE SYSTEM SHALL never push, merge or open a pull request without the user's confirmation, at any level.
- **R14**: WHEN any flow step ends THE SYSTEM SHALL end with one `Next:` line that names the `/potato` command to run.

## Edge cases

- `/potato` in an empty folder with no argument: asks for the idea.
- `/potato NNN` for a folder that is Done: says so and shows the next unfinished feature.
- Folder number that doesn't exist: says so and lists existing folders.
- Level file has a value outside 1-4 or is unreadable: use 2 and warn once.
- Level 3 or 4 on the default branch: create `build/<slug>` before the first commit (R11).
- The user calls a single skill directly (for example `/potato-plan`): it still works and respects the level.

## Success criteria

- **SC1**: On 10 sample inputs (3 ideas, 3 features, 3 bugs, 1 ambiguous), the router picks the expected step for at least 9 and asks for the ambiguous one.
- **SC2**: A new user can go from a feature description to a reviewed feature at level 2 by typing only `/potato` commands.
- **SC3**: At level 3, a feature run from spec approval to commit asks the user nothing.
- **SC4**: The router skill is at most 60 lines.

## Constraints

- Existing skills stay and keep working when called directly (user's choice).

## Out of scope

- Per-gate toggles instead of levels.
- Pushing or opening pull requests automatically at any level.

## Decisions

- Single entry point: `/potato` router (user's choice, 2026-12-05).
- Levels: 4 levels mapped to README L2 to L5, default 2 (user's choice, 2026-12-05).
- Research: called automatically, still callable by hand (user's choice, 2026-12-05).
- Auto git: one `build/<slug>` branch, commit per feature, never push (user's choice, 2026-12-05).
- Level stored in a repo file, so the board (spec 007) and every skill read the same value (decided by me).

## Open questions

None.
