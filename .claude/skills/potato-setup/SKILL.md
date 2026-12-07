---
name: potato-setup
description: Set up potato in a project. Copies the code rules into .claude/rules/ and writes a default specs/settings.md, never overwriting a file that exists, and lists what it copied and skipped. Use when the user wants to set up potato, install rules, init the project or add the potato project files after installing the plugin.
argument-hint: [--dry-run]
allowed-tools: Bash(python3 *)
---

# potato-setup

Put the files a plugin cannot carry into the project: the code rules and the autonomy level file.

## Steps

1. **Copy.** From the project root, run `python3 ${CLAUDE_SKILL_DIR}/scripts/setuptool.py`, adding `--dry-run` when the argument has it. If it exits 2, show its message and stop.
2. **Reply** with the `N copied, M skipped` line, the copied files, and the skipped files only when some were skipped. End with `Next: /potato`.

## Rules

- Never overwrite, move or delete a project file. Skipped files stay as the user left them.
