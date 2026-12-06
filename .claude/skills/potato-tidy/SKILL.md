---
name: potato-tidy
description: Find drift in the project (rule violations, dead code, stale docs, open low review findings) and open one small fix folder (specs/NNN-fix-slug/fix.md) per problem, at most 5 per run, for /potato-fix. Can schedule itself to run weekly. Use when the user wants to tidy up, clean up, find drift, dead code, stale docs or rule violations, or schedule a cleanup.
argument-hint: [schedule [interval] | scheduled] [level N]
allowed-tools: Bash, Read, Write, Glob, Grep, AskUserQuestion, Agent, Skill
---

# potato-tidy

Find what drifted and hand each problem to the fix path. Tidy only creates fix folders; it never fixes anything.

`T` = `python3 ${CLAUDE_SKILL_DIR}/../potato-spec/scripts/spectool.py`. `X` = `python3 ${CLAUDE_SKILL_DIR}/scripts/tidytool.py`.

## Steps

1. **Mode and level.** Argument `schedule [interval]`: go to step 8. Argument `scheduled`: level 3, no user present. Else level `L` = `level N` in the argument, or the first line of `T level`. Read CLAUDE.md.
2. **Scan.** Run `X scan` from the project root. It gives open low review `findings`, stale `docs` items, the files each rule file applies to (`rules`) and `open_fixes`.
3. **Rules.** For each rule file and its files, read the rule lines and the files. Report a line only when it breaks one specific rule line; quote the rule and name the rule file. Skip what CLAUDE.md or the linter config allows. Many files: one `Agent` (Explore) per rule file.
4. **Dead code.** Find functions, classes, exported names and scripts that nothing uses. Grep each name across the repo, including config, manifests and Markdown. Used means a caller, import, export, entry point (manifest scripts, `main`, CLI, routes, skill or workflow references) or a config or string that names it. Put what you searched in `detail`.
5. **Docs.** Keep the `docs` items that really name a project file, folder, script or skill (drop branch names and similar). Also check commands in docs (`npm run x`, `make x`) against the manifest. Don't check external URLs.
6. **Collect.** Write all problems as one JSON list to a file from `mktemp` (outside the repo): `{kind, title, where, current, expected, detail}`, kind `finding`, `doc`, `rule` or `dead`, `where` = `path:line` (findings keep their `specs/NNN-slug F#`). None: reply `Tidy: nothing found. Next: /potato` and stop; write nothing.
7. **Open.**
   - Level 1-2: run `X open <file> --level L --dry-run`, show `would_open` and `rest`, and ask one `AskUserQuestion` (multiSelect) which to open, all of `would_open` recommended. None picked: write nothing, reply `Tidy: nothing opened. Next: /potato` and stop. Else write only the picked problems to the file.
   - Level 3-4: don't ask.
   - Run `X open <file> --level L`. Reply with exactly one line, no list or recap: `Tidy opened <folders>. Not opened: <where of each rest item>. Next: /potato` (drop `Not opened` when `rest` is empty; nothing opened: `Tidy: nothing opened.`).
8. **Schedule.** Run the `schedule` skill with the `Skill` tool: a weekly task (or the interval the user named) that runs `/potato-tidy scheduled` in this repo. Show how to list and delete it (`/schedule list`, `/schedule delete`). The skill is missing or fails: say scheduling is not available here and that `/potato-tidy` runs by hand. Then stop.
9. **Scheduled delivery** (`scheduled` only, after step 7 opened at least one folder):
   1. `git switch -c tidy/<YYYY-MM-DD>`, `git add` the opened folders only, commit `chore(specs): open tidy fix folders`.
   2. `git push -u origin tidy/<YYYY-MM-DD>`, then `gh pr create --draft` with the opened folders as the body.
   3. No remote, push or `gh` fails: report the cause and keep the local branch. Nothing opened: no branch, no PR.

## Rules

- Only `X open` writes files. Never edit source, docs or review tables.
- Report only problems with evidence: a quoted rule, the searches that found no use, the missing path.
- Manual runs never commit, push or open a pull request. Scheduled runs never touch the default branch and never merge.
