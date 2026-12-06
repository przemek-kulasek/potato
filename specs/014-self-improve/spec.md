# Self-improve

Status: Done · Created: 2026-12-06 · Approved: 2026-12-06 · Done: 2026-12-06

## Why

Process evals (feature 12) show how well potato works, but the maintainer still has to read failing transcripts and guess which skill edit helps. The maintainer wants a skill that does that loop: run the evals, find the weak or costly cases, propose skill edits, test them, and keep only an edit that raises quality without raising tokens. A human stays in control of what is applied.

## User stories

### US1: Automatic improvement loop (P1)

As the maintainer, I want one skill that runs the evals, reads the transcripts of failing or costly cases and proposes skill edits, so that I do not do the analysis by hand.
Why P1: this is the core of the feature.

- **Given** an eval report with a failing case, **when** the maintainer runs the improve skill, **then** it reads that case's transcript and proposes an edit to the skill that caused the failure.
- **Given** all cases pass, **when** the skill runs, **then** it picks the costliest case by tokens and proposes an edit that reduces them.
- **Given** no user is present, **when** the skill runs, **then** it finishes the whole loop without asking anything until the final approval.

### US2: Keep an edit only if it is better (P1)

As the maintainer, I want an edit kept only when the score goes up and tokens do not, so that changes never make potato worse or dearer.
Why P1: without this rule the loop can degrade the skills.

- **Given** a proposed edit, **when** the evals are rerun with it, **then** the edit is kept only if the score is higher and tokens are not higher than before.
- **Given** a proposed edit that does not meet that rule, **when** the rerun finishes, **then** the edit is dropped and the report says why.

### US3: Report and approval before applying (P1)

As the maintainer, I want a report and a question before any edit lands, so that I decide what changes.
Why P1: the user chose to approve before applying.

- **Given** the loop has finished, **when** it reports, **then** it shows scores before and after, tokens, time and the proposed diff.
- **Given** the report, **when** the maintainer approves, **then** the kept edits are applied; **when** the maintainer declines, **then** no skill file changes.

### US4: Safe to run unattended (P2)

As the maintainer, I want the loop bounded by rounds and a cost cap, so that it cannot run away.
Why P2: it works without bounds in a small case, but bounds are needed for real use.

- **Given** a cost cap, **when** the spend reaches it, **then** the loop stops and reports what it has.

## Requirements

- **R1**: THE SYSTEM SHALL provide a skill `potato-improve` that runs the eval loop.
- **R2**: WHEN the skill starts, THE SYSTEM SHALL run the evals and read the resulting report.
- **R3**: WHEN a case failed, THE SYSTEM SHALL read its transcript and propose an edit to the skill file it blames.
- **R4**: IF no case failed, THEN THE SYSTEM SHALL propose an edit aimed at the case with the most tokens.
- **R5**: THE SYSTEM SHALL try each proposed edit in a scratch copy of the plugin and never change the real skill files during the loop.
- **R6**: WHEN an edit is tried, THE SYSTEM SHALL rerun the affected cases with `--runs 3` and compare the score and tokens with the run before the edit.
- **R7**: THE SYSTEM SHALL keep an edit only if the score is higher and tokens are not higher.
- **R8**: THE SYSTEM SHALL propose at most one edit per round and stop after a maximum number of rounds, default 3.
- **R9**: WHEN the loop ends, THE SYSTEM SHALL show a report with scores before and after, tokens, wall time and the diff of every kept edit.
- **R10**: WHEN the report is shown, THE SYSTEM SHALL ask the user before applying any edit, and apply nothing if the user declines.
- **R11**: WHERE `--max-cost-usd C` is given, THE SYSTEM SHALL stop when the spend reaches C and report the partial results.
- **R12**: WHEN no edit is kept, THE SYSTEM SHALL say so in the report and ask nothing about applying.
- **R13**: THE SYSTEM SHALL change only skill, rule or workflow files, never the eval cases or graders.

## Edge cases

- The baseline evals fail to run: stop, report the error, change nothing (R2).
- An edit raises the score but also tokens: dropped (R7).
- An edit makes a different case fail: the score falls, so it is dropped (R7).
- The eval results are noisy and an edit gains less than one case: it is dropped, since the score must be higher over 3 runs (R6, R7).
- The proposed edit touches an eval grader: refused (R13).
- The cost cap is reached mid-round: the round counts as not finished and its edit is dropped (R11).

## Success criteria

- **SC1**: On a seeded weak skill, one loop proposes an edit and the rerun shows a higher score.
- **SC2**: An edit that raises tokens is dropped in 100% of test runs.
- **SC3**: With the user declining, no file under `.claude/skills/` or `plugin/` differs afterwards.
- **SC4**: The report lists score before and after, tokens, time and the diff.
- **SC5**: A run stops within one case of a stated cost cap.

## Constraints

- Built on the process evals (`scripts/run_evals.py`, feature 12).
- The loop runs on its own, then shows the report and asks before applying (user's choice in the brief).

## Out of scope

- Applying edits without asking.
- Editing eval cases, graders or fixtures.
- Comparing potato versions beyond before and after one edit.
- Scheduling the loop (for example weekly).

## Decisions

- Edits: the loop edits the plugin's skills in `plugin/skills/` of the scratch copy and loads them with `--plugin-dir`, never files under `.claude/`, which Claude Code guards with a permission prompt; the user still approves before anything reaches the repo (user's choice, 2026-12-06).

- Autonomy: automatic loop, report, ask before applying (user's choice in the brief).
- Keep rule: score higher and tokens not higher (from the roadmap and brief).
- Reruns per edit: 3 (decided by agent at level 3, the eval guidance says use `--runs 3` before keeping a change).
- Max rounds: 3 by default (decided by agent at level 3, bounds cost and time).
- Edit scope: skills, rules and workflows only (decided by agent at level 3, changing graders would let the loop game the score).
- Edits tried in a scratch copy (decided by agent at level 3, keeps real files safe until approval).
- Approved by agent at level 3.

## Open questions

None.
