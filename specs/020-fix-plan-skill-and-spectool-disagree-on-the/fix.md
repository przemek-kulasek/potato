# Fix: Plan skill and spectool disagree on the walking skeleton

Status: Done · Created: 2026-12-07 · Approved: 2026-12-07 · Done: 2026-12-07

## Current behaviour

potato-plan treats a feature as the walking skeleton when `brief.md` says `Roadmap: feature 1` of a new app, which feature 1 of an epic roadmap also says; spectool build uses roadmap feature 1 whose title starts with `Walking skeleton`.

## Expected behaviour

potato-plan uses the same rule as spectool and docs/formats.md: roadmap feature 1 whose title starts with `Walking skeleton`.

## Cause

`specs/009-skeleton-local-env-and-observability F2`: `.claude/skills/potato-plan/SKILL.md:36` versus `SKELETON_RE` and `build()` in `.claude/skills/potato-spec/scripts/spectool.py` (specs/016-harden-the-flow R13).

## Test

- `tests/test_skill_rules.py` `SkeletonRuleTest`: potato-plan names the title rule and not the brief rule, and potato-idea titles the skeleton; run with `python3 -m unittest tests.test_skill_rules`

## Change

- `.claude/skills/potato-plan/SKILL.md`: the skeleton rule applies to roadmap feature 1 whose title starts with `Walking skeleton`.
- `.claude/skills/potato-idea/SKILL.md`: the skeleton is titled `Walking skeleton`; in epic mode no feature title starts with it.
- `tests/test_skill_rules.py`: keeps the skill text in step with `SKELETON_RE` in spectool.

## Evidence

- Before: `python3 -m unittest tests.test_skill_rules` → `FAILED (failures=2)`.
- After: `OK` (2 tests); `python3 scripts/check.py` → all passed.

## Decisions

- Source: potato-tidy (finding) · Where: specs/009-skeleton-local-env-and-observability F2
