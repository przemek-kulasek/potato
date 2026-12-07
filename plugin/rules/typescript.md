---
paths:
  - "**/*.{ts,tsx}"
---

# TypeScript

Adds to `clean-code.md`. Where they conflict, this file wins.

Tools: `tsc` in strict mode checks types and the project's formatter and linter handle layout and common mistakes; don't restate their rules.

## JavaScript rules that apply

- Use `const` by default, `let` when the value changes, never `var`; use `===` and `!==`.
- Throw only `Error` objects; comment any empty `catch`; give every `switch` a `default`.
- Never use `eval`, `with` or primitive wrappers (`new String`), and never modify built-in prototypes.

## Types

- Don't use `any`; use `unknown` or a specific type, and narrow before use.
- Use `string`, `number`, `boolean` and `object`, never `String`, `Number`, `Boolean` or `Object`.
- Use `void` as the return type of callbacks whose result is ignored.
- Prefer a type annotation over an `as` assertion; cast through `unknown`, never `any`, when a double assertion is unavoidable.
- Avoid the non-null assertion `!`; check at runtime, or comment why it is safe.
- Leave out annotations a literal makes obvious; annotate exported functions and values.
- Use a union type or an optional parameter instead of overloads that differ in one argument; order overloads from specific to general.
- Don't add `| null` or `| undefined` inside a type alias; add it where the alias is used.
- Don't use `@ts-ignore` to hide a type error; fix the type.

## Modules

- Use ES module `import` and `export` with named exports; no default exports, `namespace` blocks or `require`.
- Use plain `enum`, not `const enum`, and compare enum values explicitly instead of converting them to booleans.

## Sources

- [TypeScript handbook](https://www.typescriptlang.org/docs/handbook/), [Do's and Don'ts](https://www.typescriptlang.org/docs/handbook/declaration-files/do-s-and-don-ts.html)
- Google, [TypeScript style guide](https://google.github.io/styleguide/tsguide.html)
