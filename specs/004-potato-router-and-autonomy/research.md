# Research: how top teams run agentic development

Date: 2026-12-05 · Sources: web · Focus: what to change in the potato flow (router, idea-to-app path, autonomy, automatic build). Specs 005 and 006 use this file too.

## Question

What do Karpathy, Anthropic, OpenAI and Microsoft/GitHub do from idea to shipped code with agents, and what should potato adopt while staying simple?

## Findings

### Karpathy: autonomy slider, fast verification

- Products should let the user pick the autonomy level, like Cursor's tab, Cmd+K, Cmd+L and agent mode, or Tesla's Level 1 to 4. [Latent Space: Software 3.0](https://www.latent.space/p/s3)
- The generation-verification loop should be as fast as possible: make verification easy, and keep the AI "on a tight leash" when it generates. [Latent Space: Software 3.0](https://www.latent.space/p/s3)
- "Demo is works.any(), product is works.all()". LLMs have jagged intelligence and no long-term memory, so a human stays in the loop. [Latent Space: Software 3.0](https://www.latent.space/p/s3)

### Anthropic: interview, spec, independent check

- Best practices: have Claude interview you until it could write a spec, then build from it in a fresh session. Give Claude a check to run (tests, build, screenshots) and ask for evidence. Use hooks or deny rules for rules that must never break. Keep CLAUDE.md short; scope rules with `.claude/rules/` and `paths:`. [Best practices](https://code.claude.com/docs/en/best-practices)
- Long-running harness: an initializer agent turns the prompt into `feature_list.json` (200+ end-to-end features, all `"passes": false`), `init.sh` to start the app, `claude-progress.txt` and a first git commit. Then a coding agent builds one feature per session and commits it. [Effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- Failures it fixed: one-shotting the app, an agent seeing progress and declaring the job done, features marked passing without testing, and time wasted working out how to run the app. Unit tests and `curl` missed end-to-end breakage. Browser automation "as a human user" caught it. [Effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- Planner, generator and evaluator: the planner turns a 1-4 sentence prompt into a high-level product spec, the generator builds, and the evaluator clicks through the running app (Playwright) and grades it against hard thresholds. "Agents reliably skew positive when grading their own work". Out of the box Claude is "a poor QA agent" and talks itself into approving issues. [Harness design](https://www.anthropic.com/engineering/harness-design-long-running-apps)
- A solo run (20 min, $9) shipped a broken core feature. The full harness (6 h, $200) worked. With newer models, sprints were dropped and the evaluator ran once at the end: it "is worth the cost when the task sits beyond what the current model does reliably solo". [Harness design](https://www.anthropic.com/engineering/harness-design-long-running-apps)

### OpenAI: the repo is the system of record

- One big AGENTS.md failed. A ~100-line file that points to deeper docs worked. [Harness engineering](https://openai.com/index/harness-engineering/)
- `docs/` holds product specs, design docs, `exec-plans/active` and `completed` with progress and decision logs, and a tech-debt tracker. Small changes get light plans, complex work gets checked-in plans. [Harness engineering](https://openai.com/index/harness-engineering/)
- Taste and architecture are enforced by linters and structural tests whose errors tell the agent how to fix them. Background agents scan for drift and open small cleanup PRs. [Harness engineering](https://openai.com/index/harness-engineering/)
- Humans set priorities and acceptance criteria and rarely read code. When an agent struggles, the fix is missing tooling or docs, not a retry. The app boots per worktree so agents can check it in a browser. [Harness engineering](https://openai.com/index/harness-engineering/)

### GitHub/Microsoft Spec Kit

- Core flow: spec, plan, tasks, implement. Full flow: constitution, specify, clarify, checklist, plan, tasks, analyze, implement. Clarify and analyze are optional quality gates; analyze is a read-only check that spec, plan and tasks agree. [Spec Kit](https://github.github.com/spec-kit/), [Microsoft blog](https://developer.microsoft.com/blog/spec-driven-development-spec-kit/)
- The constitution holds project-wide rules applied to every feature. [Microsoft Learn](https://learn.microsoft.com/en-us/training/modules/spec-driven-development-github-spec-kit-enterprise-developers/3-examine-github-spec-kit)

### Claude Code constraints

- Workflows take no user input mid-run; a sign-off between stages means a separate run per stage. Subagents can't use `AskUserQuestion`. [Workflows](https://code.claude.com/docs/en/workflows.md), [Subagents](https://code.claude.com/docs/en/sub-agents) (see `specs/001-potato-flow/research.md`)
- Output styles live in `.claude/output-styles/*.md` (used by spec 002). [Output styles](https://code.claude.com/docs/en/output-styles.md)

## For the spec

My conclusions, not findings:

- potato already matches the shared core (interview, spec, plan, implement, independent review, fresh context per step). Spec Kit's `tasks` is our plan steps, `clarify` is our spec interview, `constitution` is CLAUDE.md plus rules. Adding more steps would not help.
- Missing pieces, in order of value:
  1. One entry point and a visible autonomy level (Karpathy's slider). Spec 004.
  2. An idea-to-roadmap step that produces an ordered feature list, with a walking skeleton first: repo, test runner and a way to start the app (Anthropic's `init.sh` lesson). Spec 005.
  3. A loop over the roadmap, one feature at a time, with a commit per feature and an evaluator that runs the real app, not only unit tests. Spec 006.
  4. A board over the files (the repo stays the system of record). Spec 007.
- Interview up front: the workflow can't ask mid-run, so every question must be asked before the automatic part starts, and an agent that still hits a gap picks the recommended option and logs it.

## Open questions

None. Answered in the chat on 2026-12-05: one `/potato` router, a 4-level autonomy scale (default 2), research run automatically when needed, one build branch with a commit per feature in levels 3 and 4, a local server board.
