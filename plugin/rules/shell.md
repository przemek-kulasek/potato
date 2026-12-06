---
paths:
  - "**/*.sh"
  - "**/*.bash"
  - "**/*.fish"
  - "**/*.ps1"
---

# Shell scripts

Adds to `clean-code.md`. Where they conflict, this file wins. The rules below are for Bash; for fish and PowerShell follow that shell's own docs.

Tools: run ShellCheck on every Bash script and fix what it reports; don't restate its checks.

## Structure

- Use shell only for small tools and wrappers; rewrite a script that passes 100 lines or has complex logic in a structured language.
- Put the logic in functions and a `main` function, and end the file with `main "$@"`.
- Declare constants at the top as `readonly`, in `UPPER_CASE`.
- Name functions and variables in lowercase `snake_case`.
- Declare function variables `local`, and declare and assign command output on separate lines so the exit code isn't lost.
- Comment every function that isn't short and obvious: what it does, globals, arguments, output and return value.

## Safety

- Quote every variable and command substitution (`"${var}"`), and pass arguments on with `"$@"`, not `$*`.
- Use `$(cmd)`, not backticks.
- Use `[[ ... ]]` for tests and `(( ... ))` for arithmetic; not `[`, `test`, `let` or `expr`.
- Don't use `eval`.
- Don't pipe into `while`; use process substitution or `readarray` so variables survive the loop.
- Check the return value of every command that can fail, and use `PIPESTATUS` for pipelines.
- Send error messages to stderr (`>&2`).

## Sources

- Google, [Shell style guide](https://google.github.io/styleguide/shellguide.html)
- [ShellCheck](https://www.shellcheck.net/)
