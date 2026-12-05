# Roadmap: potato v2

Status: Approved · Created: 2026-12-05 · Approved: 2026-12-05

## Product

potato takes a developer from an idea to a working product, or from a task to a merged feature, with as few steps as possible. One command, `/potato`, finds the right step. An autonomy level from 1 to 4 decides how often it stops to ask. A local board shows every feature and its status.

## Decisions

- One `/potato` router; the existing skills stay and still work on their own.
- Autonomy levels: 1 Guided, 2 Balanced (default, today's flow), 3 Auto, 4 Full. Set per project, override per run.
- Research runs automatically when spec or the idea interview hits a technical unknown.
- Levels 3 and 4 commit each feature on one `build/<slug>` branch. Never push, never merge.
- Board: a local stdlib Python server plus one HTML page.
- Terse chat via a native output style. Files stay in plain English.
- Build: level 3, run per feature with /potato-flow, one commit per feature on feat/potato-v2, never pushed (user's choice, 2026-12-05).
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

Also: ship `specs/001-potato-flow` (implemented, review passed, not marked Done).

## Out of scope

- Effort or time estimates (spec 005).
