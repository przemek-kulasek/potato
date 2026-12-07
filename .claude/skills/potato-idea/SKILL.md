---
name: potato-idea
description: Turn an app idea or a large epic into an approved roadmap (specs/roadmap.md) of small features in build order, each with its own spec folder and brief.md. Interviews the user until nothing important is unknown, researches the stack when needed, and starts a new app with a walking skeleton. Use when the user has a new app, idea or product, an epic to break down, wants a roadmap, a feature list or a WBS.
argument-hint: <idea or epic> [--level N]
allowed-tools: Bash(python3 *), Bash(git *), Bash(ls *), Read, Write, Edit, Glob, Grep, WebSearch, WebFetch, AskUserQuestion, Agent, Skill
---

# potato-idea

Turn an idea into a roadmap of small features that the normal flow can build. Never guess for the user.

`T` = `python3 ${CLAUDE_SKILL_DIR}/../potato-spec/scripts/spectool.py`. Template: `${CLAUDE_SKILL_DIR}/template.md`.

## Steps

1. **Mode.** Level `L` = `--level N` or `level N` in the argument, else the first line of `T level`. Idea from the argument; none: ask for it in plain text and stop. The repo has code (`git ls-files` lists source files): epic mode, read CLAUDE.md and the code first. `specs/roadmap.md` exists: append mode, read it.
2. **Interview.** Rounds of one `AskUserQuestion`, at most 4 questions, 2-4 options, recommended first and marked "(Recommended)". Repeat until each topic is answered: problem and users, core features, non-goals, platform, stack, data, auth, hosting, quality bar. One word or unclear idea: the first round asks what problem it solves and for whom. Epic mode: skip what the code and CLAUDE.md answer.
3. **Stack.** No stack preference: follow `${CLAUDE_SKILL_DIR}/../potato-research/SKILL.md` steps 4-5 (web, official sources), write the findings to `specs/research-stack.md`, and recommend one option with reasons and sources in the next round.
4. **Features.** Draft the list in build order. Each feature fits one spec and one plan; split anything bigger. New project: feature 1 is the walking skeleton, titled `Walking skeleton` (build mode and potato-plan find it by that title) (project setup, test runner, the local environment from `specs/architecture.md` with one command to start the app and its services, structured logs, a health check that names the failing service when unhealthy, if it runs as a service, CLAUDE.md through potato-context, one end-to-end check; no deploy). Epic mode: no skeleton, and no feature title starts with `Walking skeleton`. More than 15 features: ask whether to cut scope or split into milestones.
5. **Level 3-4.** For each feature, ask the questions its spec will need (behaviour, edge cases, success criteria), in the same rounds, so the automatic run doesn't stop.
6. **Write.** `specs/roadmap.md` from the template: Product, Decisions (one line per answer, `(decided by agent)` where you picked), Features table, Out of scope. For each new feature run `T new "<title>"` and write `brief.md` in its folder (format at the end of the template): the goal and every answer that concerns it; the skeleton's brief also lists the local environment, structured logging and the health check, whose unhealthy answer names the failing service. Append mode: keep existing rows, numbers and folders; add new rows at the end. Run `T roadmap --check` and fix until it prints `OK`.
7. **Approve.** Level 1-3: show Product and the feature list (10 lines max) and the path, then one `AskUserQuestion`: `Approve` / `Changes` (details through "Other"). Changes: apply, check, ask again. Level 4: don't ask; log `Roadmap approved by agent at level 4` under Decisions. Set `Status: Approved · Created: <date> · Approved: <today>`.
8. Reply in one line: path, feature count, and `Next: /potato-architect` when `T next` lists `/potato-architect`, else `Next: /potato specs/<first open folder>` (level 1-2) or `Next: /potato-flow` (build mode: spec, plan, implement, review, evaluate and commit for every feature) (level 3-4).

## Rules

- "Decide for me": pick the recommended option and log it under Decisions with the reason.
- Never touch a feature whose spec is Approved or Done, and never renumber rows.
- A decision changed after approval: set the roadmap to `Status: Draft`, mark the affected rows with `(changed)` after the title, and approve again.
- WHAT, order and stack only. No effort or time estimates.
- Everything decided in the chat goes into the roadmap or a brief. The next steps read only the files.
- Short and plain: no filler, no em dashes. The roadmap reads in under 2 minutes.
