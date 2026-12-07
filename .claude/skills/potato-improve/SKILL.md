---
name: potato-improve
description: Improve the potato skills with the process evals. Runs the evals in a scratch copy, reads the transcript of the weakest case (failed first, else the costliest by tokens), tries one skill edit per round, reruns that case 3 times and keeps the edit only when the score goes up and tokens do not (for a case that already passes: score not lower, tokens lower). Reports scores, tokens, time and the diff, then asks before applying. Use when the maintainer wants to improve, self-improve or tune the potato skills from eval results.
argument-hint: [--rounds N] [--max-cost-usd C] [--case GLOB]
allowed-tools: Bash, Read, Edit, Glob, Grep, AskUserQuestion
---

# potato-improve

Find the weakest eval case, fix the skill behind it in the built plugin of a scratch copy, and keep the fix only when the evals prove it better. The real repo changes only after the user approves.

`I` = `python3 ${CLAUDE_SKILL_DIR}/scripts/improvetool.py`. `E` = `python3 <dir>/scripts/run_evals.py skills --runs 3 --no-baseline` (the loop compares only scores with potato).

## Steps

1. **Start.** Work from the potato repo root. No `scripts/run_evals.py` there: reply `potato-improve runs only in the potato repo.` and stop. Parse `--rounds N` (default 3), `--max-cost-usd C` and `--case GLOB`. Note the start time (`date +%s`).
2. **Baseline.** Run `I scratch`; it prints `{dir, runs, kept}`. Run `E [--case GLOB] [--max-cost-usd <C>] --out <runs>/base`. It fails or writes no report: report the error, change nothing and stop. Else run `I keep <dir> <runs>/base/report.json`.
3. **Rounds**, up to N. Before each, cost left = C minus `I spent <runs>`; at zero or below, stop the rounds.
   1. `I pick <kept>`: it prints `{case, reason, score, tokens, trace, skill}`.
   2. Read the trace and `<dir>/<skill>`. `failed`: find where the run went wrong and fix that cause. `costly`: cut tokens with shorter instructions or fewer steps.
   3. Make ONE edit in `<dir>` only, to `.md` or `.js` files under `plugin/skills/`, `plugin/rules/` or `plugin/workflows/`. Keep the plugin names there (`/potato:spec`). Never edit `<dir>/.claude/`: Claude Code asks before each edit there.
   4. `I guard <dir>`. Exit 1: the refused paths are reverted; note it.
   5. `E --case <case> --max-cost-usd <left> --out <runs>/r<n>`. On a run error: `I drop <dir>`, note the error, stop the rounds.
   6. `I compare <kept> <runs>/r<n>/report.json`. `KEEP ...`: `I keep <dir> <runs>/r<n>/report.json`. `DROP ...`: `I drop <dir>`. Note the line as the reason.
4. **Report.** Show a table `round | case | edit | score before -> after | tokens before -> after | KEEP or DROP, why`, then the total wall time, the spend (`I spent <runs>`, and the cap if any), and the output of `I diff <dir>`.
5. **Apply.** No kept edit: say `No edit kept; nothing to apply.` and end; ask nothing. Else one `AskUserQuestion`: `Apply` (copy the kept edits into this repo) or `Discard`, Apply first. Apply: run `I apply <dir>` (it writes the edits back to `.claude/` and rebuilds `plugin/`), then `python3 scripts/build_plugin.py --check`. Discard, or no answer: change nothing.
6. Reply with one line: rounds run, edits kept, spend, and `Applied.` or `Nothing applied.`

## Rules

- Never edit the real repo before step 5. All edits go into `<dir>/plugin/`.
- Never edit eval cases, graders, fixtures or any script (`.py`). `I guard` reverts them.
- One edit per round. Trust a score only over 3 runs; never keep an edit from a partial run.
- Ask nothing before step 5. No user to answer counts as Discard.
