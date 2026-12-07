# Fix: Tidy docs scan reports false stale paths

Status: Done · Created: 2026-12-07 · Approved: 2026-12-07 · Done: 2026-12-07

## Current behaviour

`tidytool.py scan` reports 18 stale doc items on this repo, all false: git refs (`refs/heads/main`, `origin/HEAD`), example branch names (`build/word-count`), files that eval fixture briefs ask an agent to create, and the generated plugin copies of skills (`plugin/skills/*/SKILL.md`), which name files of the project they run in. Uncommitted files also show as missing (011 F3).

## Expected behaviour

The scan skips git refs and branch-like names, skill folders wherever they sit (any folder holding SKILL.md), eval fixtures, and counts untracked files on disk as existing.

## Cause

`specs/011-tidy F3`: `DOC_SKIP_PREFIXES` in `.claude/skills/potato-tidy/scripts/tidytool.py:50` skips only `specs/` and `.claude/`; the suffix match at :211 uses tracked files only. Run 2026-12-07: docs list of 18 items, none a real stale path.

## Test

- `tests/test_tidytool.py` `DocsScanTest` (6 tests: a missing file is still reported, a branch prefix with a file extension is still checked; git refs and branch names, skill folders anywhere, nested specs/ folders and untracked files on disk are not reported); run with `python3 -m unittest tests.test_tidytool`

## Change

- `.claude/skills/potato-tidy/scripts/tidytool.py`: `project_doc()` skips docs in any folder holding `SKILL.md` and in any `specs/` folder; `git_ref()` drops `refs/`, `origin/`, `upstream/` tokens and branch-like names without a file extension; `untracked_files()` adds files on disk that git does not track yet to the name match. Docstring updated.
- `tests/test_tidytool.py`: the tests above.

## Evidence

- Before: `python3 -m unittest tests.test_tidytool` → `FAILED (failures=4)`; `tidytool.py scan` on this repo listed 18 docs items, all false.
- After: `OK` (6 tests); `tidytool.py scan` on this repo → `docs: []`.

## Decisions

- Branch-like names are skipped only without a file extension, so a missing `build/out.js` is still reported.
- Source: potato-tidy (finding) · Where: specs/011-tidy F3
