---
name: potato-evaluate
description: Check an implemented feature (specs/NNN-slug) by running the app like a user. Starts the app with the project's start command, exercises every Given/When/Then scenario of the spec, records pass or fail with evidence in plan.md, and turns failures into plan steps. Use when the user wants to evaluate, QA, test the running app, run an end-to-end or acceptance check after review.
argument-hint: <specs/NNN-slug>
allowed-tools: Bash, Read, Edit, Glob, Grep, AskUserQuestion, mcp__playwright, mcp__claude-in-chrome
---

# potato-evaluate

Judge the feature from the outside: does the running app do what each scenario says? Run in a fresh session, not the one that wrote the code.

`T` = `python3 ${CLAUDE_SKILL_DIR}/../potato-spec/scripts/spectool.py`.

## Steps

1. **Gate.** Level `L` = `level N` in the argument, else the first line of `T level`. Folder from the argument, else `T find`. `plan.md` needs `Verdict: Pass` under `## Review`. If not, name `/potato-review <folder>` and stop.
2. **Read.** CLAUDE.md (start, test and build commands, health check), `spec.md` (every Given/When/Then line, edge cases, success criteria), `plan.md` (Outcome, Validation).
3. **Kind.** User-facing (web app, API, CLI, TUI): check through that interface. No user-facing part (library, script): run the end-to-end check from the spec or plan Validation instead.
4. **Start.** Run the start command from CLAUDE.md in the background and note the command. CLAUDE.md names a health check: call it every 2 seconds until it answers healthy, at most 120 seconds; not healthy in time: record failed scenario `E1` with the last health check answer and the last 20 log lines, and go to step 7. No health check: wait until it answers (port, prompt or output). No start command or it fails: record that as a failed scenario `E1` with the error and go to step 7.
5. **Tool.** Web UI and a browser tool is configured (Playwright MCP or Claude in Chrome): use it. Else use curl, the CLI or the test runner, and write `no browser` in How.
6. **Check** each scenario as a user would: set up the Given, do the When, compare the Then with what you see. Evidence = the exact command or actions and the output, status code or text seen (short). Never mark a scenario Pass without having run it.
7. **Record.** Remove any old `## Evaluation`, then add the new one at the end of `plan.md`:

   ```
   ## Evaluation

   Date: <YYYY-MM-DD> · Result: Pass | Fail · Started with: `<command>`

   | # | Scenario | How | Result | Evidence |
   |---|---|---|---|---|
   | E1 | US1: Given ..., when ..., then ... | CLI, no browser | Pass | `wc a.txt` printed `3` |
   ```

   Any Fail means `Result: Fail`.
8. **Failures.** For each Fail add `- [ ] **S#** (eval E1): <what to fix>` to `## Steps` (next free number), so implement picks it up.
9. **Stop the app.** Kill every process you started and check the port or process is gone.
10. Reply in one line: result, pass count (`E: 4/5`), and `Next: /potato <folder>`.

## Rules

- Test the app, not the code: don't read the diff to decide a result, and don't change code, tests or the spec. The one exception: when the caller asks, set a failed feature's spec Status from Done back to Approved.
- A scenario you can't run (missing data, external service) is Fail with the reason, not Pass.
- Level 3-4: never ask. Level 1-2: ask (one `AskUserQuestion`) only when CLAUDE.md gives no start command and you cannot find one.
