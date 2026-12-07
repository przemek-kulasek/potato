# Plan: Clean code rules

Status: Approved · Spec: spec.md (approved 2026-12-05) · Created: 2026-12-05 · Approved: 2026-12-05

## Context

- `.claude/rules/*.md`: path-scoped rule files. Claude Code loads a file when the agent reads a file matching one of its `paths:` globs. Today each language file has one rule and no source.
- Language files to rewrite: `csharp.md` (`**/*.cs`), `blazor.md` (`**/*.razor`, `**/*.razor.cs`, `**/*.razor.css`), `python.md`, `rust.md`, `css.md`, `html.md`, `sql.md`, `shell.md`.
- `javascript.md` today covers `*.js, *.mjs, *.ts, *.tsx`. It is split into `javascript.md` (`**/*.js`, `**/*.mjs`, `**/*.cjs`, `**/*.jsx`), `typescript.md` (`**/*.ts`, `**/*.tsx`) and `react.md` (`**/*.jsx`, `**/*.tsx`).
- `build.md`, `config.md`, `markdown.md`, `text.md`: not code, not changed.
- `.claude/skills/potato-review/SKILL.md`: step 5 lists what the reviewer looks for. Its line "No style or taste comments" stays, but rule violations become a finding type (R7).
- `specs/003-clean-code-rules/research.md`: the source list per file.
- `README.md`: no section on rules today.
- Checks: `python3 -m py_compile`; Python 3.14 is installed, so `pathlib.PurePath.full_match` can test globs. Scratch files go in `$S` = a scratch directory outside the repo (`mktemp -d`).

## Approach

One new `clean-code.md` whose `paths:` cover the source files of every common programming language (`cs, razor, py, rs, js, mjs, cjs, jsx, ts, tsx, go, java, kt, swift, rb, php, c, h, cpp, hpp, sql, sh, bash, ps1`). It does not cover Markdown, text, data, config or CSS/HTML (markup and style, no functions or classes). Rules come from SOLID, Fowler's refactoring catalog and Google's code review guide: single responsibility, small functions, intention-revealing names, no duplication, depend on abstractions at boundaries, handle errors explicitly, no dead or commented-out code, tests for new behaviour, comments explain why.

Each language file holds only what the general file doesn't say and a linter can't enforce, with a `## Sources` list at the end and, where one exists, a line naming the formatter or linter (R5). Where a language idiom overrides a general rule, the file says so in one line (R6). Every file stays at or under 40 lines (R8). Before writing a file, the implementer reads its sources (research.md table) through `Agent` with the `web-fetch` type, since the implement skill has no web tool, and writes rules only from what the source says (R3).

potato-review step 5 gets one more bullet: read the `.claude/rules/*.md` files whose `paths:` match changed files, and report violations in changed lines only as findings that name the rule file. Severity is low, or medium when the rule protects correctness or security. Generated and vendored files are skipped (R7, edge cases).

## Steps

- [x] **S1**: Write `$S/globs.py`: for a list of sample paths (`a/b.cs`, `x.razor`, `p.py`, `m.rs`, `s.js`, `s.mjs`, `c.jsx`, `t.ts`, `c.tsx`, `st.css`, `i.html`, `q.sql`, `r.sh`, `g.go`, `README.md`, `cfg.json`, `n.txt`), parse the `paths:` lists of every `.claude/rules/*.md` and print which rule files match each path, using `PurePath(p).full_match(glob)` (also try the glob without its `**/` prefix for root files). Expected mapping is written in the script and it prints `globs: ok` or the mismatches. · covers SC1 · check: script runs (it fails until S2-S4 are done; record the first run)
- [x] **S2**: Write `.claude/rules/clean-code.md` from Approach after reading the general sources. · covers R1, R3, R4, R8 · check: `test $(wc -l < .claude/rules/clean-code.md) -le 40 && grep -q '## Sources' .claude/rules/clean-code.md`
- [x] **S3**: Rewrite `csharp.md`, `blazor.md`, `python.md`, `rust.md`, `css.md`, `html.md`, `sql.md`, `shell.md` from their sources. Keep each current rule if the source supports it. · covers R2, R3, R4, R5, R6, R8 · check: `for f in csharp blazor python rust css html sql shell; do test $(wc -l < .claude/rules/$f.md) -le 40 && grep -q '## Sources' .claude/rules/$f.md || echo BAD $f; done` prints nothing
- [x] **S4**: Split `javascript.md` into `javascript.md`, `typescript.md` and `react.md` with the globs from Context, written from their sources. · covers R2, R3, R4, R5, R6, R8 · check: same loop for `javascript typescript react` prints nothing, and `python3 $S/globs.py` prints `globs: ok`
- [x] **S5**: Add the rules bullet from Approach to step 5 of `.claude/skills/potato-review/SKILL.md`. · covers R7 · check: `grep -n "rules" .claude/skills/potato-review/SKILL.md`
- [x] **S6**: Seeded check: in `$S/sample` (its own `git init`), write a tiny feature (`specs/001-x/spec.md` and `plan.md` with Outcome filled) and commit a base. Then change a Python file to break 3 rules (a function doing three jobs, an unclear name like `d`, a bare `except:`). Copy `.claude/` from this repo into it and run `claude -p "/potato-review specs/001-x"` from `$S/sample`. If `claude -p` isn't available, ask an `Agent` to follow `.claude/skills/potato-review/SKILL.md` on that folder. The review table must list all 3, each naming a rule file. · covers R7, SC3 · check: `grep -c "rules/" $S/sample/specs/001-x/plan.md` is at least 3
- [x] **S7**: README: one line under Helpers or a short "Code rules" section: what `.claude/rules/` holds and that Install should copy it. · covers R2 · check: `grep -n "rules" README.md`
- [x] **S8** (review F1): Resolve the CSS/HTML gap with spec US2 and R1: either add `css,scss,html,htm` to `clean-code.md` `paths:` (and drop "doesn't load" from `css.md` and `html.md`), or ask to amend spec US2 and R1 to exclude CSS and HTML, matching the Decision log. · covers R1, US2 · check: `globs.py` expectations match the spec and print `globs: ok`
- [x] **S9** (review F2): Add `fish` to the `clean-code.md` brace glob, or change `shell.md` so it doesn't say it adds to `clean-code.md` for `.fish` files. · covers R1 · check: `globs.py` with a `f.fish` sample prints `globs: ok`
- [x] **S10** (review F3): Rewrite `react.md` "Give each component one job; split it when it grows" as a checkable rule with a concrete signal (for example a component that both fetches data and lays out unrelated parts of the UI), backed by Thinking in React. · covers R4 · check: `grep -n "when it grows" .claude/rules/react.md` prints nothing

## Validation

- `python3 $S/globs.py` → `globs: ok` (SC1).
- `grep -L '## Sources' .claude/rules/{clean-code,csharp,blazor,python,rust,javascript,typescript,react,css,html,sql,shell}.md` → prints nothing (SC2).
- `wc -l .claude/rules/*.md` → every file at most 40 lines (R8).
- Seeded review (S6) lists all 3 violations (SC3).

## Progress

- 2026-12-05 S1: done, `globs.py` ran and failed with 12 mismatches as expected (first run, before S2-S4)
- 2026-12-05 S2: done, clean-code.md is 40 lines and has `## Sources`
- 2026-12-05 S3: done, loop over the 8 files printed nothing
- 2026-12-05 S4: done, loop over javascript, typescript, react printed nothing; `globs.py` printed `globs: ok`
- 2026-12-05 S5: done, `grep -n rules` finds the new bullet in potato-review step 5
- 2026-12-05 S6: attempt 1: review found all 3 violations, but put the name and mixed-jobs rules in one row, so `grep -c "rules/"` was 2. Attempt 2 (bullet said "one finding per violated rule"): grouped by rule file, still 2. Attempt 3 (bullet says "one finding per broken rule line (not per file)" and quote the rule): `grep -c "rules/"` = 6, check passed
- 2026-12-05 S7: done, `grep -n rules README.md` finds the Code rules paragraph and the Install line
- 2026-12-05 12:46 S8: done, `globs.py` (now expects `st.css`, `st.scss`, `i.html`, `i.htm` to load clean-code) printed `globs: ok`
- 2026-12-05 12:46 S9: done, `globs.py` with an `f.fish` sample printed `globs: ok`
- 2026-12-05 12:46 S10: done, `grep -n "when it grows" .claude/rules/react.md` printed nothing

## Decision log

- Plan approved by the agent at level 3 (user's choice for the v2 build, 2026-12-05) · 2026-12-05
- CSS and HTML don't get the general clean code rules: they have no functions or classes, and their own files cover them · 2026-12-05
- Rule violations are low severity unless the rule protects correctness or security, so style alone never blocks a review · 2026-12-05
- Sources read with WebFetch in this session, not through an `Agent` (no Agent tool in the workflow session); rules written only from what each fetched page says · 2026-12-05
- `clean-code.md`, `javascript.md`, `typescript.md` and `react.md` use brace globs (`**/*.{js,mjs,cjs,jsx}`), which Claude Code supports; the 24 single globs alone would break the 40-line limit (R8). `globs.py` expands braces before matching · 2026-12-05
- R6: every language file says it wins over `clean-code.md` on conflict, and names the concrete overrides (Rust `Result` over exceptions, Blazor inline rows over small units, shell 100-line limit, SQL function rules only for procedures, React class rules for components). CSS and HTML say `clean-code.md` doesn't load for them · 2026-12-05
- Dropped the old shell rule `set -euo pipefail`: neither the Google shell guide nor ShellCheck asks for it, and R3 needs a source. Replaced by "check every return value" and `PIPESTATUS` (Google) · 2026-12-05
- Kept `_camelCase` for C# private fields: the Framework guidelines don't cover private fields, but the .NET runtime coding style does, so it was added as a source · 2026-12-05
- Blazor `.razor.cs` rule softened to "non-trivial C#": the docs present the partial class as an option, not a requirement · 2026-12-05
- SQL `SELECT *` rule sourced from Google Cloud BigQuery best practices, the only vendor doc found that says it; transactions from the PostgreSQL docs · 2026-12-05
- TypeScript files get a short "JavaScript rules that apply" section instead of also loading `javascript.md`, matching the split the plan's globs make · 2026-12-05
- S6 showed the reviewer groups rule findings by file unless told otherwise, so the potato-review bullet now asks for one finding per broken rule line with a short quote · 2026-12-05
- S6 ran `claude -p` with `--permission-mode acceptEdits` and a narrow `--allowedTools` list, since the scratch repo is not trusted for its settings allow rules · 2026-12-05
- React: key rule sourced from react.dev "Rendering lists", added to its sources · 2026-12-05
- S8: took the first option (add `css,scss,html,htm` to `clean-code.md`), since it matches the approved spec and needs no spec change; no user was present to approve an amendment. This replaces the earlier decision that CSS and HTML don't get the general rules. `css.md` and `html.md` now say they add to `clean-code.md` and that only its rules on names, magic values, duplication, dead code and comments apply to them (R6). README line updated to match · 2026-12-05
- S10: the concrete signal is "both fetches or holds data and lays out unrelated parts of the UI", from Thinking in React's split by single responsibility and its separation of data from UI components · 2026-12-05

## Surprises

- The Google JavaScript style guide says it is no longer updated and recommends TypeScript; it is still the most widely used JS guide, so it stays a source next to MDN · 2026-12-05

## Outcome

Delivered: a general `clean-code.md` rule file for every programming language, rewritten rule files for C#, Blazor, Python, Rust, CSS, HTML, SQL and shell, `javascript.md` split into JavaScript, TypeScript and React files, a code-rules check in potato-review step 5, and a Code rules paragraph plus Install line in README. Every file lists its sources and names its formatter or linter where one exists. Test script: `$S/globs.py` (scratch, outside the repo).

| Requirement | Evidence | Result |
|---|---|---|
| R1 | `python3 $S/globs.py .` → `globs: ok`: every code sample (`.cs .razor .py .rs .js .mjs .jsx .ts .tsx .sql .sh .fish .go .css .scss .html .htm`) loads `clean-code`; `README.md`, `cfg.json`, `n.txt` don't (S8, S9) | pass |
| R2 | same run: each language sample loads exactly its own file(s) (`.jsx` → javascript + react, `.tsx` → typescript + react) | pass |
| R3 | `grep -L '## Sources'` over the 12 files prints nothing; every rule was written from a source page fetched in this session (Decision log) | pass |
| R4 | each bullet is one instruction a reviewer can check against a line of code (read through all 12 files) | pass |
| R5 | `grep -c '^Tools:'` = 1 in csharp, python, rust, javascript, typescript, react, css, html, shell; SQL says to follow the project's formatter (no tool named in its sources); clean-code and blazor have no single tool | pass |
| R6 | `grep -L -E "this file wins\|doesn't load for"` over the 11 language files prints nothing; concrete overrides in rust, blazor, shell, sql, react, css, html | pass |
| R7 | potato-review step 5 has the code-rules bullet; seeded review (S6, attempt 3) lists rule findings naming `rules/python.md` and `rules/clean-code.md` in changed lines | pass |
| R8 | `wc -l .claude/rules/*.md` → none over 40 (max 40: clean-code, csharp, python) | pass |
| SC1 | `globs.py` checks one file per supported language (plus Go, Markdown, JSON, text) → `globs: ok` | pass |
| SC2 | sources are official docs (Microsoft, PEPs, Rust, MDN, react.dev, TypeScript, PostgreSQL, Google Cloud), Google style guides, OWASP, ShellCheck, Clippy, and books by Martin and Fowler; no blogs | pass |
| SC3 | `grep -c "rules/" $S/sample/specs/001-x/plan.md` = 6; the bare `except:` (F5, python.md), the name `d` (F10, clean-code.md) and the function doing several jobs (F11, clean-code.md) are each reported | pass |

Left: SC3's mixed-jobs function was reported under the "changes state or returns a value" rule, not the "one reason to change" rule, though the finding names the mixed jobs. Rule loading was checked with a glob script that copies Claude Code's matching, not inside a live session.

## Review

Date: 2026-12-05 · Verdict: Pass

Second round, after S8-S10. Validation rerun: `python3 $S/globs.py .` printed `globs: ok` (now expects `.css`, `.scss`, `.html`, `.htm` and `.fish` to load `clean-code`); `grep -L '## Sources'` over the 12 files printed nothing; `wc -l .claude/rules/*.md` shows no file over 40 (max 40); `grep -L -E "this file wins|doesn't load for"` over the 11 language files printed nothing; `python3 -m py_compile .claude/skills/*/scripts/*.py` and `node --check .claude/workflows/*.js` passed; `grep -c "rules/" $S/sample/specs/001-x/plan.md` printed `6` (S6 output, not rerun).

Earlier findings: F1 fixed (`clean-code.md:3` now covers `css,scss,html,htm`; `css.md:9` and `html.md:9` say which general rules apply), F2 fixed (`fish` in the `clean-code.md` glob), F3 fixed (`react.md:28` names a concrete signal).

No findings.
