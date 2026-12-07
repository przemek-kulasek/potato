# Process evals

Status: Done · Created: 2026-12-06 · Approved: 2026-12-06 · Done: 2026-12-06

## Why

potato has no way to tell whether a change to a skill makes the process better or worse. The maintainer needs a small, cheap, repeatable check that grades outcomes (not wording) for single skills and for one whole build, and that reports cost (tokens, time, agents, rounds, questions). Self-improve (the next feature) runs on top of it.

## User stories

### US1: Skill cases with computed graders (P1)

As the maintainer, I want about 15 eval cases for the skills, each graded by a computed check, so that I see which skills work.
Why P1: this is the core of the feature.

- **Given** the plugin, **when** the maintainer runs the skill evals, **then** each case reports pass or fail from a computed grader and the run prints a score.
- **Given** a router case with a bug report, a feature idea and a spec folder, **when** it runs, **then** the grader checks that the router picked the fix path, the idea path and the next flow step respectively.
- **Given** a spec case, **when** the spec skill finishes, **then** the grader checks that the spec passes the spec checker.
- **Given** a plan case, **when** the plan skill finishes, **then** the grader checks that every spec requirement is covered by a plan step.
- **Given** a review case with a seeded bug, **when** the review skill finishes, **then** the grader checks that the review recorded the bug as a finding.
- **Given** a fix case, **when** the fix skill finishes, **then** the grader checks that a failing test was written before the fix.

### US2: One end-to-end build (P1)

As the maintainer, I want one tiny app built end to end at level 3 and graded on outcome, so that I see whether the whole flow delivers.
Why P1: skill cases do not show whether the steps work together.

- **Given** a short app brief and level 3, **when** the build eval runs, **then** the app exists, its tests pass and every spec requirement is met, and the result is pass or fail.

### US3: Flow metrics (P1)

As the maintainer, I want tokens, time, agent count, rounds and questions asked for the build, so that I can see the cost of a change.
Why P1: quality without cost hides regressions.

- **Given** a finished build eval, **when** it reports, **then** it lists tokens, wall time, agent count, review rounds and questions asked.
- **Given** the build was run at level 3, **when** it reports, **then** questions asked is shown so a value above 0 is visible.

### US4: Cheap by default, careful on demand (P2)

As the maintainer, I want one run by default, three runs before I keep a change, and a cost cap, so that evals stay cheap.
Why P2: the evals work without it, but cost control is needed to use them often.

- **Given** no options, **when** the maintainer runs the evals, **then** each case runs once.
- **Given** `--runs 3`, **when** the maintainer runs the evals, **then** each case runs three times and the score is the average.
- **Given** a cost cap, **when** the spend reaches it, **then** the run stops and reports the partial results.

### US5: With and without potato (P2)

As the maintainer, I want the score with potato next to the score without it, so that I see what potato adds.
Why P2: it proves value but is not needed to grade a case.

- **Given** a plugin run, **when** it reports, **then** it shows the score with and without potato.

## Requirements

- **R1**: THE SYSTEM SHALL provide about 15 skill eval cases that `claude plugin eval` runs against the potato plugin.
- **R2**: THE SYSTEM SHALL grade every case with a computed check on the files or output the skill produced, not with a judge of wording alone.
- **R3**: WHEN a router case runs, THE SYSTEM SHALL pass it only if the router picked the expected next step.
- **R4**: WHEN a spec case runs, THE SYSTEM SHALL pass it only if the spec checker prints OK for the resulting spec.
- **R5**: WHEN a plan case runs, THE SYSTEM SHALL pass it only if every spec requirement is traced to at least one plan step.
- **R6**: WHEN a review case runs on code with a seeded bug, THE SYSTEM SHALL pass it only if the review recorded a finding that names the bug.
- **R7**: WHEN a fix case runs, THE SYSTEM SHALL pass it only if a test that failed before the fix exists and passes after it.
- **R8**: THE SYSTEM SHALL provide one build eval that builds a tiny app from a short brief at level 3 with no user present.
- **R9**: WHEN the build eval finishes, THE SYSTEM SHALL grade the outcome: the app starts, its tests pass and every spec requirement is marked met.
- **R10**: WHEN the build eval finishes, THE SYSTEM SHALL report tokens, wall time, agent count, review rounds and questions asked.
- **R11**: THE SYSTEM SHALL run each case once unless the maintainer passes `--runs N`.
- **R12**: WHERE `--runs N` is given, THE SYSTEM SHALL run each case N times and report the average score.
- **R13**: THE SYSTEM SHALL accept a cost cap per run, and IF the spend reaches it THEN THE SYSTEM SHALL stop and report the partial results.
- **R14**: WHEN a run finishes, THE SYSTEM SHALL keep the transcripts of every case so the maintainer can read them.
- **R15**: WHEN the skill evals finish, THE SYSTEM SHALL report the score with and without potato.
- **R16**: THE SYSTEM SHALL run the evals without touching the real project files, using a scratch copy for each case.
- **R17**: THE SYSTEM SHALL write one report that holds the case scores and the build metrics, in a form the self-improve feature can read.

## Edge cases

- A case times out: it counts as a fail and the run goes on (R2).
- The cost cap is reached in the middle of the build eval: the build counts as not finished and the report says so (R13).
- A case produces no output file: it fails with the missing file named (R2).
- The grader itself errors: the case is marked as an error, not a pass (R2).
- The agent asks a question during the build eval: the question is counted and shown (R10).

## Success criteria

- **SC1**: A default run of all skill cases finishes with a score and no manual step.
- **SC2**: Each case grader returns pass on a known good sample and fail on a known bad sample.
- **SC3**: The review case with a seeded bug fails when the seeded bug is removed from the review's findings.
- **SC4**: The report for a build lists all five metrics.
- **SC5**: A run stops within one case of a stated cost cap.

## Constraints

- The skill cases use the native `claude plugin eval`; the build metrics are added where it cannot measure them (user's choice).
- Based on Anthropic's eval guidance: grade the outcome, start small, read transcripts.

## Out of scope

- Comparing one potato version against another (roadmap: only with and without potato).
- Changing skills from eval results (that is self-improve).
- Evals for every skill; about 15 cases only.
- Deploying or hosting the evals in CI.

## Decisions

- Method: native plugin eval plus flow metrics, combined where needed (user's choice in the brief).
- Size: about 15 cases and 1 build (user's choice in the brief).
- Runs: one by default, `--runs 3` before keeping a change, with a cost cap (from the brief).
- With and without potato report: included, since the plugin eval gives it by default and the roadmap allows it (decided by agent at level 3, cheap and shows value).
- Which five graders: router, spec, plan, review and fix, as named in the brief (from the brief).
- Build app: a tiny app chosen at plan time (decided by agent at level 3, it is a design detail).
- Approved by agent at level 3.

## Open questions

None.
