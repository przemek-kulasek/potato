# Fix: Public helper functions without type hints

Status: Done · Created: 2026-12-07 · Approved: 2026-12-07 · Done: 2026-12-07

## Current behaviour

Public functions lack type hints: 20 in `spectool.py` (for example `state`, `check`, `next_step`), `make_rewriter` in `scripts/build_plugin.py:51`, `write_text` in `setuptool.py:34`, `cap` and `case` in `run_skills` and `run_build` of `scripts/run_evals.py`, `load_builder`, `Mapper.__init__`, `Mapper.source` and `quiet` in `improvetool.py`. Also specs/012-plugin-packaging F1, specs/013-process-evals F5, specs/014-self-improve F1.

## Expected behaviour

`rules/python.md`: "Add type hints to every public function signature."

## Cause

`specs/005-idea-to-roadmap F3`: grep of `^def` without `->`, 2026-12-07.

## Test

- `tests/test_code_rules.py` `TypeHintTest`: every module-level function and class method without a leading underscore in the helper scripts, hooks, `scripts/` and `evalgrade.py` has a return type and typed parameters; run with `python3 -m unittest tests.test_code_rules`

## Change

- Type hints on 55 public functions in `spectool.py`, `guard-main.py`, `board.py`, `mdtool.py`, `improvetool.py`, `langtool.py`, `setuptool.py`, `build_plugin.py` and `run_evals.py`, with `collections.abc` and `types` imported as modules (rules/python.md).
- `tests/test_code_rules.py`: keeps the rule enforced for new functions.

## Evidence

- Before: `python3 -m unittest tests.test_code_rules` → FAIL listing 55 functions.
- After: OK; each changed script imports cleanly (the hints are evaluated at definition time); `python3 scripts/check.py` → all passed.

## Decisions

- Covers every helper script, not only the four the findings named, since the test checks the rule everywhere. Nested helper functions are left out: they are not public.
- Source: potato-tidy (finding) · Where: specs/005-idea-to-roadmap F3
