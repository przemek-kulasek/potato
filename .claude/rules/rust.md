---
paths:
  - "**/*.rs"
---

# Rust

Adds to `clean-code.md`. Where they conflict, this file wins.

Tools: `rustfmt` handles layout; `cargo clippy` with the default groups catches non-idiomatic and wrong code. Fix every Clippy warning or allow it with a reason; don't restate its lints.

## Errors

- Return `Result` for failures a caller can expect (bad input, I/O, network) and propagate with `?`. This replaces the exception wording in `clean-code.md`.
- Don't use `unwrap()` outside tests and examples; use `expect("why this can't fail")` only when the code guarantees success.
- Panic only on a broken contract or a state that is unsafe to continue from, and document it in a `# Panics` section.
- Make error types meaningful: implement `std::error::Error`, `Debug` and `Display`.

## Naming

- Follow RFC 430 casing: `UpperCamelCase` for types and traits, `snake_case` for functions and variables, `SCREAMING_SNAKE_CASE` for constants.
- Name conversions `as_` (cheap, borrowed), `to_` (costly) and `into_` (consumes self).
- Getters have no `get_` prefix (`fn len(&self)`).
- Iterator methods are `iter`, `iter_mut` and `into_iter`.

## Types and API

- Use a newtype or enum instead of a `bool` or bare primitive whose meaning isn't obvious at the call site.
- Validate arguments at construction so later code can trust the type.
- Implement conversions with `From`, `AsRef` and `AsMut`, not custom methods.
- Derive or implement `Debug` on every public type, plus `Clone`, `PartialEq`, `Eq`, `Hash` and `Default` where they make sense.
- Return values instead of taking out-parameters.
- Document public items, including `# Errors`, `# Panics` and `# Safety` where they apply.

## Sources

- [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/)
- *The Rust Programming Language*, [To panic! or not to panic!](https://doc.rust-lang.org/book/ch09-03-to-panic-or-not-to-panic.html)
- [Clippy](https://doc.rust-lang.org/clippy/)
