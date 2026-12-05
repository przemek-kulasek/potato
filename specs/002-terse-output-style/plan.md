# Plan: Terse output style

Status: Approved · Spec: spec.md (approved 2026-12-05) · Created: 2026-12-05 · Approved: 2026-12-05

## Context

- `.claude/output-styles/potato.md` (new): the output style. Claude Code reads project styles from `.claude/output-styles/*.md` at startup. Frontmatter: `name`, `description`, `keep-coding-instructions`. [Output styles](https://code.claude.com/docs/en/output-styles.md)
- `.claude/settings.json` (change): add `"outputStyle": "potato"` so the style is on by default in this project (R1). The file already holds `attribution`, `permissions` and `hooks`; keep them.
- `README.md` (change): a short "Terse replies" section under Helpers, and the Install section names `.claude/output-styles/potato.md` and the `outputStyle` setting.
- `specs/002-terse-output-style/research.md`: caveman's rules, which the style adapts (answer first, kill ceremony, keep negations, payload verbatim, full sentences for warnings and questions).
- Checks: `python3 -m json.tool .claude/settings.json`; there is no test suite. Scratch files go in `$S` = a scratch directory outside the repo (for example `mktemp -d`).

## Approach

One Markdown output style, at most 40 lines, with `keep-coding-instructions: true` so Claude Code keeps its engineering instructions (R7). The body is a short rule list adapted from caveman: answer first; no greeting, preamble, recap, hedging or closing offer (R2); code, commands, paths, identifiers, errors, numbers exact (R3); never drop negations or conditions (R4); full sentences for security warnings, irreversible actions, questions to the user and repeated questions (R5); files, commits and code comments in normal plain English (R6); a skill's own reply format wins. Plain sentences, no caveman role-play, so replies stay readable. Default on through the project setting; switching style with `/output-style` turns it off (R8, native behaviour).

## Steps

- [x] **S1**: Write `.claude/output-styles/potato.md` with frontmatter `name: potato`, `description: Short, direct replies: answer first, no filler, exact code and errors`, `keep-coding-instructions: true`, and the rule list from Approach. · covers R2, R3, R4, R5, R6, R7 · check: `test $(wc -l < .claude/output-styles/potato.md) -le 40 && head -5 .claude/output-styles/potato.md`
- [x] **S2**: Add `"outputStyle": "potato"` to `.claude/settings.json`. · covers R1, R8 · check: `python3 -c "import json;assert json.load(open('.claude/settings.json'))['outputStyle']=='potato'"`
- [x] **S3**: Measure. In `$S`, write 8 developer prompts (for example: explain a Python error, how to rename a git branch, difference between `let` and `const`, why a test is flaky, write a regex for an email, what `git rebase` does, how to read a JSON file in Python, fix an off-by-one loop). Run each once from the repo root with `claude -p "<prompt>"` (style on) and once with `claude -p --settings '{"outputStyle":"default"}' "<prompt>"`, save both outputs, and compare median word counts with a small Python script in `$S`. If `claude -p` is not available or doesn't apply the style, record that under Surprises and judge the 8 pairs by reading instead. Adjust the style wording if the ratio is above 0.6 or any code, command or error line differs. · covers SC1, SC2 · check: `python3 $S/compare.py` prints `median ratio <= 0.6` and `payload: ok`
- [x] **S4**: Update `README.md`: a "Terse replies" line under Helpers (what it does, how to turn it off with `/output-style default`), and the Install section lists `.claude/output-styles/potato.md` plus the `outputStyle` setting. · covers R1, R8 · check: `grep -n "output-style" README.md`

## Validation

- `wc -l .claude/output-styles/potato.md` → 40 or fewer lines (SC3).
- `python3 -m json.tool .claude/settings.json` → valid JSON with `"outputStyle": "potato"`.
- `python3 $S/compare.py` → median ratio at most 0.6 and payload lines unchanged (SC1, SC2), or the manual judgement recorded under Surprises.

## Progress

- 2026-12-05 12:31 S1: done, line count (21 <= 40) and frontmatter check passed
- 2026-12-05 12:31 S2: done, outputStyle assert passed
- 2026-12-05 12:35 S3: done, `python3 $S/compare.py` passed (median ratio 0.53, payload: ok)
- 2026-12-05 12:36 S4: done, `grep -n "output-style" README.md` found lines 85 and 89

## Decision log

- Plan approved by the agent at level 3 (user's choice for the v2 build, 2026-12-05) · 2026-12-05
- Plain sentences, no caveman voice: readability first, and the caveman benchmark shows most gain comes from dropping ceremony · 2026-12-05
- The style `description` is quoted in the frontmatter, because its text contains `: ` and would be invalid YAML unquoted · 2026-12-05
- The style also says "use full detail when the user asks for it", from the spec's edge case that R2 governs padding, not depth · 2026-12-05
- compare.py rule for SC2: payload lines are fenced code lines with trailing `#`/`//` comments removed; a default line counts as included when a potato line is at least 90% similar, and then it must be identical. The error text quoted in a prompt must appear verbatim. `$S` was the session scratchpad (`/tmp/claude-1000/.../scratchpad/s3`), not kept in the repo · 2026-12-05
- The README "Terse replies" entry sits under the Helpers table as a short paragraph, since the table lists skills and the style is not a skill · 2026-12-05

## Surprises

- The first S3 run gave wrong results: `claude -p` inside a `while read` loop read the rest of the prompts file from stdin, so every run answered all 8 prompts. Rerun with `< /dev/null`. · 2026-12-05
- The default style is already fairly short in this repo (median 239.5 words), because CLAUDE.md asks for plain, short text. The potato style still halves it. · 2026-12-05

## Outcome

Delivered: `.claude/output-styles/potato.md` (21 lines, `keep-coding-instructions: true`), `"outputStyle": "potato"` in `.claude/settings.json`, and README entries under Helpers and Install. Measured with `claude -p` (Claude Code 2.1.337), 8 prompts, one run each per style.

| Requirement | Evidence | Result |
|---|---|---|
| R1 | `.claude/settings.json` has `"outputStyle": "potato"` (json.tool and assert passed); `claude -p` runs from the repo root used the style without any command (S3) | pass |
| R2 | Style rules "Start with the answer...", "No greeting, preamble, recap..."; S3 potato replies start with the answer (for example reply 8 starts "Change `<=` to `<`") | pass |
| R3 | Style rule on exact code, commands, paths, errors, numbers; compare.py `payload: ok`, prompt 1 error text verbatim | pass |
| R4 | Style rule "Never drop a negation or condition: not, never, no, only, except, unless." | pass (rule present; not measured) |
| R5 | Style rule on full sentences for security, irreversible actions, questions, repeated questions; S3 reply 2 warns about the remote delete in full sentences | pass |
| R6 | Style rule "Files, commit messages, specs and code comments follow the normal plain English rules" | pass (rule present; not measured) |
| R7 | Frontmatter `keep-coding-instructions: true` | pass |
| R8 | Native `/output-style` behaviour; S3 runs with `--settings '{"outputStyle":"default"}'` produced the longer default replies | pass |
| SC1 | `python3 $S/compare.py`: median potato 127.5 words, default 239.5, ratio 0.53 <= 0.6 | pass |
| SC2 | `python3 $S/compare.py`: `payload: ok` | pass |
| SC3 | `wc -l .claude/output-styles/potato.md` → 21 | pass |

Left: R4 and R6 rely on the style rules and were not tested with targeted prompts. The S3 measurement is a single run per prompt, so the ratio will vary between runs.

## Review

Date: 2026-12-05 · Verdict: Pass

No findings.

Reruns in this review session:

- `wc -l .claude/output-styles/potato.md` → 21 (SC3).
- `python3 -m json.tool .claude/settings.json` → valid; the `outputStyle == "potato"` assert passed (R1).
- `python3 $S/compare.py` on the saved S3 outputs → `median ratio 0.53 <= 0.6`, `payload: ok` (SC1, SC2). Outputs read by hand: reply 2 warns about the remote delete in full sentences (R5), reply 8 starts with the answer (R2).
- R4 and R6, untested in S3, checked with `claude -p` in a scratch project that has only the potato style: a `git push --force` question kept every condition and negation ("only", "never", "if", "not guaranteed"); a request to write `NOTES.md` produced a file in full plain English sentences, while the chat reply stayed short.
- Diff limited to `.claude/output-styles/potato.md`, `.claude/settings.json` and `README.md`, as the plan says. No scope creep.
