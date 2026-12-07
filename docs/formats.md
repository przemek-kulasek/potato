# potato file formats

The helper scripts parse these formats. A skill that writes one of them must keep the exact markers below, and a change to any marker needs a change to the scripts that read it and to `tests/test_spectool.py`. The skills and templates hold the full layout; this file lists only what the scripts depend on.

| Format | Written by | Read by |
|---|---|---|
| Status line | spec, plan, fix, idea, architect, ship, tidy | `spectool.py`, `board.py`, `tidytool.py` |
| spec.md sections | potato-spec (`template.md`) | `spectool.py check`, `evalgrade.py` |
| plan.md Steps | potato-plan, potato-review, potato-evaluate | `spectool.py state`, `build`, `board.py`, `evalgrade.py` |
| plan.md Outcome | potato-implement | `spectool.py state`, `build`, `evalgrade.py` |
| Review block | potato-review | `spectool.py`, `board.py`, `tidytool.py`, `evalgrade.py` |
| Evaluation block | potato-evaluate | `spectool.py build` |
| fix.md Evidence | potato-fix, potato-tidy (`tidytool.py open`) | `spectool.py state`, `next` |
| roadmap.md | potato-idea (`template.md`) | `spectool.py roadmap`, `build`, `brief`, `board.py` |
| brief.md | potato-idea | `spectool.py brief`, `build` |
| settings.md | `spectool.py level`, `board.py`, potato-setup | `spectool.py level` |
| Agent decisions | every flow skill at level 3-4 | `spectool.py build`, `board.py` |

## Status line

The first line that starts with `Status:` holds the state as its first word: `Draft`, `Approved` or `Done`. Anything after the word is free (`· Created: <date> · Approved: <date>`).

## spec.md

- Sections, each a `##` heading and never empty (`None.` counts): Why, User stories, Requirements, Edge cases, Success criteria, Constraints, Out of scope, Decisions, Open questions.
- Stories: `### USn: <title> (Pn)`, each with at least one line holding Given, when and then in that order.
- Requirements: `- **Rn**: <EARS>`, where EARS starts with THE, WHEN, WHILE, IF or WHERE and contains SHALL. Ids are unique.
- Success criteria: `- **SCn**: <measurable outcome>`.
- Open questions holds only `None.`, and no `[NEEDS CLARIFICATION: ...]` marker or `<placeholder>` is left anywhere outside code and HTML comments.

## plan.md

- Steps, under `## Steps`: `- [ ] **Sn**: <what> · covers Rn · check: <command>`. A ticked step is `- [x]`. Steps added by review read `**Sn** (review Fn)`, by evaluate `**Sn** (eval En)`. A step may go on over indented lines (sub-bullets, blank lines between them); scripts read the tick and the `**Sn**` from the first line only.
- Progress, under `## Progress`: `<YYYY-MM-DD HH:MM> Sn: done, <check> passed`.
- Outcome, under `## Outcome`: `Not started.` until implement fills it. Then a table whose rows start with the requirement id and end with the result: `| R1 | <evidence> | pass |`. A row counts as met when its last cell starts with `pass` or `met`.

## Review block

Review writes it at the end of `plan.md` (or `fix.md`) and replaces any older one.

```text
## Review

Date: <YYYY-MM-DD> · Verdict: Pass | Changes needed
Security check: ran (<areas>), <n> findings | not needed (<reason>) | skipped (<cause>)

Break checks:
- <way the change can break>: <how checked>, <result>

| # | Severity | Where | Req | Finding |
|---|---|---|---|---|
| F1 | high | `path:line` | R2 | what is wrong and how it shows |
```

- The verdict is the first word after `Verdict:` inside `## Review`, so `Changes needed` reads as `Changes`. A `Verdict:` outside the section is ignored.
- Finding rows are the lines that start with `| F`. Severity is `high`, `medium` or `low`. A row marked `fixed`, or named on a line with `accept` under Review, is closed for tidy.
- `Break checks:` lines never start with `| F` or `Verdict:`, so no script reads them.

## Evaluation block

Evaluate writes it at the end of `plan.md` and replaces any older one.

```text
## Evaluation

Date: <YYYY-MM-DD> · Result: Pass | Fail · Started with: `<command>`

| # | Scenario | How | Result | Evidence |
|---|---|---|---|---|
| E1 | US1: Given ..., when ..., then ... | CLI, no browser | Pass | `wc a.txt` printed `3` |
```

The result is the first word after `Result:` inside `## Evaluation`. When `## Evaluation` comes after `## Review` and a ticked `(eval En)` step exists, the review predates the fixes and runs again.

## fix.md

`## Evidence` is filled when it is not empty and holds no `<placeholder>`. The review block is the same as in `plan.md`.

## roadmap.md

- Title `# Roadmap: <product>`. The build branch is `build/<slug of product>`.
- Sections: Product, Decisions, Features, Out of scope.
- Features table: `| # | Feature | Folder | Needs |`, one row per feature: a number, a title, the folder in backticks (`specs/NNN-slug`) and the numbers it needs, comma-separated, or `-`.
- Feature 1 whose title starts with `Walking skeleton` is the walking skeleton. Build mode evaluates it before it ships.

## brief.md

```text
# Brief: <feature>

Roadmap: feature <n> · Needs: <numbers or ->

<one paragraph: what the feature does for the user and why>

- <question>: <answer>
- <question>: <answer> (decided by agent)
```

An answer line is `- <question>: <answer>`. Build mode needs at least 3 answer lines and no open answer (empty, `TBD`, `unknown`, `?`, or one holding `[NEEDS CLARIFICATION`) for every feature without an approved spec.

## settings.md

`Level: <1-4>` on its own line. Missing file or line: level 2.

## Agent decisions

Any line containing `decided by agent` (or `decided by the agent`) counts as one decision the agent made for the user.
