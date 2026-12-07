---
paths:
  - "**/*.{js,mjs,cjs,jsx}"
---

# JavaScript

Adds to `clean-code.md`. Where they conflict, this file wins. TypeScript files follow `typescript.md`, which repeats the rules that still apply.

Tools: the project's formatter (Google names clang-format) handles layout and its linter catches common mistakes; don't restate their rules.

## Language

- Use `const` by default, `let` only when the value changes, and never `var`.
- Declare one variable per statement, close to where it is first used.
- Use `===` and `!==`; `== null` is the one allowed loose check (null or undefined).
- Use arrow functions for callbacks and nested functions.
- Use rest parameters (`...args`), not `arguments`, and give optional parameters default values.
- Use template literals for building strings, not `+` chains.
- Use `for...of` for arrays; use `for...in` only on plain dictionary objects.
- Use array and object literals, not `new Array()` or `new Object()`.
- Never use `with`, `eval` or `new Function(string)`.
- Never modify built-in prototypes or create primitive wrappers (`new String`, `new Boolean`).

## Modules and classes

- Use ES modules with named exports; no default exports.
- Avoid circular imports between modules.
- Use `class` syntax, not direct `prototype` changes; don't write classes that hold only static methods.

## Errors

- Throw only `Error` objects (or subclasses), created with `new`.
- Never leave a `catch` block empty without a comment saying why.
- Give every `switch` a `default` case, and comment any deliberate fall-through.

## Sources

- MDN, [JavaScript guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
- Google, [JavaScript style guide](https://google.github.io/styleguide/jsguide.html)
