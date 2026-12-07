# Roadmap: potato v2

Status: Approved · Created: 2026-12-05 · Approved: 2026-12-05

## Product

potato takes a developer from an idea to a working product, or from a task to a merged feature, with as few steps as possible. One command, `/potato`, finds the right step. An autonomy level from 1 to 4 decides how often it stops to ask. A local board shows every feature and its status. potato designs the architecture and the local environment before building, checks security, cleans up drift, and measures and improves its own process with evals.

## Decisions

- One `/potato` router; the existing skills stay and still work on their own.
- Autonomy levels: 1 Guided, 2 Balanced (default, today's flow), 3 Auto, 4 Full. Set per project, override per run.
- Research runs automatically when spec or the idea interview hits a technical unknown.
- Levels 3 and 4 commit each feature on one `build/<slug>` branch. Never push, never merge.
- Board: a local stdlib Python server plus one HTML page.
- Terse chat via a native output style. Files stay in plain English.
- Build: level 3, run per feature with /potato-flow, one commit per feature on feat/potato-v2, never pushed (user's choice, 2026-12-05).
- Architecture: a new `potato-architect` skill compares 2-3 options in a scored table and writes `specs/architecture.md` (user's choice, 2026-12-05).
- Deploy: potato decides and documents the host but never deploys. It does set up the local environment (for example Docker Compose or .NET Aspire, picked by the architect) (user's choice, 2026-12-05).
- Other gaps: security check in review, a scheduled tidy skill, and logging plus a health check in the walking skeleton (user's choice, 2026-12-05).
- Packaging: potato ships as a Claude Code plugin with short skill names (`/potato:spec`); the router stays `/potato`; a setup step copies rules and settings; this repo keeps its `.claude/` copy for development (user's choice, 2026-12-05).
- Evals: native `claude plugin eval` for about 12 skill cases with computed graders, plus one tiny app built end to end at level 3 with metrics (tokens, time, agents, rounds, questions); methods combined where needed (user's choice, 2026-12-05).
- Self-improve: runs the eval loop on its own, then shows the report and asks before applying any change (user's choice, 2026-12-05).
- Build of features 7-14: level 3 through /potato-flow build mode, one commit per feature on feat/potato-v2, never pushed (user's choice, 2026-12-05).
- Docs: README for install, usage and the process overview; every detail in `docs/guide.md`, linked from the README (user's choice, 2026-12-05).
- Rules: general clean code plus the current 9 languages, TypeScript and React, from official sources.

## Features

Build in this order. Each line is one spec folder.

| # | Feature | Folder | Needs |
|---|---|---|---|
| 1 | Terse output style | `specs/002-terse-output-style` | - |
| 2 | Clean code rules | `specs/003-clean-code-rules` | - |
| 3 | Router and autonomy levels | `specs/004-potato-router-and-autonomy` | - |
| 4 | Idea to roadmap | `specs/005-idea-to-roadmap` | 3 |
| 5 | Build the roadmap automatically | `specs/006-build-the-roadmap` | 3, 4 |
| 6 | Status board | `specs/007-status-board` | 3, 4 |
| 7 | Architect | `specs/008-architect` | 4 |
| 8 | Walking skeleton: local env and observability | `specs/009-skeleton-local-env-and-observability` | 7 |
| 9 | Security check in review | `specs/010-security-check-in-review` | - |
| 10 | Tidy | `specs/011-tidy` | - |
| 11 | Plugin packaging | `specs/012-plugin-packaging` | 7, 8, 9, 10 |
| 12 | Process evals | `specs/013-process-evals` | 11 |
| 13 | Self-improve | `specs/014-self-improve` | 12 |
| 14 | Docs and README | `specs/015-docs-and-readme` | 13 |
| 15 | Harden the flow | `specs/016-harden-the-flow` | 14 |

Also: ship `specs/001-potato-flow` (implemented, review passed, not marked Done).

## Out of scope

- Effort or time estimates (spec 005).
- Deploying to any host, at any level.
- Version-to-version eval comparison beyond with and without potato, until evals show it is needed.
