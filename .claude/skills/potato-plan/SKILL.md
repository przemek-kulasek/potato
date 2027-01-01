---
name: potato-plan
description: Turn an approved spec (specs/NNN-slug/spec.md) into an implementation plan (plan.md) with small, checkable steps traced to the spec's requirements. Use when the user wants to plan, design or break down a spec into tasks before coding.
argument-hint: <specs/NNN-slug>
allowed-tools: Bash(python3 *), Bash(git *), Read, Write, Edit, Glob, Grep, AskUserQuestion, Agent
---

# potato-plan

Decide HOW to build the approved spec and write it down so any fresh session can finish the work from `plan.md` alone.

`T` = `python3 ${CLAUDE_SKILL_DIR}/../potato-spec/scripts/spectool.py`. Template: `${CLAUDE_SKILL_DIR}/template.md`.

## Steps

1. **Gate.** Level `L` = `level N` in the argument, else the first line of `T level`. Folder from the argument, else `T find`. `spec.md` must say `Status: Approved`. If not, reply `Spec not approved. Run /potato-spec specs/NNN-slug first.` and stop.
2. **Read first.** CLAUDE.md, `spec.md`, `research.md`, `specs/architecture.md` if it says `Status: Approved`, and an existing `plan.md` if present.
3. **Explore.** Find the code the spec touches, the patterns to follow, what to reuse, and how to build and test (CLAUDE.md, manifests, CI). For a large codebase use `Agent` (Explore) per area.
4. **Draft** `plan.md` from the template:
   - Context: real paths and what changes in each; the architecture's local environment and data model when the file exists.
   - Approach: the design and why, in a few sentences.
   - Steps: small, ordered, each keeps the code working, each with `covers R#` and a `check:` command. Tests come with or before the code they test.
   - Validation: exact commands and expected output that prove the spec end to end.
   - Step checks and Validation run only the tests for what changes (a filter by test class or project), or a build or search when no test applies. Never list the full test suite: it runs once, at the end.
5. **Ask** only real HOW choices the code and spec don't settle (one `AskUserQuestion`, max 4, recommended option first). Log each answer in the Decision log with the reason. Level 1: ask every HOW choice you found, even ones you would decide yourself. Level 3-4: don't ask; pick the recommended option and log it as decided by agent at level L. Never reopen WHAT: if the spec looks wrong, say so and point to `/potato-spec specs/NNN-slug`.
6. **Coverage.** Every `R#` in `spec.md` appears in at least one step. Fix gaps before showing the plan.
7. **Approve.** Show the steps (one line each) and the path. One `AskUserQuestion`: `Approve` / `Changes`.
   - **Approve**: set `Status: Approved · ... · Approved: <today>`.
   - **Changes**: apply, ask again.
   - Level 3-4: don't ask. Approve and log `Plan approved by agent at level L` in the Decision log.
8. Reply in one line: `Approved: <path>. Next: /potato specs/NNN-slug (fresh session recommended)`.

## Rules

- Self-contained: real repo paths, exact commands, terms explained. No "see the other doc", no "as discussed".
- Decide, don't defer: no "TBD" or "choose later". Unknowns become questions in step 5.
- Walking skeleton (`specs/roadmap.md` lists this folder as feature 1 whose title starts with `Walking skeleton`): steps set up the local environment and one start command from `specs/architecture.md` (none approved: the simplest one-command setup, logged in the Decision log); logs as one JSON line per event with time, level and message to stdout or stderr; a service gets a health check that answers healthy when its services are reachable, else unhealthy naming the failing service (CLI, library or script: no health check, logged in the Decision log); the last step runs potato-context to record the start command, the health check and where logs go in CLAUDE.md. Never deploy or create cloud resources.
- Follow an approved `specs/architecture.md`; log every step that departs from it in the Decision log with the reason; never edit that file.
- Simplest design that meets the spec. Reuse what exists. No features or abstractions the spec doesn't ask for.
- Validation proves behaviour (a command and its output), not just "code exists".
- Everything decided in the chat goes into the file.
- Any change to an approved plan sets it back to `Status: Draft` until approved again.
