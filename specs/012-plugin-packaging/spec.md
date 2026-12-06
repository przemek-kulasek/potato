# Plugin packaging

Status: Done · Created: 2026-12-06 · Approved: 2026-12-06 · Done: 2026-12-06

## Why

Today potato only works inside this repo, because its skills, hooks, workflow and output style live in `.claude/`. Other projects cannot use it without copying files by hand. Packaging it as a Claude Code plugin gives a two-command install, makes `claude plugin eval` possible, and keeps this repo working for development.

## User stories

### US1: Install in two commands (P1)

As a developer with any project, I want to add potato from a marketplace and install it in two commands, so that I can use the flow without copying files.
Why P1: without it nobody else can use potato.

- **Given** a project with no potato files, **when** the user runs the marketplace add command and then the install command, **then** every potato skill, the router, the hooks, the workflow, the agents and the output style are available in that project.

### US2: Short skill names (P1)

As a user, I want skills named `/potato:spec`, `/potato:plan` and so on, with the router as `/potato`, so that commands are short and do not clash with other plugins.
Why P1: the plugin namespace defines how every skill is called.

- **Given** the plugin is installed, **when** the user types `/potato:spec`, **then** the spec skill runs.
- **Given** the plugin is installed, **when** the user types `/potato`, **then** the router runs.

### US3: Set up project files (P1)

As a user, I want a setup step that copies the rules and project settings into my project, so that the parts a plugin cannot carry are in place.
Why P1: rules and `specs/settings.md` are not plugin components, but the flow reads them.

- **Given** the plugin is installed in a project without rules, **when** the user runs the setup step, **then** the rule files and the settings file exist in the project.
- **Given** the project already has a rule file the user edited, **when** the user runs the setup step, **then** that file is left unchanged.

### US4: Run the plugin evaluation (P2)

As the maintainer, I want `claude plugin eval` to run on the plugin, so that I can check its quality.
Why P2: it is a goal of the feature but not needed to install.

- **Given** the plugin folder, **when** the maintainer runs `claude plugin eval`, **then** it runs and reports a result.

### US5: Keep developing in this repo (P2)

As the maintainer, I want this repo to keep working from its own `.claude/` copy, so that I can develop potato with potato.
Why P2: existing workflow must not break.

- **Given** this repo, **when** the maintainer runs `/potato-spec` as before, **then** it works as it does today.

## Requirements

- **R1**: THE SYSTEM SHALL provide a plugin manifest and a marketplace entry in this repo so that `claude plugin marketplace add <repo>` followed by one install command installs potato.
- **R2**: WHEN the plugin is installed, THE SYSTEM SHALL expose every potato skill under the `potato:` namespace with the `potato-` prefix dropped (for example `/potato:spec`).
- **R3**: WHEN the plugin is installed, THE SYSTEM SHALL expose the router as `/potato`.
- **R4**: WHEN the plugin is installed, THE SYSTEM SHALL provide the hooks, the workflow, the agents and the output style that the repo copy provides.
- **R5**: THE SYSTEM SHALL make every skill, hook and workflow find its helper scripts and templates from the plugin location, not from a project path.
- **R6**: WHEN the user runs the setup step, THE SYSTEM SHALL copy the rule files and a default `specs/settings.md` into the project.
- **R7**: IF a target file already exists, THEN THE SYSTEM SHALL leave it unchanged and report that it was skipped.
- **R8**: WHEN the setup step finishes, THE SYSTEM SHALL list which files it copied and which it skipped.
- **R9**: THE SYSTEM SHALL pass `claude plugin validate` on the plugin without errors.
- **R10**: THE SYSTEM SHALL let `claude plugin eval` run on the plugin.
- **R11**: THE SYSTEM SHALL keep the `.claude/` copy in this repo working with its current command names.
- **R12**: THE SYSTEM SHALL keep one source for each skill, so the plugin and the repo copy cannot drift apart.
- **R13**: THE SYSTEM SHALL document the two-command install and the setup step in README.md.

## Edge cases

- Setup run twice: second run copies nothing and reports all files as skipped (R7, R8).
- Plugin installed next to the repo copy of the same skills: both names exist and neither breaks the other (R11).
- Project has no `specs/` folder: setup creates it before writing the settings file (R6).
- A script path cannot be resolved from the plugin location: the skill stops with a clear message naming the missing file (R5).

## Success criteria

- **SC1**: Install from a clean scratch project takes exactly 2 commands and `/potato:spec` runs.
- **SC2**: `claude plugin validate` reports 0 errors.
- **SC3**: `python3 -m py_compile` on all scripts and `node --check` on the workflow pass.
- **SC4**: Running setup twice changes 0 files on the second run.
- **SC5**: 0 skill files exist in two copies that differ.

## Constraints

- Install is two commands: `claude plugin marketplace add <repo>`, then the install command.
- The router keeps the name `/potato`; other skills use short names.
- Python helper scripts stay standard library only.

## Out of scope

- Publishing to a public marketplace.
- Auto-update of copied rules after a plugin upgrade.
- Process evals content (feature 013).

## Decisions

- Packaging: plugin plus repo copy (brief, user's choice).
- Single source for skills: link or generate one from the other so they do not drift (decided by agent at level 3: the brief keeps the repo copy, and two copies would drift).
- Setup never overwrites existing files (decided by agent at level 3: safest, and user edits are kept).
- Setup is a skill in the plugin, run as a command (decided by agent at level 3: plugins cannot copy files at install time).
- Approved by agent at level 3.

## Open questions

None.
