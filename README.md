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

Build features in small, reviewable steps. Each step writes a Markdown file into `specs/NNN-slug/`, and the next step reads it, so every step can start in a fresh session without losing context.

### One command: `/potato`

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

When it is unsure what kind of input you gave, it asks one question. In a project with code and no CLAUDE.md, it runs `/potato-context` first. When a spec interview hits a technical question that the code and your answers don't settle, the spec step researches it. Every step ends with `Next: /potato specs/NNN-slug`, so `/potato` is the only command you need.

### Autonomy levels

The level lives in `specs/settings.md` (`Level: N`), default 2. Check it with `python3 .claude/skills/potato-spec/scripts/spectool.py level`.

| Gate | 1 Guided | 2 Balanced | 3 Auto | 4 Full |
|---|---|---|---|---|
| Interview for spec or idea | yes, plus questions at plan | yes | yes, all up front | yes, all up front |
| Approve roadmap | user | user | user | agent |
| Approve spec and plan | user | user | agent | agent |
| Implement and review | step by step, user starts each | potato-flow loop | automatic | automatic |
| Review findings | user decides | user decides | agent fixes, up to the round limit | agent fixes, up to the round limit |
| Git | user confirms each step | user confirms each step | commit per feature on `build/<slug>`, no push | commit per feature on `build/<slug>`, no push |

At levels 3 and 4, questions after the interview are decided by the agent (the recommended option) and logged as such. No level pushes, merges or opens a pull request without asking you.

### Under the hood

`/potato` runs these skills. You can still call each one directly; they read the level too.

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

Research is optional. The idea and architect steps run only for a new app or an epic; a single feature starts at the spec.

### Bugs and small changes

`/potato-fix` reproduces the problem, writes `specs/NNN-fix-slug/fix.md`, adds a failing test and fixes the root cause on a `fix/` branch. Then run `/potato-ship`, with `/potato-review` first for risky fixes. When a fix turns out to be bigger, it sends you to `/potato-spec`.

### Hands-off implement and review

`/potato-flow specs/NNN-slug` is a Claude Code dynamic workflow that replaces steps 7 and 8. `/potato` starts it at level 2 and up. It runs `/potato-implement`, then `/potato-review`, each in a fresh agent, in the background. When the review says `Changes needed`, the findings go back to implement and the loop runs again, up to 2 rounds (`--rounds N` to change). For a fix it runs the review only.

It stops and tells you the next step when the spec or plan is not approved, a step needs your answer, a step changes nothing, the round limit is reached, or the review passes (`Next: /potato specs/NNN-slug`). When an agent needs a permission you haven't granted, the run pauses and asks you. It never commits, pushes or ships. Watch it with `/workflows`.

On the Pro plan, turn on dynamic workflows in `/config` first.

### Automatic build

At level 3 or 4, `/potato-flow` with no folder runs build mode: it builds the whole approved roadmap (`specs/roadmap.md`) without you. `/potato` offers it when the roadmap is approved.

- **What it does.** For each unfinished feature in roadmap order, it runs `/potato-spec`, `/potato-plan`, `/potato-implement`, `/potato-review`, `/potato-evaluate` and `/potato-ship`, each in a fresh agent. A feature waits until every feature in its Needs column is Done. The agent approves specs and plans itself and logs every question it decided as `decided by agent at level N`.
- **Checks.** Review findings and evaluation failures go back to implement, up to 2 rounds per feature (`--rounds N`). The evaluator starts the app and checks each Given/When/Then scenario like a user.
- **Git.** Each feature is committed on the current branch, or on a new `build/<slug>` branch when you start on the default branch. It never pushes, merges or opens a pull request.
- **Where it stops.** Level below 3, roadmap missing or not approved, uncommitted changes outside `specs/` before a feature starts, a round limit, a question with no safe answer, a failed or stopped step, a step that changes nothing, or the step limit. Each stop shows the reason and a `Next:` line. Run `/potato-flow` again to resume from the first unfinished step; finished features are not redone.
- **End.** It logs features done and left, the number of decisions the agent made, and a `Next:` line. Watch it with `/workflows`.

### Example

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

### Files

```text
specs/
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

## Helpers

| Skill | What it does |
|---|---|
| `/potato-board` | Opens a local status board (stdlib Python server on 127.0.0.1, one HTML page, works offline): one card per roadmap feature, spec folder and fix in columns Backlog, Spec, Plan, Building, Review, Done and Bugs, with review verdict, open findings and agent decisions. Click a card to read its files. Updates every 2 seconds while potato works. The level slider sets `specs/settings.md`, the only file it writes. |
| `/potato-commit` | Writes a Conventional Commits message for your changes and commits after you approve. No AI co-author. |
| `/potato-evaluate` | Starts the app and checks each acceptance scenario of a reviewed feature like a user (browser tool when configured, else curl, the CLI or tests). Failures become plan steps. Build mode runs it after review. |
| `/potato-format-md` | Reformats Markdown files for readability without changing the content. |
| `/potato-language` | Proofreads text and fixes its style. |
| `/potato-improve` | For potato itself: runs the process evals in a scratch copy, tries one skill edit per round on the weakest case (failed first, else the costliest), keeps it only when the score rises over 3 runs and tokens do not, then shows scores, tokens, time and the diff and asks before applying. `--rounds N` (default 3), `--max-cost-usd C`, `--case GLOB`. |
| `/potato-setup` | Copies the code rules into `.claude/rules/` and a default `specs/settings.md` into a project, skipping files that exist. In the plugin it is `/potato:setup`, the step after install. |
| `/potato-tidy` | Finds drift (rule violations, dead code, stale docs, open low review findings) and opens up to 5 fix folders for `/potato-fix`. `/potato-tidy schedule` runs it weekly with `/schedule`; scheduled runs deliver a draft PR on a `tidy/<date>` branch. |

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

**Develop potato.** The `.claude/` folder in this repo is the source, and this repo uses it directly with the `potato-*` names. `plugin/` is generated from it: after changing `.claude/` or `packaging/` (the hand-written `plugin.json`, `hooks.json`, `bin/` and `evals/`), run `python3 scripts/build_plugin.py`. `python3 scripts/build_plugin.py --check` fails when `plugin/` is stale, and `claude plugin validate plugin` checks the result. `claude plugin eval plugin --allow-tools Bash` runs the smoke eval.

**Evals.** `python3 scripts/run_evals.py` runs the 15 skill cases in `packaging/evals/` (router, spec, plan, review and fix, 3 each) with and without potato, then builds a tiny app end to end at level 3 with `/potato:flow`. Each case is graded by a computed check (`packaging/evals/_shared/evalgrade.py`), not by wording. Each case runs once by default; pass `--runs 3` before you keep a change. `--max-cost-usd C` caps the spend: the run stops and reports partial results. The report (`.eval-results/<time>/report.json`) holds the case scores, the mean with and without potato, and the build result with tokens, wall time, agents, review rounds and questions asked. Transcripts sit next to it. `skills`, `build` and `--case GLOB` run a part; `claude plugin eval plugin --scaffold --allow-tools Bash,Write,Edit --runs 1` still runs the cases directly. `python3 packaging/evals/_shared/evalgrade.py selftest` checks every grader on a good and a bad sample.

**Without the plugin.** To use the repo copy in another project, copy or symlink the `potato` and `potato-*` folders into that project's `.claude/skills/`, or into `~/.claude/skills/` for all your projects. Copy all the flow skills together, since they share the helper script in `potato-spec/scripts/`. For `/potato-flow`, also copy `.claude/workflows/potato-flow.js` and the `spectool.py` allow rule from `.claude/settings.json`. For the board, copy `potato-board` too (it imports `potato-spec/scripts/spectool.py`). For cleanup, copy `potato-tidy` too (it imports the same helper) and its `tidytool.py` allow rule. For the code rules, copy `.claude/rules/` into that project's `.claude/rules/`. For terse replies, copy `.claude/output-styles/potato.md` and add `"outputStyle": "potato"` to that project's `.claude/settings.json`. Requires Python 3 (standard library only) and, for PRs, the GitHub CLI `gh`.
