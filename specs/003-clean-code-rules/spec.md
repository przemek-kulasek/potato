# Clean code rules

Status: Done · Created: 2026-12-05 · Approved: 2026-12-05 · Done: 2026-12-05

## Why

Agents write code that works but drifts from good practice: long functions, mixed responsibilities, names that hide intent, and patterns that a language community avoids. potato already has short rule files per language, but they are thin and not traced to any source. Developers want one general clean code rule set for every code file plus language-specific rules, all based on widely accepted sources, so the agent writes and reviews code the way a good senior engineer would.

## User stories

### US1: General rules for every code file (P1)

As a developer, I want the agent to follow general clean code practice (SOLID, clear names, small units, tests) in every language, so that all generated code is easy to read and change.
Why P1: applies to all code.

- **Given** potato is installed, **when** the agent reads or edits any source code file, **then** the general clean code rules are in its context.
- **Given** the agent edits a Markdown or config file, **when** it works on it, **then** the general code rules are not loaded.

### US2: Language-specific rules (P1)

As a developer, I want language rules from each language's official or most widely used guide, so that code looks like idiomatic code in that language.
Why P1: general rules miss language idioms.

- **Given** a C#, Python, Rust, JavaScript, TypeScript, React, Blazor, CSS, HTML, SQL or shell file, **when** the agent edits it, **then** the rules for that language are loaded with the general rules.
- **Given** a rule, **when** I want to know why it exists, **then** I can find its source.

### US3: Review checks the rules (P2)

As a developer, I want the review step to report rule violations in changed code, so that the rules are enforced, not only suggested.
Why P2: the rules help on their own; review makes them stick.

- **Given** an implemented feature, **when** potato-review runs, **then** violations of the general or language rules in changed lines appear as findings with the rule named.

## Requirements

- **R1**: THE SYSTEM SHALL provide a general clean code rule file that loads for source code files of every supported language and does not load for Markdown, text, data or config files.
- **R2**: THE SYSTEM SHALL provide a rule file for each of C#, Blazor, Python, Rust, JavaScript, TypeScript, React, CSS, HTML, SQL and shell that loads only for that language's files.
- **R3**: THE SYSTEM SHALL base every rule on an official language guide, a widely used style guide (for example Google's), or a widely cited book, and list the sources in each rule file.
- **R4**: THE SYSTEM SHALL state each rule as one checkable instruction.
- **R5**: WHERE a formatter or linter enforces a rule, THE SYSTEM SHALL name the tool and leave out the rule details it enforces.
- **R6**: IF a language rule conflicts with a general rule THEN THE SYSTEM SHALL let the language rule win and say so in the language file.
- **R7**: WHEN potato-review reviews changed code THE SYSTEM SHALL report violations of the loaded rules in changed lines as findings that name the rule.
- **R8**: THE SYSTEM SHALL keep each rule file to at most 40 lines.

## Edge cases

- File type with no language rule (for example Go): only the general rules load.
- Existing project code breaks a rule: review reports only changed lines (R7); the agent does not rewrite untouched code.
- Project's own CLAUDE.md or linter config contradicts a rule: the project wins, review does not report it.
- Generated or vendored files (`node_modules`, `bin`, `obj`, `dist`, lock files): no findings.

## Success criteria

- **SC1**: Editing one file per supported language loads the general file plus exactly that language's file, checked once per language.
- **SC2**: Every rule file lists at least one source, and no source is a personal blog or a niche post.
- **SC3**: Running potato-review on a sample change that breaks 3 known rules reports all 3.

## Constraints

- Rules are Claude Code path-scoped rule files, plain Markdown (existing potato convention).

## Out of scope

- Go, Java and Kotlin rules (not chosen on 2026-12-05).
- Adding linter or formatter configs to projects.
- Rewriting existing code to meet the rules.

## Decisions

- Languages: keep the current 9 and add TypeScript and React (user's choice, 2026-12-05).
- Sources: official sites, widely used style guides and well-known books; no niche material (user's request).
- Project conventions beat potato rules (decided by me: a project's CLAUDE.md and linters are its explicit choice).

## Open questions

None.
