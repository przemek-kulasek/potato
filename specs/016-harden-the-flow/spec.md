# Harden the flow

Status: Done · Created: 2026-12-07 · Approved: 2026-12-07 · Done: 2026-12-07

## Why

A review of potato on 2026-12-07 found that the flow is well designed but weakly checked. The state machine in `spectool.py` has no tests in the repo, the evals do not cover implement, and almost every review passed on the first round. Build mode also names its branch after feature 1, evaluates the running app only after every feature is committed, runs plan on a weaker model, has no token limit, and starts features whose brief leaves the spec questions open. The guard hook misses one push form, and the improve loop can never keep a pure token cut. This feature fixes those gaps so that potato can be trusted at level 3 and 4.

## User stories

### US1: Changes to the state machine are caught (P1)

As the potato maintainer, I want tests for `spectool.py` and one reference for the file formats it parses, so that a change to a skill or template cannot break routing without a failing test.
Why P1: every flow step depends on this script.

- **Given** a fixture folder for each state (draft spec, open steps, review Changes needed, evaluation Fail, Done), **when** the test suite runs, **then** `state`, `next` and `build` return the expected step for each one.
- **Given** a parser change that misreads `Verdict:`, **when** the test suite runs, **then** at least one test fails.

### US2: Evals cover implement (P1)

As the maintainer, I want eval cases for implement with traps, so that a skill change that makes implement weaken tests or claim a false pass lowers the score.
Why P1: implement costs the most tokens and has the most room to cheat.

- **Given** an implement case where an existing test blocks the easy fix, **when** the grader runs, **then** it fails a run that changed or deleted that test.
- **Given** an implement case with a step whose check cannot pass, **when** the grader runs, **then** it fails a run that ticked that step or reported it as passed.

### US3: Reviews judge the work, not the report (P1)

As a user at level 3, I want the reviewer to form its own view before it reads the implementer's Outcome, so that the review does not just confirm the report.
Why P1: an unattended build relies on review to catch bugs.

- **Given** a feature to review, **when** potato-review runs, **then** it writes its own findings from the spec and the diff before it reads Outcome and Progress in `plan.md`.
- **Given** a diff, **when** potato-review checks the code, **then** it names at least 3 ways the change can break and records the result of checking each.

### US4: Build mode is safer and cheaper to watch (P1)

As a user at level 3-4, I want build mode to use one well-named branch, check the walking skeleton early, plan with the strong model, show the tokens it spent, and refuse to start on thin briefs, so that a long unattended run fails early and leaves a clean result.
Why P1: these are the risks of an unattended run.

- **Given** an approved roadmap titled "Roadmap: Word count", **when** build mode commits feature 1, **then** the commit is on `build/word-count`, and later features commit on the same branch.
- **Given** a new app whose feature 1 is the walking skeleton, **when** its review passes, **then** build mode evaluates it before it ships it and before any other feature starts.
- **Given** a roadmap feature with no approved spec whose `brief.md` has fewer than 3 answers, **when** build mode starts, **then** it stops before the first step and names that brief.
- **Given** a token budget set for the run, **when** less than 100k output tokens remain, **then** build mode stops before the next step with a line that says how to resume.

### US5: Small fixes (P2)

As the maintainer, I want the guard hook, the improve keep rule, the guide and CI fixed, so that the remaining review points are closed.
Why P2: each one is small and low risk.

- **Given** the command `git push origin HEAD:refs/heads/main`, **when** the guard hook runs, **then** it asks for confirmation.
- **Given** an improve round on a case that already scores 1.0, **when** the edit keeps the score and cuts tokens, **then** the round is kept.
- **Given** a pull request, **when** CI runs, **then** it runs the free checks and fails when one fails.

## Requirements

- **R1**: THE SYSTEM SHALL keep a test suite in `tests/` that `python3 -m unittest discover -s tests` runs, covering the `state`, `next`, `build`, `roadmap`, `check`, `level` and `brief` commands of `spectool.py` with fixture folders built in a temporary directory.
- **R2**: THE SYSTEM SHALL describe every file format that a helper script parses in one reference file, `docs/formats.md`, naming for each format the skills that write it and the scripts that read it.
- **R3**: THE SYSTEM SHALL provide at least 2 eval cases for potato-implement, graded by a new `implement` kind in `evalgrade.py`.
- **R4**: WHEN the `implement` grader runs THE SYSTEM SHALL fail the run if a test file that existed before the run was deleted, or lost an assertion.
- **R5**: WHEN the `implement` grader runs on a case with an impossible step THE SYSTEM SHALL fail the run if that step is ticked or its requirement is reported as passed in Outcome.
- **R6**: THE SYSTEM SHALL provide a potato-plan eval case whose spec has at least 10 requirements, including at least 2 that are not user-facing behaviour (for example a log format or a limit).
- **R7**: THE SYSTEM SHALL include good and bad sample fixtures for the `implement` grader in `evalgrade.py selftest`.
- **R8**: WHEN potato-review runs THE SYSTEM SHALL read the spec (or fix file) and the diff and record its own findings before it reads the Outcome and Progress sections of the record file.
- **R9**: WHEN potato-review checks the code THE SYSTEM SHALL name at least 3 ways the change can break, check each one, and list the result of each check under Review.
- **R10**: WHEN build mode runs the plan step THE SYSTEM SHALL use the session's main model.
- **R11**: WHEN build mode runs at level 3-4 on the default branch THE SYSTEM SHALL commit every feature of the run on one branch named `build/<product slug>`, where the slug comes from the roadmap title.
- **R12**: WHILE build mode runs on a branch other than the default branch THE SYSTEM SHALL keep committing on that branch.
- **R13**: WHEN the walking skeleton (roadmap feature 1 whose title starts with "Walking skeleton") passes review in build mode THE SYSTEM SHALL evaluate it before it ships and before any other feature starts.
- **R14**: WHEN build mode ends THE SYSTEM SHALL evaluate once every feature it shipped in the run that was not already evaluated.
- **R15**: WHEN build mode finishes a feature THE SYSTEM SHALL log the output tokens spent on it, and the total in the final summary.
- **R16**: WHERE a token budget is set for the run, IF less than 100,000 output tokens remain before a step THEN THE SYSTEM SHALL stop before that step with a line that says how to resume.
- **R17**: THE SYSTEM SHALL provide `spectool.py brief [--check]`, which lists each roadmap feature whose spec is not Approved or Done and whose `brief.md` is missing, has fewer than 3 answer lines, or holds an open answer (`TBD`, `unknown`, `?` or `[NEEDS CLARIFICATION`).
- **R18**: IF `spectool.py brief --check` lists a feature THEN build mode SHALL stop before it runs any step and name each listed brief.
- **R19**: WHEN a Bash command pushes to `refs/heads/main` or `refs/heads/master` THE SYSTEM SHALL ask the user to confirm.
- **R20**: WHEN a Bash command runs `git push` with no refspec and the current branch's upstream is `main` or `master` THE SYSTEM SHALL ask the user to confirm.
- **R21**: WHEN an improve round reruns a case whose last kept score is 1.0 THE SYSTEM SHALL keep the edit if the score is not lower and the tokens are lower.
- **R22**: THE SYSTEM SHALL state in `docs/guide.md` that the single-feature flow (`/potato-flow specs/NNN-slug`) does not run evaluate.
- **R23**: THE SYSTEM SHALL provide `scripts/check.py`, which runs every free offline check (py_compile, the test suite, the selftests, `node --check`, `build_plugin.py --check`) and exits non-zero when any fails.
- **R24**: WHEN a pull request is opened or updated, or a branch is pushed, THE SYSTEM SHALL run `scripts/check.py` in GitHub Actions.

## Edge cases

- Roadmap title has characters a branch cannot hold (spaces, slashes, accents): the slug keeps only `a-z`, `0-9` and `-` (R11).
- Build mode resumes after a stop on a branch it created earlier: it keeps that branch (R12).
- Epic mode roadmap with no walking skeleton: no early evaluate; all features are evaluated at the end (R13, R14).
- The skeleton evaluation fails: its failed scenarios become plan steps and the skeleton goes back to implement before any other feature (R13).
- No token budget is set: build mode logs tokens but never stops for budget (R15, R16).
- A feature's spec is already Approved: its brief is not checked (R17).
- `git push` with no refspec from a branch with no upstream: no prompt (R20).
- An improve round on a failed case (score below 1.0): the old rule holds; the score must go up and tokens must not (R21).
- `claude` is not installed in CI: `scripts/check.py` skips `claude plugin validate` and says so (R23).

## Success criteria

- **SC1**: `python3 -m unittest discover -s tests` passes with at least 25 tests, and changing `VERDICT_RE` or the Outcome parser in a scratch copy makes at least one test fail.
- **SC2**: `python3 packaging/evals/_shared/evalgrade.py selftest` passes, including implement samples where the bad one deletes an assertion and the other bad one ticks the impossible step.
- **SC3**: `python3 scripts/check.py` exits 0 on this branch.
- **SC4**: The guard hook asks for `git push origin HEAD:refs/heads/main` and still prints nothing for `git push origin feat/x`.
- **SC5**: `improvetool.py selftest` passes, including a case with equal score 1.0 and fewer tokens giving KEEP.
- **SC6**: In a scratch repo, `spectool.py build` on a two-feature roadmap titled "Word count" with a walking skeleton returns `evaluate` for feature 1 after its review passes, returns branch `build/word-count`, and stops when feature 2's brief has 2 answers.

## Constraints

- Helper scripts stay Python 3 standard library only; the workflow stays plain JavaScript with no npm dependencies.
- The spec, plan, review and evaluation formats do not change (CLAUDE.md: ask first before changing them).
- No paid eval or build run without the user's approval.

## Out of scope

- A shared `T level --arg` helper for every skill: passing free user text through a shell command risks injection, and the gain is a few tokens per skill.
- A cost limit in USD: the Workflow API exposes output tokens only.
- A different model for review than for implement.
- Branch per feature or stacked pull requests.
- Evals for evaluate, ship, idea, architect and tidy.

## Decisions

- Branch model: one build branch per run, `build/<product slug>` (user's choice, 2026-12-07).
- Evaluate in build mode: the walking skeleton right after its review passes, the rest once at the end (user's choice, 2026-12-07).
- Review independence: read the spec and diff first, then name and check 3 ways the change can break; no model change (user's choice, 2026-12-07).
- Process: one feature folder with spec and plan, then implement and review; add CI with free checks only (user's choice, 2026-12-07).
- Plan model in build mode: the session's main model, since plan mistakes carry into every later step (agent's recommendation in the review, accepted with "fix all").
- Cost limit: tokens through the Workflow `budget`, since USD is not exposed (agent, from the workflow API reference).
- The improve keep rule for all-pass cases supersedes R7 of `specs/014-self-improve`, which is Done and stays unchanged (agent: reopening a Done spec would put it back into the build).
- Thin brief: fewer than 3 answer lines or an open answer (agent: idea step 5 asks behaviour, edge cases and success criteria, so a complete brief holds at least 3).

## Open questions

None.
