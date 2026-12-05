<p align="center">
  <img src="src/images/logo.svg" alt="potato logo" width="200">
</p>

# potato

The goal of this project is to build a toolset for agentic development.

The AI for SDLC levels are:

| Level | Description |
|---|---|
| L1 | Inline code completion or basic Q&A |
| L2 | Single-file or bounded tasks under human supervision |
| L3 | Multi-file workflows, automated loops with human approval for complex exceptions or intent drift |
| L4 | AI works as an engineer and runs the backlog on its own. Humans only audit |
| L5 | Fully autonomous development team that works without human intervention |

We want to support all levels. The end goal is to use this software as a Dark Factory that builds software for us.

## Spec-driven flow

Build features in small, reviewable steps. Each step writes a Markdown file into `specs/NNN-slug/`, and the next step reads it, so every step can start in a fresh session without losing context. A human approves the spec and the plan, decides how to handle review findings, and confirms every git step.

| # | Skill | What it does | Output |
|---|---|---|---|
| 1 | `/potato-context` | Writes a short CLAUDE.md with what the code doesn't show. Once per project. | `CLAUDE.md` |
| 2 | `/potato-research` | Researches documents, the codebase or the web, with a source for every finding. | `research.md` |
| 3 | `/potato-spec` | Asks questions until the spec is complete (WHAT and WHY), then asks for approval. | `spec.md` |
| 4 | `/potato-plan` | Splits the spec into small, checkable steps, then asks for approval. | `plan.md` |
| 5 | `/potato-implement` | Builds the plan on a feature branch and proves every requirement. | Code, `plan.md` |
| 6 | `/potato-review` | Rechecks the work against the spec and finds bugs. | Review in `plan.md` |
| 7 | `/potato-ship` | Marks the work done, saves lessons to CLAUDE.md, commits, pushes and opens a PR. | Commit, PR |

Research is optional. Each skill ends by naming the next one, for example `Next: /potato-plan specs/003-login`.

### Bugs and small changes

`/potato-fix` reproduces the problem, writes `specs/NNN-fix-slug/fix.md`, adds a failing test and fixes the root cause on a `fix/` branch. Then run `/potato-ship`, with `/potato-review` first for risky fixes. When a fix turns out to be bigger, it sends you to `/potato-spec`.

### Hands-off implement and review

`/potato-flow specs/NNN-slug` is a Claude Code dynamic workflow that replaces steps 5 and 6. It runs `/potato-implement`, then `/potato-review`, each in a fresh agent, in the background. When the review says `Changes needed`, the findings go back to implement and the loop runs again, up to 2 rounds (`--rounds N` to change). For a fix it runs the review only.

It stops and tells you the next step when the spec or plan is not approved, a step needs your answer, a step changes nothing, the round limit is reached, or the review passes (`Next: /potato-ship`). When an agent needs a permission you haven't granted, the run pauses and asks you. It never commits, pushes or ships. Watch it with `/workflows`.

On the Pro plan, turn on dynamic workflows in `/config` first.

### Example

```text
/potato-spec Users can export the orders table to CSV
/potato-plan specs/004-export-orders-csv
/potato-implement specs/004-export-orders-csv
/potato-review specs/004-export-orders-csv
/potato-ship specs/004-export-orders-csv
```

### Files

```text
specs/
  004-export-orders-csv/
    research.md   findings with sources (optional)
    spec.md       stories, EARS requirements (R1...), Given/When/Then, success criteria
    plan.md       steps linked to R1..., progress, decisions, outcome, review
  005-fix-empty-export-crash/
    fix.md        current vs expected behaviour, cause, test, evidence
```

Status lines in the files gate the flow: `Draft` → `Approved` → `Done`. List all features and their status with:

```sh
python3 .claude/skills/potato-spec/scripts/spectool.py find
```

## Helpers

| Skill | What it does |
|---|---|
| `/potato-commit` | Writes a Conventional Commits message for your changes and commits after you approve. No AI co-author. |
| `/potato-format-md` | Reformats Markdown files for readability without changing the content. |
| `/potato-language` | Proofreads text and fixes its style. |

**Code rules.** `.claude/rules/` holds path-scoped rules that Claude Code loads when it works on a matching file: `clean-code.md` for every code file (CSS and HTML included), plus one file each for C#, Blazor, Python, Rust, JavaScript, TypeScript, React, CSS, HTML, SQL and shell. Each file lists its sources. `/potato-review` reports rule violations in changed lines. Your project's CLAUDE.md and linter config win over these rules.

**Terse replies.** The `potato` output style (`.claude/output-styles/potato.md`) is on by default in this project. Replies start with the answer and skip greetings, recaps and closing offers. Code, commands and errors stay exact, and warnings and questions stay in full sentences. Turn it off with `/output-style default`.

## Install

The skills live in `.claude/skills/`. To use them in another project, copy or symlink the `potato-*` folders into that project's `.claude/skills/`, or into `~/.claude/skills/` for all your projects. Copy all the flow skills together, since they share the helper script in `potato-spec/scripts/`. For `/potato-flow`, also copy `.claude/workflows/potato-flow.js` and the `spectool.py` allow rule from `.claude/settings.json`. For the code rules, copy `.claude/rules/` into that project's `.claude/rules/`. For terse replies, copy `.claude/output-styles/potato.md` and add `"outputStyle": "potato"` to that project's `.claude/settings.json`. Requires Python 3 (standard library only) and, for PRs, the GitHub CLI `gh`.
