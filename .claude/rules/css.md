---
paths:
  - "**/*.css"
  - "**/*.scss"
---

# CSS

Adds to `clean-code.md`. Where they conflict, this file wins: only its rules on names, magic values, duplication, dead code and comments apply to CSS.

Tools: the project's CSS formatter or linter handles layout; check validity with the W3C CSS validator.

- Put colors, spacing and fonts used more than once in custom properties (`--main-text-color`) instead of repeating hard-coded values.
- Name classes for purpose, not looks (`.gallery`, not `.button-green`), in lowercase with hyphens.
- Style with classes, not ID selectors.
- Don't qualify classes with element names (`.example`, not `ul.example`).
- Don't use `!important`; fix specificity instead.
- Use shorthand properties (`margin`, `padding`, `font`) where they set all the values you mean.
- Leave the unit off `0` values unless the property needs it.
- Write valid CSS; mark any deliberate exception with a comment.

## Sources

- MDN, [Using CSS custom properties](https://developer.mozilla.org/en-US/docs/Web/CSS/Using_CSS_custom_properties)
- Google, [HTML/CSS style guide](https://google.github.io/styleguide/htmlcssguide.html)
