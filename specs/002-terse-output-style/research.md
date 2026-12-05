# Research: terse output (caveman) and output styles

Date: 2026-12-05 · Sources: web · Focus: what caveman does, its honest numbers, and the native Claude Code option

## Question

How does caveman make agent replies shorter, how much does it really save, and can potato do the same with a native Claude Code feature?

## Findings

- caveman is a Claude Code skill and plugin. Core rules: answer first, "kill ceremony" (no greeting, hedging, recap, closer), "Never drop not/never/no/only/except. Numbers and units exact.", "Code blocks unchanged. Commands, paths, API names exact.", sentences of 20 words max in active voice (ASD-STE100), no "performing" caveman. [caveman SKILL.md](https://github.com/JuliusBrussee/caveman/blob/main/skills/caveman/SKILL.md)
- It switches back to full sentences for security warnings, irreversible actions, confused users, questions to the user, and anything persisted (code, comments, commits, docs, PRs). [caveman SKILL.md](https://github.com/JuliusBrussee/caveman/blob/main/skills/caveman/SKILL.md)
- Its own benchmark (10 dev questions, output tokens): no prompt 6,983; "Answer concisely." 4,334; /caveman 4,119; /ultracave 2,693. That's about 3% below the concise control for /caveman and about 35% for ultra. The rules add about 1,160 input tokens per request. [caveman README](https://github.com/JuliusBrussee/caveman)
- It auto-starts through a plugin hook in every session, subagents included. [caveman README](https://github.com/JuliusBrussee/caveman)
- Claude Code output styles: Markdown files in `.claude/output-styles/` (project) or `~/.claude/output-styles/` (user), frontmatter `name`, `description`, `keep-coding-instructions` (default false: without it the style drops Claude Code's software engineering section). Selected with `/output-style`, `/config` or the `outputStyle` setting. [Output styles](https://code.claude.com/docs/en/output-styles.md)

## For the spec

My conclusions: an output style with `keep-coding-instructions: true` and `outputStyle: "potato"` in project settings gives caveman's core rules natively, with no hook. Most of the gain is in dropping ceremony, which a short rule list covers. Keep the file short, since every line is paid as input on every request.

## Open questions

None.
