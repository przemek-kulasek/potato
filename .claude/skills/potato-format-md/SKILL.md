---
name: potato-format-md
description: Reformat Markdown files into well-structured, readable Markdown (tables, numbered/task lists, callouts, code blocks, inline code, proper headings) without changing the content. Use when the user asks to format, prettify, clean up or structure a .md file.
argument-hint: <file.md> [more files...]
allowed-tools: Bash(python3 *), Read, Edit, Write, AskUserQuestion
---

# potato-format-md

Make Markdown files read well. Change the presentation, never the meaning. Work fully automatically.

## Steps

1. Run `python3 ${CLAUDE_SKILL_DIR}/scripts/mdtool.py FILE...`. It applies mechanical fixes in place and prints line-numbered candidates for restructuring. The candidates are hints, not orders.
2. Read each file once. Judge every structure, including formatting the user already wrote, and pick the shape a reader can scan fastest.
3. Write the result: one `Write` per file.
4. Reply in one line saying the file was formatted. No change report. Git has the diff.

Ask (one `AskUserQuestion` for everything) **only** when there is real doubt: when two layouts are equally plausible and the choice matters, or when presenting the data well requires rewording it.

## What to use

| Data | Format |
|---|---|
| ≥2 items with the same fields (`key: value`, `a - b - c`, the same sub-bullets, space-aligned columns) | Table. Use the existing labels as headers, or obvious ones. |
| `Key: value` pairs with long values | `- **Key**: value` |
| Steps or a sequence | Numbered list |
| TODO / done items | `- [ ]` / `- [x]` |
| "Note:", "Warning:", "Tip:" lines | `> [!NOTE]`, `> [!WARNING]`, `> [!TIP]`, `> [!IMPORTANT]` |
| Commands, config, code, logs | Fenced block with a language tag |
| Paths, flags, env vars, function and package names | `inline code` |
| Bare URLs | `<url>`, or `[text](url)` when the nearby text names the link |
| Bold lines used as headings | Real headings. One H1, no skipped levels. |
| `A -> B -> C` flows | Numbered list, or `mermaid` if it branches |

## Rules

- Keep all content and its order. Leave code blocks untouched.
- Fix spelling mistakes and typos only when it is certain they are wrong.
- Never translate, rephrase, or change grammar or style.
- Improve, don't churn: replace a structure only when the new one is clearly better for the reader.
- Don't over-format:
  - no emojis
  - no decorative bold
  - no tables with a single row or long cells
  - no headings over 2-line sections
