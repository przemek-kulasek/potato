<p align="center">
  <img src="src/images/logo.svg" alt="potato logo" width="200">
</p>

# potato

potato is a toolset for agentic development, built as Claude Code skills. It takes a feature from idea to pull request in small, reviewable steps. Each step writes a plain Markdown file into `specs/`, so any step can start in a fresh session, and any agent can read the result.

It targets AI for SDLC level L3 now (multi-file work, a human approves exceptions) and L4 and L5 later. You choose how much it asks you, from level 1 (you approve each step) to level 4 (it builds the whole roadmap on its own and never pushes).

## Install

Install potato as a Claude Code plugin. In your project, run:

```sh
claude plugin marketplace add przemek-kulasek/potato
claude plugin install potato@potato
```

Then run `/potato:setup` once. It copies the code rules into `.claude/rules/` and writes `specs/settings.md` with level 2, and never overwrites a file. In the plugin, skills drop the `potato-` prefix (`/potato:spec`, `/potato:plan`); the router stays `/potato`. Requires Python 3 and, for pull requests, the GitHub CLI `gh`.

## Quick usage

`/potato` is the only command you need. It works out the next step and runs it.

| You type | What happens |
|---|---|
| `/potato <new app or epic>` | Interviews you and writes a roadmap of small features. |
| `/potato <feature>` | Interviews you and writes a spec for approval. |
| `/potato <bug>` | Reproduces it, adds a failing test and fixes the root cause. |
| `/potato` or `/potato NNN` | Runs the next step for open work or for folder NNN. |
| `/potato level N` | Sets the autonomy level (1-4). |
| `/potato board` | Opens a live status board in your browser. |

Example:

```text
/potato Users can export the orders table to CSV
/potato 4
/potato 4
/potato 4
```

The first line writes the spec; each `/potato 4` runs the next step: plan, then implement and review, then ship.

## Process overview

```text
idea → architect → research → spec → plan → implement → review → ship
                       (fix: the short path for bugs; evaluate: once at the end of a build)
```

| Step | Output |
|---|---|
| Idea and architect, for a new app or epic | `specs/roadmap.md`, `specs/architecture.md` |
| Research (optional) and spec | `research.md`, `spec.md` with requirements and Given/When/Then |
| Plan | `plan.md` with small, checkable steps |
| Implement, review, evaluate | Code, progress, evidence and a verdict in `plan.md` |
| Ship | A commit, then a push and pull request after you confirm |

`Status:` lines gate the flow (`Draft`, `Approved`, `Done`). `/potato-flow` loops implement and review in fresh agents, and at level 3-4 builds the whole approved roadmap with one commit per feature on one build branch, checks the walking skeleton in the running app before it ships, and checks the rest once at the end. Each step runs only the tests for its change; the full suite runs once, at the end. No level pushes, merges or opens a pull request without asking you.

## Learn more

Every detail is in the [potato guide](docs/guide.md): each flow step, the autonomy levels and gates, file formats, script commands, the workflow, the board, the evals and the improve loop.
