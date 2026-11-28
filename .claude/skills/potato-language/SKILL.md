---
name: potato-language
description: Proofread text (grammar, spelling, typos, wording) and fix its style to sound native, plain and to the point, matched to the text type. Use when asked to proofread, fix language or typos, or polish writing.
argument-hint: <file> [more files...] | <pasted text>
allowed-tools: Bash(python3 *), Read, Edit, Write, AskUserQuestion
---

# potato-language

Fix the language and style of a text. Keep its meaning, facts and language (don't translate).

`T` = `python3 ${CLAUDE_SKILL_DIR}/scripts/langtool.py`. `C` = `changes.json` in the scratchpad directory (or `/tmp/potato-language-changes.json`).

## Steps

1. Files: run `T scan FILE...`. It prints only prose lines (`line: text`, code and frontmatter skipped) and flags `<<em-dash, buzz:..., repeat:...>>`. Don't Read the files. Pasted text: read it from the prompt.
2. Decide the text type and audience from the content and path. Pick the style below.
3. Find every problem: grammar, spelling, typos, punctuation, unnatural wording, style. Fix every flag unless it's a false positive.
4. Files: `Write` `C` (format in the script's docstring; `T` with no args prints it), then run `T report C` and stop. If it prints ERROR, fix `C` and rerun. Pasted text: print the report yourself in the same shape.
5. Ask one `AskUserQuestion`: "Apply these changes?" with `Approve` and `Reject` (feedback goes through "Other"). For pasted text add `Approve and show text`.
   - **Approve**: files: `T apply C`. Pasted text: reply in one line.
   - **Approve and show text**: print the full corrected text.
   - **Reject**: change nothing, one line.
   - **Feedback**: `Edit` `C` (set `pick` for a chosen unsure option), rerun `T report C`, ask again.
6. Reply in one line.

## Changes in `C`

- `old`: the shortest fragment unique on its line. The report shows the full sentence, so don't repeat context.
- `why`: 1-3 words ("typo", "em dash", "wordy").
- Same fix on several lines: one item, `line` as a list.
- `unsure` only for real doubt (ambiguous meaning, or two equally good versions where the choice matters). Max 3 options, best first. Everything else is a plain change.
- Nothing to fix: say so in one line, skip the question.

## Style by text type

| Text type | Style |
|---|---|
| Technical docs, specs, API docs | Formal, precise. Describe only what is there. No opinions or filler. |
| README, wiki, project notes | Clear, neutral. Short sentences. Facts first. |
| Public web page, landing page, blog | Relaxed, friendly. Talk to the visitor ("you"). Focus on what they get. |
| Email, message, comment | Natural and direct, like a colleague. |
| Commit message, changelog | Imperative, short, factual. |

If the type is unclear, name the one you picked in `type`.

## Writing rules

- Straight to the point. Cut words that add nothing. Don't explain the obvious.
- Everyday words a native speaker would use. No fancy words when a simple one works.
- No buzzwords or AI-sounding phrases (the scan flags common ones).
- No em dashes. Use a period, comma, colon or parentheses.
- Short sentences, active voice.
- Don't add content or claims. Don't touch code, inline code, URLs, paths or names.
- Change only what makes the text clearly better. Don't rewrite good sentences to taste.
