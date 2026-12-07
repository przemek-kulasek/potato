<!-- CLAUDE.md template (potato:context). HTML comments are stripped before Claude sees the file,
     so they cost nothing. Keep the file under 200 lines. Put in only what Claude can't learn by reading
     the code. Delete sections that have nothing to say. -->

# <Project name>

<!-- 1-3 lines: what it is, who uses it, what matters most (e.g. "stability over speed"). -->
<what this project is>

## Commands

<!-- Exact commands with flags. The test command is the most useful line in this file. -->
- Install: `<command>`
- Start: `<command>` (health check: `<url or command>`, logs: <where to read them>)
  <!-- Not a service (CLI, library, script): delete the health check part. -->
- Build: `<command>`
- Test all: `<command>`
- Test one file: `<command>`
- Lint / format / typecheck: `<command>`

## Conventions

<!-- Only rules you can check, and only ones the code doesn't already show clearly.
     "Use 2-space indentation", not "write clean code". Add the reason when it isn't obvious. -->
- <convention> (<reason>)

## Gotchas

<!-- Traps: misleading legacy code, env vars needed for tests, order of steps, flaky things. -->
- <gotcha>

## Boundaries

- Always: <e.g. run the tests before saying a change works>
- Ask first: <e.g. adding a dependency, changing the database schema, editing CI>
- Never: <e.g. commit secrets, push to main, edit generated files in `<path>`>

## Workflow

<!-- One or two lines. Point to processes, don't describe them (procedures belong in skills). -->
- Features: spec-driven, files in `specs/NNN-slug/` (research.md, spec.md, plan.md).
