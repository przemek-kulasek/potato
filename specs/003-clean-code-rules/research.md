# Research: sources for clean code rules

Date: 2026-12-05 · Sources: known official guides (to be read in full during implement) · Focus: official and widely used sources only

## Question

Which sources should the general and language rules come from?

## Findings

Candidate sources. Implement reads each one before writing rules from it.

| Rule file | Sources |
|---|---|
| General | SOLID (Robert C. Martin, *Agile Software Development*), [Refactoring catalog](https://refactoring.com/catalog/) (Fowler), [Google code review: what to look for](https://google.github.io/eng-practices/review/reviewer/looking-for.html) |
| C# | [C# coding conventions](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/coding-style/coding-conventions), [.NET design guidelines](https://learn.microsoft.com/en-us/dotnet/standard/design-guidelines/) |
| Blazor | [ASP.NET Core Blazor docs](https://learn.microsoft.com/en-us/aspnet/core/blazor/) |
| Python | [PEP 8](https://peps.python.org/pep-0008/), [PEP 20](https://peps.python.org/pep-0020/), [Google Python style](https://google.github.io/styleguide/pyguide.html) |
| Rust | [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/), [Clippy](https://doc.rust-lang.org/clippy/) |
| JavaScript | [MDN JavaScript guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide), [Google JS style](https://google.github.io/styleguide/jsguide.html) |
| TypeScript | [TypeScript handbook](https://www.typescriptlang.org/docs/handbook/), [Google TS style](https://google.github.io/styleguide/tsguide.html) |
| React | [Rules of React](https://react.dev/reference/rules), [Thinking in React](https://react.dev/learn/thinking-in-react) |
| CSS, HTML | [MDN](https://developer.mozilla.org/), [Google HTML/CSS style](https://google.github.io/styleguide/htmlcssguide.html) |
| SQL | Vendor docs of the database in use; [OWASP SQL injection prevention](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html) |
| Shell | [Google shell style](https://google.github.io/styleguide/shellguide.html), [ShellCheck](https://www.shellcheck.net/) |

- Path-scoped rules: `.claude/rules/*.md` with `paths:` frontmatter load only for matching files. [Memory: path-specific rules](https://code.claude.com/docs/en/memory)

## For the spec

SQL has no single official style guide. Use security and correctness rules (parameters, explicit columns, transactions) rather than formatting taste.

## Open questions

None.
