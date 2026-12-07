---
paths:
  - "**/*.py"
---

# Python

Adds to `clean-code.md`. Where they conflict, this file wins.

Tools: a formatter (Black or the project's own) handles layout, pylint flags common errors, and a type checker (mypy or pytype) checks the hints; don't restate their rules.

## Naming

- `snake_case` for functions, variables and modules, `CapWords` for classes (exception classes end in `Error`), `UPPER_CASE` for module constants.
- A leading `_` for internal names; `__name` only to avoid clashes in classes meant for subclassing.

## Language

- Add type hints to every public function signature.
- Compare to `None` with `is` or `is not` and check types with `isinstance()`; never `==` for either.
- Test empty sequences with `if not seq:`, not `len(seq) == 0`; never compare to `True` or `False` with `==`.
- Never use a mutable default argument (`[]`, `{}`); default to `None` and build the object inside.
- Use `startswith()` and `endswith()`, not slicing, to check prefixes and suffixes.
- Keep comprehensions to one `for` and one condition; use a loop beyond that.
- Either every `return` in a function returns a value or none does.
- Import modules, not single names, and use absolute imports.
- Put script logic in `main()` behind `if __name__ == "__main__":`.

## Errors

- Catch specific exceptions; never a bare `except:` or `except BaseException:`.
- Keep `try` blocks small: only the lines that can raise the exception you catch.
- Chain with `raise NewError(...) from err` when replacing an exception.
- Don't use `assert` to validate arguments or input; raise an exception.
- Never `return`, `break` or `continue` inside `finally`.

## Sources

- [PEP 8](https://peps.python.org/pep-0008/), [PEP 20](https://peps.python.org/pep-0020/)
- Google, [Python style guide](https://google.github.io/styleguide/pyguide.html)
