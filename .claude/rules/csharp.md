---
paths:
  - "**/*.cs"
---

# C#

Adds to `clean-code.md`. Where they conflict, this file wins.

Tools: `.editorconfig` with `dotnet format` and the .NET code analyzers enforce layout, braces and most style; follow them and don't restate their rules.

## Naming

- PascalCase for namespaces, types, methods, properties, events and public fields; camelCase for parameters and locals; `_camelCase` for private and internal fields, `readonly` where possible.
- Method names are verbs or verb phrases; property names are nouns or adjectives.
- Name Boolean properties affirmatively (`CanSeek`, not `CantSeek`); prefix with `Is`, `Can` or `Has` only where it adds meaning.
- Don't put the type in a variable name (`inputInt`); the name says what the value means.

## Language

- Use `var` only when the type is obvious from the right side (`new`, a cast or a literal); write the type otherwise.
- Use the language keywords (`string`, `int`), not `System.String` or `System.Int32`.
- Use `async`/`await` for I/O-bound work.
- Use `using` declarations for `IDisposable` objects instead of `try`/`finally` that only calls `Dispose`.
- Use `StringBuilder`, not `+`, to build strings in loops.
- Use file-scoped namespaces and put `using` directives outside the namespace.

## Errors

- Report failures by throwing exceptions; never return error codes.
- Catch only exceptions you can handle; never catch `System.Exception` without a filter.
- Rethrow with `throw;`, not `throw ex;`, to keep the stack trace.
- Don't use exceptions for normal control flow; offer a `TryX` method when failure is common.
- Don't throw from `finally` blocks or exception filters.

## Sources

- Microsoft, [C# coding conventions](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/coding-style/coding-conventions)
- .NET runtime, [C# coding style](https://github.com/dotnet/runtime/blob/main/docs/coding-guidelines/coding-style.md) (`_camelCase` fields)
- Microsoft, [Framework design guidelines](https://learn.microsoft.com/en-us/dotnet/standard/design-guidelines/) (naming, exceptions)
