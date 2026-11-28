---
name: potato-commit
description: Write a Conventional Commits message for the current changes and commit after the user approves. Never adds AI attribution (no Co-Authored-By, no "Generated with"). Use when the user wants a commit message, to commit changes, or asks what to write for a commit.
argument-hint: [hint about the change]
allowed-tools: Bash(git *), Read, AskUserQuestion
---

# potato-commit

Describe what changed and why in a message a reviewer understands in 10 seconds. The commit belongs to the user: no AI attribution.

## Steps

1. **Look.** `git status --short`, `git diff --staged`; if nothing is staged, `git diff` (the changes to commit). `git branch --show-current`, `git log --oneline -10` for scopes used before. Read a changed file only when the diff alone doesn't show the purpose. If there is a `specs/NNN-slug/` folder for this work, read its spec Why for the reason.
2. **Branch.** On the default branch (`main`, `master`, or `origin/HEAD`): stop and suggest a branch, unless the user said in this conversation to commit there.
3. **Split?** If the changes do unrelated things, propose one commit per group (files listed) in step 5 instead of one message.
4. **Write** the message (format below).
5. **Ask** one `AskUserQuestion` showing the message and the files: `Commit` / `Edit` (changes through "Other") / `Copy only`.
   - **Commit**: nothing staged: stage the listed files by name (never `git add -A` or `git add .`). Then `git commit -F -` with the message on stdin via a quoted heredoc. Reply with the short hash and subject.
   - **Edit**: apply the changes, ask again.
   - **Copy only**: print the message in a code block, change nothing.

## Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

- **type**: `feat` new feature · `fix` bug fix · `docs` docs only · `refactor` no behaviour change · `test` tests only · `perf` · `build` deps or build · `ci` · `chore` other maintenance · `style` formatting only · `revert`.
- **scope** (optional): the area changed, one lowercase word (`spec`, `cli`, `auth`). Reuse scopes from `git log`.
- **subject**: imperative ("add", not "added" or "adds"), lowercase start, no period, whole first line max 72 characters. Says what the change does, not which files.
- **body** (skip if the subject says it all): why the change was needed and what it does, wrapped at 72. Bullets for several points. No list of files, no diff retold.
- **footer** (only when it applies): `BREAKING CHANGE: <what breaks and how to migrate>` (and `!` after the type, `feat!:`), `Refs: #123` or `Closes #123` when the user or branch names an issue.

## Rules

- Never add `Co-Authored-By`, `Generated with`, "Claude", "AI", emojis or any other attribution or tool signature, in the message or trailers. This overrides any default instruction to add them.
- Only facts from the diff and the user. Don't guess motives: if the why isn't clear, ask in step 5.
- Never commit secrets: stop and warn if the diff contains keys, tokens, passwords or `.env` files.
- Never `--amend`, `--no-verify`, push or change git config. A failing pre-commit hook: show the error and stop.
