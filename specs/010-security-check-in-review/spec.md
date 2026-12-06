# Security check in review

Status: Done · Created: 2026-12-06 · Approved: 2026-12-06 · Done: 2026-12-06

## Why

potato-review checks for security problems only as one line in its code read, next to bugs, scope and rules. Changes to authentication, input handling, secrets or dependencies carry the highest risk and deserve a dedicated pass. Claude Code ships a native `/security-review` that does this pass. Review should run it for exactly those diffs and put its findings in the same review table, so one verdict covers both, without a new skill to maintain.

## User stories

### US1: Security check for risky diffs (P1)

As a developer whose feature touches authentication, input handling, secrets or dependencies, I want potato-review to run the native security review, so that security problems are found before ship.
Why P1: this is the feature.

- **Given** a feature diff that changes login code, **when** potato-review runs, **then** it runs `/security-review` and adds each finding as a row in the review table.
- **Given** a diff that adds a package to a dependency manifest, **when** potato-review runs, **then** it runs `/security-review`.
- **Given** `/security-review` reports a high severity finding, **when** the review is recorded, **then** the verdict is `Changes needed`.

### US2: No extra cost for safe diffs (P1)

As a developer whose change only touches docs or unrelated logic, I want the security check skipped, so that review stays fast.
Why P1: running it on every diff wastes time and tokens.

- **Given** a diff that touches none of the four areas, **when** potato-review runs, **then** it does not run `/security-review` and the Review section says why.

### US3: Works when the native check is missing (P2)

As a user of another agent or an older Claude Code, I want review to still finish, so that the flow does not break.
Why P2: potato skills stay tool-agnostic where possible.

- **Given** `/security-review` is not available, **when** a risky diff is reviewed, **then** review finishes with its own checks and notes that the security check was skipped and why.

## Requirements

- **R1**: WHEN potato-review reads a diff that changes authentication or authorization, input handling (parsing, validation, queries, file paths, shell commands built from input), secrets or credentials handling, or dependencies (manifests or lock files) THE SYSTEM SHALL run Claude Code's native `/security-review` on that diff.
- **R2**: WHEN the diff touches none of the areas in R1 THE SYSTEM SHALL not run `/security-review` and SHALL write `Security check: not needed (<reason>)` under Review.
- **R3**: WHEN `/security-review` reports findings THE SYSTEM SHALL add each finding in a file the diff changed as one row in the review table, with `Where`, severity and the finding text, and `security-review` named in Finding.
- **R4**: THE SYSTEM SHALL keep the severity `/security-review` gives (high, medium, low) and apply the existing verdict rule, so any high or medium finding makes the verdict `Changes needed`.
- **R5**: IF a `/security-review` finding is about the same place and problem as a finding from the reviewer's own checks THEN THE SYSTEM SHALL record it once.
- **R6**: WHEN `/security-review` ran THE SYSTEM SHALL write `Security check: ran (<areas>), <n> findings` under Review.
- **R7**: IF `/security-review` is not available or fails THEN THE SYSTEM SHALL finish the review with its own checks and write `Security check: skipped (<cause>)` under Review.
- **R8**: THE SYSTEM SHALL apply R1-R7 to fixes (`fix.md`) as well as features, at every autonomy level.
- **R9**: WHEN the verdict is `Changes needed` THE SYSTEM SHALL hand security findings to implement the same way as other findings.

## Edge cases

- `/security-review` reports a finding in a file the feature did not change: not recorded (R3).
- Only a lock file changed: dependencies area, the check runs (R1).
- `/security-review` reports no findings: Review says `ran, 0 findings`; verdict depends on other findings only (R4, R6).
- Same SQL injection found by the reviewer and by `/security-review`: one row (R5).
- Running outside Claude Code or the command errors: review completes, skip noted with the cause (R7).
- Large diff split across agents: the security check runs once for the whole diff (R1).

## Success criteria

- **SC1**: On a sample diff that adds an unvalidated query parameter to a database query, review runs `/security-review` and the table has a high or medium security row with verdict `Changes needed` (pass/fail).
- **SC2**: On a sample diff that only edits a README, review does not run `/security-review` and writes `Security check: not needed` (pass/fail).
- **SC3**: With `/security-review` unavailable, review on a risky diff still writes a verdict and `Security check: skipped` (pass/fail).
- **SC4**: potato-review SKILL.md grows by at most 8 lines and no new skill is added.

## Constraints

- Reuse Claude Code's native `/security-review`; no new skill (user's choice in the brief).
- Plain Markdown records that any agent can read (potato convention).

## Out of scope

- A separate potato security skill or custom security rules.
- Running the security check outside potato-review (spec, plan, implement, ship).
- A flag to force or disable the check per run.
- Dependency vulnerability scanning with external services or databases.

## Decisions

- Which diffs trigger the check: changes to auth, input handling, secrets or dependencies, judged from the diff by the reviewer (decided by agent at level 3: matches the brief exactly and needs no fixed keyword list).
- Severity: keep `/security-review` severity and the existing verdict rule (decided by agent at level 3: one rule for every finding keeps the verdict predictable).
- Findings outside the changed files are dropped (decided by agent at level 3: review judges this feature, not the whole branch).
- Duplicates with the reviewer's own findings are recorded once (decided by agent at level 3: avoids double steps in the plan).
- Missing or failing `/security-review` skips the check with a note, it does not block (decided by agent at level 3: keeps skills tool-agnostic and the flow running).
- Applies to fixes and every level (decided by agent at level 3: a fix can touch the same risky areas).
- No force or disable flag (decided by agent at level 3: not in the brief; can be added later).
- Approved by agent at level 3.

## Open questions

None.
