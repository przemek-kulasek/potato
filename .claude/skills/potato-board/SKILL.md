---
name: potato-board
description: Open a local status board for the project's specs/ in the browser. One card per roadmap feature, spec folder and fix in columns Backlog, Spec, Plan, Building, Review, Done and Bugs, with review verdicts, open findings, agent decisions and progress, updated live, plus a slider for the autonomy level. Use when the user wants a board, kanban, status, dashboard or progress view of the potato work.
argument-hint: [--port N]
allowed-tools: Bash(python3 *)
---

# potato-board

Start the board and leave it running. It reads `specs/` and writes only `specs/settings.md` (the level slider).

## Steps

1. Run `python3 ${CLAUDE_SKILL_DIR}/scripts/board.py` from the project root with the Bash tool in the background (`run_in_background`), adding `--port N` when given. It binds to 127.0.0.1, takes port 8765 or the next free one, and opens the default browser.
2. Read its first output line (`potato board: http://127.0.0.1:PORT/`). It says `Cannot start the board`: show that line and stop.
3. Reply with one line: `Board: <URL> (stop it with Ctrl+C or by ending the background task)`.

## Rules

- Never edit spec, plan or fix files from this skill; the board is read-only except the level.
- No browser on the machine (SSH, container): add `--no-open` and give the URL.
