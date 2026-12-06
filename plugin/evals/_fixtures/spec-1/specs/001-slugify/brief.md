# Brief: Slugify

Roadmap: feature 1 · Needs: -

A function `slugify(title)` in `text.py` that turns a title into a URL slug, so blog posts get readable links.

- Output: lower case, words joined by single hyphens, no leading or trailing hyphen.
- Characters: keep a-z and 0-9; every other run of characters becomes one hyphen.
- Accents: strip them (`Café` becomes `cafe`) with `unicodedata`.
- Empty or only symbols: return an empty string.
- Stack: Python 3 standard library only; tests with `unittest` in `tests/`.
- Out of scope: a command line, maximum length.
