# Research: potato-flow as a Claude Code dynamic workflow

Date: 2026-11-29 · Sources: web (Claude Code docs) · Focus: compare options and recommend one

## Question

Can potato-flow (the hands-off implement and review loop) be built as a Claude Code dynamic workflow instead of the headless `claude -p` script in the current plan? What does a workflow allow, where does it fall short, and which option should the spec take?

## Findings

### What a workflow is

- A dynamic workflow is "a JavaScript script that orchestrates many subagents at once". Claude writes it or you save one, and a runtime runs it in the background. [Workflows](https://code.claude.com/docs/en/workflows.md)
- Each `.js` file in `.claude/workflows/` (project) or `~/.claude/workflows/` (personal) is a workflow. Plugins can ship a `workflows/` folder. Project beats personal on a name clash. [.claude directory](https://code.claude.com/docs/en/claude-directory.md), [Workflows](https://code.claude.com/docs/en/workflows.md)
- Format: `export const meta = { name, description }` (a plain object literal, with optional `phases`), then a body with top-level `await` that calls `agent()`, `pipeline()`, `parallel()`, `phase()` and `log()`. `args` is a global holding what the user passed. [Workflows](https://code.claude.com/docs/en/workflows.md)
- `agent(prompt, opts)` takes options including `schema` (structured result), `label` and `stallMs`. It returns `null` when stopped or on an unrecoverable API error. The docs give no full API reference for the other functions. [Workflows](https://code.claude.com/docs/en/workflows.md)
- The script "holds the loop, the branching, and the intermediate results itself". Loops such as "stop once two rounds in a row find nothing new" are plain JavaScript. [Workflows](https://code.claude.com/docs/en/workflows.md)
- The script itself has "no direct filesystem or shell access"; only its agents read and write files. [Workflows](https://code.claude.com/docs/en/workflows.md)

### Running, limits and plans

- You start a saved workflow with `/<name>` and pass arguments in the prompt. Runs go in the background. `/workflows` shows them and lets you pause (`p`), stop (`x`), restart an agent (`r`) and save a run (`s`). A run does not continue after you leave the session. [Workflows](https://code.claude.com/docs/en/workflows.md)
- Workflows are on all paid plans. On Pro you turn them on in the "Dynamic workflows" row of `/config`. The size guideline defaults to `small` on Pro. Runs count toward plan usage and rate limits. [Workflows](https://code.claude.com/docs/en/workflows.md)
- Limits: 16 concurrent agents by default, 1,000 agents per run, and a stall timeout per agent. There is no documented timeout for a whole run. [Workflows](https://code.claude.com/docs/en/workflows.md)
- Workflows also run in `claude -p` and the Agent SDK, but their prompts are not auto-approved there: you need an allow rule (`Workflow` or `Workflow(<name>)`), auto or bypass mode, or a `PreToolUse` hook. The `ultracode` keyword does not work in `-p`. [Workflows](https://code.claude.com/docs/en/workflows.md)

### Human input and permissions

- "No mid-run user input." For a sign-off between stages, "run each stage as its own workflow". [Workflows](https://code.claude.com/docs/en/workflows.md)
- Workflow agents "use your permission rules". "A run pauses on its own only for agent permission prompts and a usage-limit wait." The docs advise adding the tools the agents need to your allow rules before a long run. [Workflows](https://code.claude.com/docs/en/workflows.md)
- Subagents can't use `AskUserQuestion`: it is removed "from every subagent", even when it is listed in `tools`. [Subagents](https://code.claude.com/docs/en/sub-agents)
- A permission prompt from a background subagent shows up in the main session and names the subagent. Esc denies that one call without stopping the subagent. [Subagents](https://code.claude.com/docs/en/sub-agents)

### Skills inside agents

- Subagents "can still invoke unlisted project, user, and plugin skills through the Skill tool". A custom agent can also preload skills with the `skills` frontmatter field. [Subagents](https://code.claude.com/docs/en/sub-agents)
- The workflows page does not say whether a workflow `agent()` can call the Skill tool, use a custom agent type from `.claude/agents/`, or starts with a fresh context. [Workflows](https://code.claude.com/docs/en/workflows.md)

## For the spec

My conclusions, not facts from the docs:

- **Option A: workflow only** (`.claude/workflows/potato-flow.js`). The loop is JavaScript. Each step is an `agent()` told to run `/potato-implement` or `/potato-review`, and it returns a `schema` result (verdict, open steps, question). Structured results replace the `QUESTION:`/`BLOCKED:` text parsing. Permission prompts show up in your session, which matches L3 ("a human approves exceptions") better than a silent deny. CI is still possible through `claude -p` with a `Workflow(potato-flow)` allow rule. Costs:
  - JavaScript instead of a Python helper, and specific to Claude Code (CLAUDE.md asks for Python helpers and tool-agnostic skills).
  - Pro users must turn workflows on.
  - It depends on agents being able to run skills, which isn't documented for workflow agents.
- **Option B: keep `flow.py`.** It is already half built (17 of 25 tests passing), uses only the standard library, and runs from any shell. It isn't the native feature, has no progress view, and a denied command stops the run instead of asking you.
- **Option C: both.** One shared behaviour with two implementations: double the upkeep for little gain at L3.
- **Recommendation: A**, after a short spike that proves the one undocumented assumption: a workflow `agent()` can run `/potato-implement` through the Skill tool and return a schema result. If the spike fails, fall back to B. Either way, the spec should drop R9, R12 and R21 in their current form, because the workflow uses the project's permission rules instead of its own allowlist. CLAUDE.md needs a line allowing `.claude/workflows/*.js` as an exception to the Python-only rule.
- **Draft `flow.py`:** with A, delete it. Its tests and state logic (reading `plan.md`, `fix.md`, the verdict) can move into the agents' prompts and schema.

## Open questions

- Can a workflow `agent()` invoke a project skill (`/potato-implement specs/NNN`) through the Skill tool? This needs a spike, because the docs don't say.
- Does each workflow `agent()` start with a fresh context (needed for an independent review)? The docs don't say.
- Should denied or prompted actions pause the run for your approval (the workflow default), or should the project pre-allow a list so long runs don't stop?
- Is the CI use (US3) still wanted, given that it now needs a `Workflow(potato-flow)` allow rule in `claude -p`?
- Do we accept JavaScript in `.claude/workflows/` as an exception to the Python-only helper rule in CLAUDE.md?

## Sources

- [Dynamic workflows](https://code.claude.com/docs/en/workflows.md): official Claude Code docs, the main source for workflows.
- [The .claude directory](https://code.claude.com/docs/en/claude-directory.md): official docs, where workflow files live.
- [Subagents](https://code.claude.com/docs/en/sub-agents): official docs, skills and `AskUserQuestion` in subagents, permission prompts.
- [Skills](https://code.claude.com/docs/en/skills): official docs, `context: fork`, `agent`, `allowed-tools` scope.
- [Permissions](https://code.claude.com/docs/en/permissions): official docs, permission modes and allow rules.
