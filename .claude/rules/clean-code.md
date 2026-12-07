---
paths:
  - "**/*.{cs,razor,py,rs,js,mjs,cjs,jsx,ts,tsx,go,java,kt,swift,rb,php,c,h,cpp,hpp,sql,sh,bash,fish,ps1,css,scss,html,htm}"
---

# Clean code (all languages)

The language file for this file type adds to these rules and wins where it says so. The project's CLAUDE.md and linter config win over both.

## Design

- Give each class, module and function one reason to change; split it when it mixes jobs such as parsing, business logic and I/O.
- Keep functions short enough to understand at once; extract a named function when a block needs a comment to say what it does.
- Add behaviour by adding code (a new type or function), not by growing a `switch` or `if` chain on a type code.
- Depend on interfaces or abstractions at boundaries (I/O, network, clock, database), not on concrete classes, so they can be replaced in tests.
- Keep interfaces small: no caller depends on methods it doesn't use.
- Build only what the task needs now: no speculative options, layers or generic code.

## Code

- Name things for what they mean (`unpaidInvoices`, not `list2` or `d`); one-letter names only for short loop indexes.
- Replace magic numbers and strings with named constants.
- Don't duplicate logic; extract it once the same code appears a second time.
- Replace a boolean flag argument that switches behaviour with two functions.
- Use guard clauses for edge cases instead of deep nesting.
- A function either changes state or returns a value, not both.
- Fail loudly: never swallow an error silently; handle it, or pass it up with context.
- Delete dead code and commented-out code; version control keeps the history.
- Comments explain why, not what; update or remove comments the change makes wrong.

## Tests

- Add or update tests in the same change as the behaviour they cover.
- Each test checks one behaviour and would fail if the code broke.

## Sources

- Robert C. Martin, *Agile Software Development: Principles, Patterns, and Practices* (SOLID)
- Martin Fowler, [Refactoring catalog](https://refactoring.com/catalog/)
- Google, [Code review: what to look for](https://google.github.io/eng-practices/review/reviewer/looking-for.html)
