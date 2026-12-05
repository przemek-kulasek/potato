# Terse output style

Status: Done · Created: 2026-12-05 · Approved: 2026-12-05 · Done: 2026-12-05

## Why

Agents pad chat replies with greetings, recaps and hedging. That wastes tokens and the reader's time. The caveman project shows the demand, but its own benchmark puts it only about 3% below a plain "answer concisely" prompt, at about 1,160 extra input tokens per request (see `research.md`). potato needs its own short, maintainable style that makes every chat reply straight to the point without making it harder to understand.

## User stories

### US1: Short replies by default (P1)

As a developer using potato, I want replies that start with the answer and stop when it is given, so that I read less and spend fewer tokens.
Why P1: this is the feature.

- **Given** the potato style is active, **when** I ask a question, **then** the first sentence answers it and there is no greeting, recap or closing offer.
- **Given** the potato style is active, **when** the reply contains code, a command, a path or an error, **then** that part is shown exactly as it is.

### US2: Clarity wins where it matters (P1)

As a developer, I want full sentences where a fragment could mislead me, so that short replies never cost me a mistake.
Why P1: a terse style that hides a warning is worse than none.

- **Given** the potato style is active, **when** the reply warns about a security risk or an irreversible action, or asks me a question, **then** it uses full, plain sentences.
- **Given** the potato style is active, **when** the agent writes a file, commit message, spec or code comment, **then** the file follows the normal plain English rules, not the terse chat style.

### US3: Easy to turn on and off (P2)

As a developer, I want the style on by default in potato projects and easy to switch off, so that I control it.
Why P2: the default covers most use.

- **Given** a project with potato installed, **when** I start a session, **then** the potato style is active without any command.
- **Given** the potato style is active, **when** I pick another output style, **then** replies return to that style from the next message.

## Requirements

- **R1**: THE SYSTEM SHALL provide an output style named `potato` that is active by default in projects that install potato.
- **R2**: WHILE the potato style is active THE SYSTEM SHALL start each reply with the answer or result and leave out greetings, preambles, recaps, hedging and closing offers.
- **R3**: WHILE the potato style is active THE SYSTEM SHALL keep code, commands, paths, identifiers, error text, numbers and units exactly as they are.
- **R4**: WHILE the potato style is active THE SYSTEM SHALL keep every negation and condition (not, never, no, only, except, unless).
- **R5**: WHEN a reply warns about security or an irreversible action, asks the user a question, or answers a user who repeats a question THE SYSTEM SHALL use full sentences.
- **R6**: WHILE the potato style is active THE SYSTEM SHALL write files, commit messages and code comments in normal plain English, not in the terse chat style.
- **R7**: WHILE the potato style is active THE SYSTEM SHALL keep Claude Code's built-in software engineering instructions.
- **R8**: WHEN the user selects another output style THE SYSTEM SHALL stop applying the potato style.

## Edge cases

- User asks for a detailed explanation: give it in full, still with no filler (R2 governs padding, not depth).
- Reply is mostly code: no change to the code (R3).
- A skill prescribes its own reply format (for example `Next: /potato-plan ...`): the skill format wins.
- Style file missing or broken: Claude Code falls back to the default style; nothing else breaks.

## Success criteria

- **SC1**: On a fixed set of 8 developer prompts, the median reply word count with the potato style is at most 60% of the default style's, measured once with the same model.
- **SC2**: On the same set, every code block, command and error line in the default reply appears unchanged in the potato reply when the potato reply includes it.
- **SC3**: The style file is at most 40 lines, so it adds few input tokens per request.

## Constraints

- Native Claude Code output style, no hooks or plugins (user's choice).

## Out of scope

- Intensity levels (ultra, wenyan) and token statistics commands.
- Compressing CLAUDE.md, skills or other input files.
- Installing the upstream caveman plugin.

## Decisions

- Own style or upstream caveman: native output style (user's choice, 2026-12-05).
- Files written by agents: stay in plain English (user's choice, 2026-12-05).

## Open questions

None.
