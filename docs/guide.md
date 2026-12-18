# potato guide

Every detail of potato in one place. For a short introduction, see the [README](../README.md).

## Contents

- [AI for SDLC levels](#ai-for-sdlc-levels)
- [Spec-driven flow](#spec-driven-flow)
- [One command: /potato](#one-command-potato)
- [Autonomy levels](#autonomy-levels)
- [Gates](#gates)
- [Flow steps](#flow-steps)
- [Bugs and small changes](#bugs-and-small-changes)
- [Hands-off implement and review](#hands-off-implement-and-review)
- [Automatic build](#automatic-build)
- [Examples](#examples)
- [Files](#files)
- [Helpers](#helpers)
- [Status board](#status-board)
- [Script commands](#script-commands)
- [Code rules and terse replies](#code-rules-and-terse-replies)
- [Install](#install)
- [Develop potato](#develop-potato)
- [Evals](#evals)
- [Improve loop](#improve-loop)
- [Without the plugin](#without-the-plugin)

## AI for SDLC levels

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

These are not the same as the project autonomy levels 1-4 below, which set how much potato asks you.

## Spec-driven flow

Build features in small, reviewable steps. Each step writes a Markdown file into `specs/NNN-slug/`, and the next step reads it, so every step can start in a fresh session without losing context.

`/potato` runs these skills in this order. You can still call each one directly; they read the level too.

| # | Skill | What it does | Output |
|---|---|---|---|
| 1 | `/potato-context` | Writes a short CLAUDE.md with what the code doesn't show. Once per project. | `CLAUDE.md` |
| 2 | `/potato-idea` | For a new app or a large epic: asks about users, features, stack, data, auth, hosting and quality bar, then writes a roadmap of small features in build order (a walking skeleton first for a new app), one spec folder with a `brief.md` each, then asks for approval. | `specs/roadmap.md`, `brief.md` |
| 3 | `/potato-architect` | After the roadmap: compares 2-3 whole-system designs in a scored table (stack, components, data model, hosting, ease of running and hosting, cost, local environment) and picks one that is easy and cheap to host and run locally. In an existing repo it records the current architecture. Never deploys. Plans follow it. | `specs/architecture.md` |
| 4 | `/potato-research` | Researches documents, the codebase or the web, with a source for every finding. | `research.md` |
| 5 | `/potato-spec` | Asks questions until the spec is complete (WHAT and WHY), then asks for approval. | `spec.md` |
| 6 | `/potato-plan` | Splits the spec into small, checkable steps, then asks for approval. | `plan.md` |
| 7 | `/potato-implement` | Builds the plan on a feature branch and proves every requirement. | Code, `plan.md` |
| 8 | `/potato-review` | Rechecks the work against the spec, finds bugs, and runs `/security-review` when the diff touches auth, input, secrets or dependencies. | Review in `plan.md` |
| 9 | `/potato-ship` | Marks the work done, saves lessons to CLAUDE.md, commits, pushes and opens a PR. | Commit, PR |

Research is optional. The idea and architect steps run only for a new app or an epic; a single feature starts at the spec. Bugs take the short path through `/potato-fix` (see [Bugs and small changes](#bugs-and-small-changes)). `/potato-evaluate` runs once at the end of a build for every feature it shipped, and for any feature an earlier, stopped run shipped on the same branch without evaluating (see [Helpers](#helpers)). `/potato-flow` runs steps 7 and 8, or the whole roadmap, as a workflow.

## One command: /potato

`/potato` works out the next step from what you give it and runs it:

| You type | What runs |
|---|---|
| `/potato` | Lists every unfinished feature and fix with its status and next step, and offers to start one. |
| `/potato <new app or epic>` | `/potato-idea`: interviews you and writes a roadmap of small features. |
| `/potato <feature>` | `/potato-spec` |
| `/potato <bug or one-sentence change>` | `/potato-fix` |
| `/potato specs/NNN-slug` or `/potato NNN` | The next step for that folder. |
| `/potato level N` | Sets the project's autonomy level and shows what it means. |
| `/potato board` | `/potato-board`: opens the status board in your browser. |
| `--level N` on any of these | Uses level N for this run only. |

When it is unsure what kind of input you gave, it asks one question. In a project with code and no CLAUDE.md, it runs `/potato-context` first. When a spec interview hits a technical question that the code and your answers don't settle, the spec step researches it. Every step ends with `Next: /potato specs/NNN-slug`, so `/potato` is the only command you need. The router works out the step with `spectool.py next` (see [Script commands](#script-commands)).

## Autonomy levels

The level lives in `specs/settings.md` (`Level: N`), default 2. Check it with `python3 .claude/skills/potato-spec/scripts/spectool.py level`, set it with `/potato level N` or the slider on the board.

| Gate | 1 Guided | 2 Balanced | 3 Auto | 4 Full |
|---|---|---|---|---|
| Interview for spec or idea | yes, plus questions at plan | yes | yes, all up front | yes, all up front |
| Approve roadmap | user | user | user | agent |
| Approve spec and plan | user | user | agent | agent |
| Implement and review | step by step, user starts each | potato-flow loop | automatic | automatic |
| Review findings | user decides | user decides | agent fixes, up to the round limit | agent fixes, up to the round limit |
| Git | user confirms each step | user confirms each step | commit per feature on one `build/<slug>` branch, no push | commit per feature on one `build/<slug>` branch, no push |

At levels 3 and 4, questions after the interview are decided by the agent (the recommended option) and logged as such. No level pushes, merges or opens a pull request without asking you.

## Gates

A gate is a check a step must pass before it runs.

- **Status lines.** Each file has a `Status:` line: `Draft` → `Approved` → `Done`. Plan needs an approved spec, implement needs an approved spec and plan, ship asks before it ships a feature without a review verdict of `Pass`.
- **Spec check.** `spectool.py check specs/NNN-slug/spec.md` lists what is still missing (open questions, `[NEEDS CLARIFICATION]` markers, placeholders, empty sections, stories without Given/When/Then). A spec is approved only when it passes.
- **Roadmap and architecture.** Feature work starts after `specs/roadmap.md` is approved. With an approved roadmap and no approved `specs/architecture.md`, the next step is `/potato-architect`. `spectool.py roadmap --check` lists format problems.
- **Who approves.** The level decides whether you or the agent approves the roadmap, spec and plan (see the table above).
- **Review rounds.** When a review says `Changes needed`, implement runs again, up to the round limit (2 by default). In build mode one more round runs only when high findings remain.
- **Briefs.** Build mode starts only when every feature without an approved spec has a `brief.md` with at least 3 answers and no open answer. `spectool.py brief --check` lists the gaps.
- **Git.** `.claude/hooks/guard-main.py` asks for confirmation before a commit on `main`, a push to `main` (`main`, `HEAD:main`, `refs/heads/main`), and a plain `git push` whose upstream is `main`. No step pushes, merges or opens a pull request without asking.

## Flow steps

What each step reads, writes and checks.

1. **Context** (`/potato-context`). Scans the repo and writes or updates CLAUDE.md with commands, conventions, gotchas and boundaries. Asks only for what it can't find.
2. **Idea** (`/potato-idea`). Interviews you in rounds until nothing important is unknown, researches the stack when needed, writes `specs/roadmap.md` and one folder with `brief.md` per feature. A new app starts with a walking skeleton.
3. **Architect** (`/potato-architect`). Writes `specs/architecture.md`: stack, components, data model, hosting, monthly cost and one local start command (Docker Compose, Aspire or similar). Plans follow it.
4. **Research** (`/potato-research`). Optional. Reads a folder of documents, the codebase and/or the web, and saves findings with a source each to `research.md`.
5. **Spec** (`/potato-spec`). Interviews you until every question is answered. Requirements in EARS (`R1`, `R2`...), acceptance in Given/When/Then, success criteria (`SC1`...). Ends with `Status: Approved`.
6. **Plan** (`/potato-plan`). Turns the spec into small steps, each with the requirements it covers and a `check:` command, plus Validation commands, Progress, Decision log, Surprises and Outcome sections.
7. **Implement** (`/potato-implement`). Builds each open step, runs its check, ticks it and logs progress in `plan.md`, so a fresh session can resume. At the end it runs every Validation command and fills Outcome with evidence for each `R#` and `SC#`. It stops and asks only when the spec or plan is wrong, two things conflict, an action is risky or hard to undo, or a check fails after 3 real attempts.
8. **Review** (`/potato-review`). Independent: it reads the spec and the diff first and forms its own view before it reads the implementer's Outcome and Progress. It names at least 3 ways the change can break and checks each (`Break checks` under Review), looks for real bugs and scope creep, reports rule violations in changed lines, reruns the validation, finds the evidence for every requirement itself, and writes a verdict (`Pass` or `Changes needed`) with findings in `plan.md`. A claim in Outcome it cannot confirm is a finding.
9. **Evaluate** (`/potato-evaluate`). Starts the app with the project's start command and checks each Given/When/Then scenario like a user. Results go into `plan.md`; failures become plan steps.
10. **Ship** (`/potato-ship`). Marks the work Done, suggests CLAUDE.md updates from what was learned, then commits, pushes and opens a pull request, asking before each step. Never commits to the default branch or merges.

## Bugs and small changes

`/potato-fix` reproduces the problem, writes `specs/NNN-fix-slug/fix.md`, adds a failing test and fixes the root cause on a `fix/` branch. Then run `/potato-ship`, with `/potato-review` first for risky fixes. When a fix turns out to be bigger, it sends you to `/potato-spec`.

## Hands-off implement and review

`/potato-flow specs/NNN-slug` is a Claude Code dynamic workflow (`.claude/workflows/potato-flow.js`) that replaces steps 7 and 8. `/potato` starts it at level 2 and up. It runs `/potato-implement`, then `/potato-review`, each in a fresh agent, in the background. When the review says `Changes needed`, the findings go back to implement and the loop runs again, up to 2 rounds (`--rounds N` to change). For a fix it runs the review only. `--level N` sets the level for this run. The workflow only loops and calls agents; its status logic lives in `spectool.py state`.

It stops and tells you the next step when the spec or plan is not approved, a step needs your answer, a step changes nothing, the round limit is reached, or the review passes (`Next: /potato specs/NNN-slug`). When an agent needs a permission you haven't granted, the run pauses and asks you. It never commits, pushes or ships. It does not run evaluate: after the review passes, run `/potato-evaluate specs/NNN-slug` yourself when the feature has a running app to check. Watch it with `/workflows`.

On the Pro plan, turn on dynamic workflows in `/config` first.

## Automatic build

At level 3 or 4, `/potato-flow` with no folder runs build mode: it builds the whole approved roadmap (`specs/roadmap.md`) without you. `/potato` offers it when the roadmap is approved. Its next step comes from `spectool.py build`.

- **What it does.** For each unfinished feature in roadmap order, it runs `/potato-spec`, `/potato-plan`, `/potato-implement`, `/potato-review` and `/potato-ship`, each in a fresh agent. The walking skeleton (feature 1 titled `Walking skeleton ...`) is evaluated right after its review passes and before it ships, so the start command and health check work before other features build on them. When the last feature is done, one agent runs `/potato-evaluate` for every other feature the run shipped; failures become plan steps that the next `/potato-flow` run fixes. Plan, implement and review use the session's model; spec, ship, the evaluations and the status checks use lighter models (Sonnet, Haiku) to save tokens. A feature waits until every feature in its Needs column is Done. The agent approves specs and plans itself and logs every question it decided as `decided by agent at level N`.
- **Checks.** Review findings go back to implement, up to 2 reviews per feature (`--rounds N`), plus one more when high findings remain. The final evaluator starts the app and checks each Given/When/Then scenario like a user.
- **Git.** Every feature is committed on the current branch, or, when you start on the default branch, on one branch named after the roadmap title (`# Roadmap: Word count` gives `build/word-count`). One branch, one commit per feature, one pull request when you are ready. It never pushes, merges or opens a pull request.
- **Where it stops.** Level below 3, roadmap missing or not approved, a thin or open `brief.md` (before any step), less than 100k output tokens left of a token budget you set for the turn (for example `+2M`), uncommitted changes outside `specs/` before a feature starts, a round limit, a question with no safe answer, a failed or stopped step, a step that changes nothing, or the step limit. Each stop shows the reason and a `Next:` line. Run `/potato-flow` again to resume from the first unfinished step; finished features are not redone.
- **End.** It logs the output tokens each shipped feature used, features done and left, the number of decisions the agent made, the total output tokens, and a `Next:` line. Watch it with `/workflows`.

## Examples

### One feature

```text
/potato Users can export the orders table to CSV
/potato 4
/potato 4
/potato 4
```

The first line writes the spec, and each `/potato 4` runs the next step: the plan, then implement and review through potato-flow, then ship.

### From an idea

```text
/potato A command-line word counter for text files
/potato
```

The first line runs `/potato-idea`: it asks about the idea in rounds, writes `specs/roadmap.md` with the features in build order (feature 1 is a walking skeleton: project setup, test runner, the local environment with one start command, structured logs, a health check, CLAUDE.md, one end-to-end check; no deploy), creates a folder with a `brief.md` per feature, and asks you to approve. Then `/potato` runs `/potato-architect`, which writes `specs/architecture.md` (the chosen design, host, monthly cost and one local start command) and asks you to approve it. After that `/potato` takes the first open feature through spec, plan, implement, review and ship. Check the roadmap format with `python3 .claude/skills/potato-spec/scripts/spectool.py roadmap --check`.

## Files

```text
specs/
  settings.md     the project autonomy level (Level: N)
  roadmap.md      product, decisions, features in build order (from /potato-idea)
  architecture.md stack, components, data model, hosting, local environment (from /potato-architect)
  004-export-orders-csv/
    brief.md      the interview answers for this feature (from /potato-idea)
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

File formats:

- **spec.md.** A `Status:` line, then Why, User stories (`### USn: title (Pn)` with Given/When/Then lines), Requirements (`R#`, in EARS), Edge cases, Success criteria (`SC#`), Constraints, Out of scope, Decisions and Open questions (`None.` when done). `spectool.py check` enforces it.
- **plan.md.** A `Status:` line, then Context, Approach, Steps (`- [ ] **S#**: ... · covers R# · check: <command>`), Validation, Progress, Decision log, Surprises and Outcome. Review adds a `## Review` section with a verdict, break checks and a findings table.
- **fix.md.** A `Status:` line, current and expected behaviour, root cause, the failing test and the evidence that it now passes.
- **roadmap.md.** A `Status:` line, the product, decisions and a features table in build order with a folder and a Needs column. `spectool.py roadmap --check` enforces it.

The exact markers the scripts parse, and which skills write them, are in [formats.md](formats.md).

## Helpers

| Skill | What it does |
|---|---|
| `/potato-board` | Opens a local status board (stdlib Python server on 127.0.0.1, one HTML page, works offline): one card per roadmap feature, spec folder and fix in columns Backlog, Spec, Plan, Building, Review, Done and Bugs, with review verdict, open findings and agent decisions. Click a card to read its files. Updates every 2 seconds while potato works. The level slider sets `specs/settings.md`, the only file it writes. |
| `/potato-commit` | Writes a Conventional Commits message for your changes and commits after you approve. No AI co-author. |
| `/potato-evaluate` | Starts the app and checks each acceptance scenario of a reviewed feature like a user (browser tool when configured, else curl, the CLI or tests). Failures become plan steps. Build mode runs it for the walking skeleton before it ships, and once at the end for the rest, including features an earlier, stopped run shipped on the same build branch (found by their `Refs: specs/NNN-slug` commit lines), leaving out any feature whose plan already records `Result: Pass`. |
| `/potato-format-md` | Reformats Markdown files for readability without changing the content. |
| `/potato-language` | Proofreads text and fixes its style. |
| `/potato-improve` | For potato itself: runs the process evals in a scratch copy, tries one skill edit per round on the weakest case (failed first, else the costliest), keeps it only when the score rises over 3 runs and tokens do not (or, for a case that already passes, the score holds and tokens drop), then shows scores, tokens, time and the diff and asks before applying. `--rounds N` (default 3), `--max-cost-usd C`, `--case GLOB`. |
| `/potato-setup` | Copies the code rules into `.claude/rules/` and a default `specs/settings.md` into a project, skipping files that exist. In the plugin it is `/potato:setup`, the step after install. |
| `/potato-tidy` | Finds drift (rule violations, dead code, stale docs, open low review findings) and opens up to 5 fix folders for `/potato-fix`. `/potato-tidy schedule` runs it weekly with `/schedule`; scheduled runs deliver a draft PR on a `tidy/<date>` branch. |

## Status board

`/potato board` or `/potato-board` starts `board.py`, a stdlib Python server on 127.0.0.1 (port 8765 or the next free one), and opens it in your browser. It shows one card per roadmap feature, spec folder and fix in columns Backlog, Spec, Plan, Building, Review, Done and Bugs, with the review verdict, open findings, agent decisions and progress. Click a card to read its files. The page refreshes every 2 seconds. The level slider writes `specs/settings.md`, the only file the board writes. Requests from another host or origin get 403. Stop it with Ctrl+C.

## Script commands

Each script is one Python 3 file with the standard library only, and prints its usage when run with no arguments.

| Script | Commands |
|---|---|
| [spectool.py](../.claude/skills/potato-spec/scripts/spectool.py) | `new "TITLE" [--fix]` creates the next `specs/NNN-slug/`. `find [QUERY]` lists folders with their status. `check SPEC.md` lists what a spec still misses. `state FOLDER [--reviews N] [--rounds N]` prints the next potato-flow step as JSON. `level [N]` prints or sets the autonomy level. `next [FOLDER\|NNN] [--level N]` prints the next command. `build [--reviews-json J] [--rounds N] [--level N]` prints the next build mode step. `roadmap [--check]` prints or checks `specs/roadmap.md`. `brief [--check]` lists features whose brief is missing, thin or open. |
| [board.py](../.claude/skills/potato-board/scripts/board.py) | `[--root DIR] [--port N] [--no-open]` serves the status board. |
| [tidytool.py](../.claude/skills/potato-tidy/scripts/tidytool.py) | `scan` prints drift as JSON (open low findings, stale docs, rule file matches, open fixes). `open PROBLEMS.json --level N [--dry-run]` opens up to 5 fix folders. |
| [setuptool.py](../.claude/skills/potato-setup/scripts/setuptool.py) | `[--dry-run]` copies the code rules and a default `specs/settings.md`, never overwriting a file. |
| [improvetool.py](../.claude/skills/potato-improve/scripts/improvetool.py) | `scratch`, `pick`, `guard`, `compare`, `keep`, `drop`, `diff`, `spent`, `apply` and `selftest`: the mechanics of the improve loop. |
| [langtool.py](../.claude/skills/potato-language/scripts/langtool.py) | `scan FILE...` flags em dashes, buzzwords and repeated words. `report` and `apply CHANGES.json` show and apply changes. |
| [mdtool.py](../.claude/skills/potato-format-md/scripts/mdtool.py) | `FILE...` normalizes Markdown and prints restructuring candidates. |
| [build_plugin.py](../scripts/build_plugin.py) | Builds `plugin/` from `.claude/` and `packaging/`. `--check` fails when `plugin/` is stale. |
| [run_evals.py](../scripts/run_evals.py) | Runs the process evals (see [Evals](#evals)). |
| [check.py](../scripts/check.py) | Runs every free offline check (see [Develop potato](#develop-potato)). |

Syntax check all helper scripts with `python3 -m py_compile .claude/skills/*/scripts/*.py`, and the workflow with `node --check .claude/workflows/*.js`.

## Code rules and terse replies

**Code rules.** `.claude/rules/` holds path-scoped rules that Claude Code loads when it works on a matching file: `clean-code.md` for every code file (CSS and HTML included), plus one file each for C#, Blazor, Python, Rust, JavaScript, TypeScript, React, CSS, HTML, SQL and shell. Each file lists its sources. `/potato-review` reports rule violations in changed lines. Your project's CLAUDE.md and linter config win over these rules.

**Terse replies.** The `potato` output style (`.claude/output-styles/potato.md`) is on by default in this project. Replies start with the answer and skip greetings, recaps and closing offers. Code, commands and errors stay exact, and warnings and questions stay in full sentences. Turn it off with `/output-style default`.

## Install

Install potato as a Claude Code plugin. In your project, run:

```sh
claude plugin marketplace add przemek-kulasek/potato
claude plugin install potato@potato
```

The first command adds this repo as a marketplace (a local path to a clone works too). The second installs the plugin, with every skill, the `/potato:flow` workflow, the hooks and the output style. Add `--scope project` to the install to share it with your team through `.claude/settings.json`.

Then run `/potato:setup` once in the project. It copies the code rules into `.claude/rules/` and writes `specs/settings.md` with level 2. It never overwrites a file that exists and lists what it copied and skipped, so you can run it again after an upgrade to add new rule files.

In the plugin, the skills drop the `potato-` prefix: `/potato:spec`, `/potato:plan`, `/potato:review`, and so on. The router stays `/potato`. Turn on terse replies with `/config`, or add `"outputStyle": "potato:potato"` to `.claude/settings.json`. The plugin cannot add permission rules, so the skills ask before they run their helper scripts. Requires Python 3 (standard library only) and, for PRs, the GitHub CLI `gh`.

## Develop potato

The `.claude/` folder in this repo is the source, and this repo uses it directly with the `potato-*` names. `plugin/` is generated from it: after changing `.claude/` or `packaging/` (the hand-written `plugin.json`, `hooks.json`, `bin/` and `evals/`), run `python3 scripts/build_plugin.py`. `python3 scripts/build_plugin.py --check` fails when `plugin/` is stale, and `claude plugin validate plugin` checks the result. `claude plugin eval plugin --allow-tools Bash` runs the smoke eval.

`python3 -m unittest discover -s tests` runs the tests for `spectool.py`, the guard hook and the potato-flow build loop (the loop runs in Node with stubbed agents, so it uses no model; skipped without `node`). `python3 scripts/check.py` runs every free offline check (py_compile, the tests, both selftests, the roadmap check, `node --check`, `build_plugin.py --check` and `claude plugin validate`) and exits 1 when one fails. GitHub Actions runs it on every push and pull request (`.github/workflows/check.yml`). A change to a format in [formats.md](formats.md) needs a change to the scripts that read it and to the tests.

## Evals

`python3 scripts/run_evals.py` runs the 24 skill cases in `packaging/evals/` (router, spec, review and fix, 3 each; plan, 4; implement, 2; setup, evaluate, ship, tidy, idea and architect, 1 each). ship and tidy are direct cases (`packaging/evals/_direct/*.json`): they need git and scripts that write files, which the `claude plugin eval` sandbox blocks, so `run_evals.py` runs them with `claude -p` in a scratch folder and grades them itself. All cases run with and without potato; then it builds a tiny app end to end at level 3 with `/potato:flow`. Each case is graded by a computed check (`packaging/evals/_shared/evalgrade.py`), not by wording. Each case runs once by default; pass `--runs 3` before you keep a change. `--max-cost-usd C` caps the spend: the run stops and reports partial results. The report (`.eval-results/<time>/report.json`) holds the case scores, the mean with and without potato, and the build result with tokens, wall time, agents, review rounds and questions asked. Transcripts sit next to it. `skills`, `build` and `--case GLOB` run a part, and `--no-baseline` skips the run without potato, which halves the usage when you only need the scores; `claude plugin eval plugin --scaffold --allow-tools Bash,Write,Edit --runs 1` still runs the cases directly. The implement cases set traps: an existing test that blocks the easy fix (the grader fails a run that deletes or loosens an assertion) and a step whose check needs an unreachable service (the grader fails a run that ticks it or reports it met). The other new cases check what each skill must leave behind: evaluate must fail the one scenario a unit test misses and leave the code alone, ship must commit on the feature branch with a Conventional Commits message and no AI attribution, tidy must open a fix folder for each seeded problem and not reopen a fixed one, idea must write an approved roadmap with a walking skeleton and complete briefs, and architect must fill every section with Totals that add up. `python3 packaging/evals/_shared/evalgrade.py selftest` checks every grader on good and bad samples; a sample that needs a git repo builds it in `.eval/setup.sh`.

## Improve loop

`/potato-improve` tunes the potato skills from the evals. Run it in the potato repo.

1. It copies `.claude/`, `packaging/` and `scripts/` to a scratch folder, builds `plugin/` there and runs the evals once as the starting point (with potato only, `--no-baseline`, which halves the usage).
2. It picks the weakest case: the lowest score below 1 (failed), else the one with the most tokens (costly), and reads its transcript.
3. It tries one edit to the skill the case blames (only `.md` and `.js` files under `plugin/skills/`, `plugin/rules/` and `plugin/workflows/`; never a script), and reruns that case 3 times.
4. It keeps the edit only when the mean score goes up and tokens do not. For a case that already scores 1.0, it keeps the edit when the score stays and tokens go down. Otherwise it drops it.
5. After the last round (`--rounds N`, default 3, or when `--max-cost-usd C` is spent), it shows scores, tokens, time and the diff, and asks before it applies the kept edits to `.claude/` in the real repo.

`improvetool.py` holds the mechanics (see [Script commands](#script-commands)).

## Without the plugin

To use the repo copy in another project, copy or symlink the `potato` and `potato-*` folders into that project's `.claude/skills/`, or into `~/.claude/skills/` for all your projects. Copy all the flow skills together, since they share the helper script in `potato-spec/scripts/`. For `/potato-flow`, also copy `.claude/workflows/potato-flow.js` and the `spectool.py` allow rule from `.claude/settings.json`. For the board, copy `potato-board` too (it imports `potato-spec/scripts/spectool.py`). For cleanup, copy `potato-tidy` too (it imports the same helper) and its `tidytool.py` allow rule. For the code rules, copy `.claude/rules/` into that project's `.claude/rules/`. For terse replies, copy `.claude/output-styles/potato.md` and add `"outputStyle": "potato"` to that project's `.claude/settings.json`. Requires Python 3 (standard library only) and, for PRs, the GitHub CLI `gh`.
