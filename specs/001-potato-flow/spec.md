# potato-flow

Status: Done · Created: 2026-11-29 · Approved: 2026-11-29 · Done: 2026-12-05

## Why

After the spec and plan are approved, the user still has to start `/potato-implement`, clear the context, start `/potato-review`, and repeat when the review asks for changes. These steps are mechanical, so the user waits at the keyboard for no reason. potato-flow runs the implement and review loop on its own, each step in a fresh context, and stops only where a human must decide. This moves potato from L3 toward L4 while keeping the human gates for the spec, the plan, permissions and git.

## User stories

### US1: Run the loop to a review verdict (P1)

As a developer with an approved spec and plan, I want one command to implement and review the feature, so that I come back to a reviewed result instead of starting each step by hand.
Why P1: this is the feature.

- **Given** a feature whose spec and plan are approved, **when** I run `/potato-flow specs/NNN-slug`, **then** it runs implement and then review, each in a fresh context, and stops with `Next: /potato-ship specs/NNN-slug` when the review passes.
- **Given** a review that says `Changes needed`, **when** the loop continues, **then** potato-flow runs implement again and then review again, up to the round limit.
- **Given** the round limit is reached without a pass, **when** the last review ends, **then** potato-flow stops and reports the open findings.

### US2: Stop at human gates (P1)

As a developer, I want potato-flow to stop or pause wherever a human must decide, so that it never approves, answers or touches git for me.
Why P1: the human gates are what make the flow safe at L3.

- **Given** a feature whose spec or plan is not approved, **when** I run potato-flow, **then** it runs no step and names the skill to run first.
- **Given** a step that needs a permission not granted yet, **when** it reaches that action, **then** the run pauses, I see the request in my session, and the step continues after I approve.
- **Given** a step that needs an answer from me, **when** it reaches that point, **then** the loop stops and potato-flow shows the question and how to continue.

### US3: Follow progress while I keep working (P2)

As a developer, I want the run to work in the background and report each step, so that I can keep using my session and see where the run is.
Why P2: useful for trust and debugging, not needed for the loop to work.

- **Given** a running potato-flow, **when** a step ends, **then** I see the step and its result, and at the end one `Next:` line.
- **Given** a running potato-flow, **when** I stop it, **then** the current step ends and no further step starts.

## Requirements

- **R1**: WHEN potato-flow starts on a folder THE SYSTEM SHALL read the spec, plan, fix and review status from the files in that folder and pick the next step from them.
- **R2**: IF the spec or the plan is not approved THEN THE SYSTEM SHALL run no step and name the skill to run first.
- **R3**: WHEN the plan has open steps or no Outcome THE SYSTEM SHALL run `/potato-implement` on the folder in a fresh context.
- **R4**: WHEN the Outcome is filled in and there is no review verdict THE SYSTEM SHALL run `/potato-review` on the folder in a fresh context that holds nothing from the implement step's conversation.
- **R5**: WHEN the review verdict is `Changes needed` and the round limit is not reached THE SYSTEM SHALL run implement and then review again.
- **R6**: THE SYSTEM SHALL use a round limit of 2 implement and review rounds by default and let the user change it when starting the run.
- **R7**: WHEN the review verdict is `Pass` THE SYSTEM SHALL stop and show `Next: /potato-ship specs/NNN-slug`.
- **R8**: IF the round limit is reached without a pass THEN THE SYSTEM SHALL stop and show the open findings.
- **R9**: WHEN a review in the loop ends with `Changes needed` THE SYSTEM SHALL have the review add its findings as new plan steps without asking, so the next implement step picks them up.
- **R10**: WHEN a step needs a permission the project does not grant yet THE SYSTEM SHALL pause the run and ask the user in the session, and continue the step after approval.
- **R11**: IF a step needs an answer from the user THEN THE SYSTEM SHALL stop the loop and show the question and how to continue.
- **R12**: IF a step fails, is stopped, or ends without changing the folder's status THEN THE SYSTEM SHALL stop the loop and show why.
- **R13**: THE SYSTEM SHALL keep the project's permission rules and hooks in force in every step.
- **R14**: THE SYSTEM SHALL never commit, push, open a pull request or run ship.
- **R15**: WHEN a step ends THE SYSTEM SHALL show the step name and its result.
- **R16**: WHEN potato-flow ends THE SYSTEM SHALL show one final `Next:` line.
- **R17**: THE SYSTEM SHALL run in the background, so the user can keep working in the same session.
- **R18**: WHEN the user stops the run THE SYSTEM SHALL start no further step.
- **R19**: WHEN the folder is a fix whose evidence is recorded and there is no review verdict THE SYSTEM SHALL run `/potato-review` in a fresh context and stop before ship.
- **R20**: IF the folder is a fix without recorded evidence THEN THE SYSTEM SHALL run no step and show `run /potato-fix` first.

## Edge cases

- The folder does not exist or holds no spec, plan or fix file: run no step and say so (R2).
- The plan already has `Verdict: Pass`: run no step and show the ship line (R7).
- The spec is `Done` (already shipped): run no step and say there is nothing to do (R2).
- The plan's usage limit is reached mid-run: the run waits for the limit to reset, then continues (built into workflows); `plan.md` keeps progress if the user stops it (R18).
- The user denies a permission request: the step continues without that action; if it can't finish, R11 or R12 stops the loop.
- Implement asks a question (for example a check still fails after 3 attempts): R11.
- A fix review ends with `Changes needed`: stop, show the findings and `Next: /potato-fix specs/NNN-slug` (R19).
- An agent stalls: the workflow's stall timeout restarts or ends it; if it ends, R12.

## Success criteria

- **SC1**: On a sample feature with an approved spec and plan in a scratch repo, potato-flow reaches `Pass` and shows the ship line, with no human input other than permission approvals.
- **SC2**: On sample folders with a draft spec, a draft plan, an already passed review and a fix without evidence, potato-flow runs no step and shows the right next skill in each case.
- **SC3**: A check shows that the review step could not see the implement step's conversation (for example, a marker word said only in the implement conversation is unknown to the review).
- **SC4**: A sample step that needs a command outside the project's allow rules produces a permission request in the session, and the run continues after approval.
- **SC5**: In every test run, no commit, push or pull request was made.

## Constraints

- Built as a Claude Code dynamic workflow in `.claude/workflows/` (user's choice), started with `/potato-flow specs/NNN-slug`. See research.md.
- Users on the Pro plan must turn on dynamic workflows in `/config` first.
- The workflow file is JavaScript with no npm dependencies. CLAUDE.md gets a line naming `.claude/workflows/*.js` as the one exception to the Python-only helper rule (user's choice).
- The plan starts with a spike proving that a workflow agent can run a potato skill in a fresh context. If it can't, stop and come back to this spec (user's choice); no fallback is built.
- No change to the spec, plan or fix file formats.

## Out of scope

- Running from CI or a plain shell (`claude -p`). Deferred to L4.
- Writing or approving the spec or plan.
- Ship, commits, pushes and pull requests.
- Answering skill questions automatically.
- Running several features in parallel.
- A fix loop (running `/potato-fix` again after a failed fix review).
- A per-step turn limit or dollar cap. The round limit, the workflow's stall timeout and the plan's usage limit cover runaway runs.
- The headless Python script `flow.py` from the first plan. It is removed.

## Decisions

- Which steps does potato-flow run: implement and review in a loop, stop before ship (keeps the spec, plan and git gates human).
- What happens when a skill would ask the user: stop and show the question (no format change, the human stays in control).
- How to build it: dogfood the potato flow, starting with this spec (tests the flow on itself).
- Review with `Changes needed` in the loop: hand back to implement automatically (the only way the loop works; accepting findings stays a human call).
- Fix folders: review only, stop before ship (fixes are small; a fix loop can come later).
- Build as a dynamic workflow instead of a headless Python script: switch (user's choice on 2026-11-29 after learning workflows exist; see research.md).
- A step that needs a permission not granted yet: pause and ask the user (the workflow default; fits L3, where a human approves exceptions).
- CI or shell use: out of scope for now (it needs a `Workflow` allow rule and no prompts, which conflicts with pausing for approval; revisit at L4).
- If workflow agents can't run potato skills in a fresh context: stop and rethink, no fallback (user's choice).
- JavaScript in `.claude/workflows/`: allowed as the one exception to the Python-only rule, no npm dependencies (needed for workflows).
- Per-step turn and cost limits dropped: workflows have no documented per-agent turn limit, and the round limit, stall timeout and usage limit cover runaway runs (follows from the switch).

## Open questions

None.
