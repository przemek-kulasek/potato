---
paths:
  - "**/*.html"
  - "**/*.htm"
---

# HTML

Adds to `clean-code.md`. Where they conflict, this file wins: only its rules on names, magic values, duplication, dead code and comments apply to HTML.

Tools: the project's HTML formatter handles layout; check validity with the W3C HTML validator.

- Use elements for their meaning (`header`, `nav`, `main`, `button`, `a`) instead of generic `div` or `span`.
- Never make a clickable `div`; use `button` for actions and `a` for navigation.
- Give every form input a `<label for="id">`; a placeholder is not a label.
- Give every `img` meaningful `alt` text, or `alt=""` when it is decorative.
- Use `h1` to `h6` in order to outline the page; don't fake headings with styled text.
- Write link text that makes sense out of context; never "click here".
- Mark table headers with `th` and `scope`, and add a `caption`.
- Keep styles in CSS and behaviour in scripts: no `style` attributes or inline `on*` handlers.
- Use UTF-8 characters directly, not entity references, except for `<`, `&` and invisible characters.
- Omit `type` on stylesheet `link` and classic `script` tags.

## Sources

- MDN, [HTML: a good basis for accessibility](https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Accessibility/HTML)
- Google, [HTML/CSS style guide](https://google.github.io/styleguide/htmlcssguide.html)
