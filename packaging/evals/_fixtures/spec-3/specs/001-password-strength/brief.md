# Brief: Password strength

Roadmap: feature 1 · Needs: -

A function `strength(password)` in `password.py` that rates a password as `weak`, `medium` or `strong`, so a sign-up form can warn users.

- Weak: shorter than 8 characters, whatever else it has.
- Medium: 8 or more characters with fewer than 3 of the 4 classes (lower case, upper case, digit, symbol).
- Strong: 12 or more characters with all 4 classes.
- Anything else of 8 or more characters: medium.
- Input that is not a string: raise TypeError.
- Stack: Python 3 standard library only; tests with `unittest` in `tests/`.
- Out of scope: dictionary checks, a user interface.
