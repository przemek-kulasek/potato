# Roadmap: <product name>

Status: Draft · Created: <YYYY-MM-DD>

## Product

<!-- 2-5 sentences: the problem, who has it, and the outcome. No features list here. -->
<problem, users and outcome>

## Decisions

<!-- One line per answered question: `topic: answer (reason)`. Cover at least problem and users,
     core features, non-goals, platform, stack, data, auth, hosting and quality bar.
     Add `(decided by agent)` where the agent picked. Stack research: see specs/research-stack.md. -->
- <topic>: <answer> (<reason>)

## Features

<!-- Build order. One spec folder per feature, each small enough for one spec and one plan.
     New project: feature 1 is the walking skeleton (project setup, test runner, the local environment
     from specs/architecture.md with one command to start the app and its services, structured logs,
     a health check if it runs as a service, naming the failing service when unhealthy, CLAUDE.md, one end-to-end check; no deploy).
     Needs = comma-separated feature numbers or -.
     Appending: keep existing rows and numbers, add new rows at the end. -->

| # | Feature | Folder | Needs |
|---|---|---|---|
| 1 | Walking skeleton | `specs/NNN-walking-skeleton` | - |
| 2 | <feature> | `specs/NNN-slug` | 1 |

## Out of scope

<!-- What the product will not do. `None.` if nothing. -->
- <non-goal>

<!-- brief.md in each feature folder (specs/NNN-slug/brief.md), read by potato:spec:

# Brief: <feature>

Roadmap: feature <n> · Needs: <numbers or ->

<one paragraph: what the feature does for the user and why>

- <question>: <answer>
- <question>: <answer> (decided by agent)
-->
