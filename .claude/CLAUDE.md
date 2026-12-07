# potato

A toolset for agentic development, built as Claude Code skills. It targets AI-for-SDLC level L3 now (multi-file work, a human approves exceptions) and L4/L5 later (see README).

## Layout

- `.claude/skills/<name>/SKILL.md`: one skill per folder, named `potato-*`, plus the `potato` router (`/potato`), which picks and runs the next step. Templates sit next to SKILL.md, helper scripts in `scripts/`.
- `.claude/rules/<language>.md`: per-file-type rules, loaded only for files matching their `paths:` globs.
- `.claude/workflows/<name>.js`: Claude Code dynamic workflows, started as `/<name>`. `potato-flow.js` loops implement and review; its status logic lives in `spectool.py state`.
- `plugin/`: the Claude Code plugin, generated from `.claude/` by `scripts/build_plugin.py` (skills renamed `potato-x` to `x`, so `/potato:spec`). Never edit it by hand; change `.claude/` or `packaging/` and rebuild. `packaging/` holds the hand-written plugin parts (`plugin.json`, `hooks.json`, `bin/potato-spectool`, `evals/`); `.claude-plugin/marketplace.json` makes the repo a marketplace.
- `packaging/evals/`: eval cases for `claude plugin eval` (`case.yaml`, `scaffold.sh`, `graders/`), seeded from `_fixtures/` and graded by `_shared/evalgrade.py`; `scripts/run_evals.py` runs them plus one build and writes `.eval-results/<time>/report.json`. Fixtures must never hold a `case.yaml` or `prompt.md` (cases are found recursively). The eval sandbox blocks git and file writes from Bash scripts: a skill that needs them gets a direct case (`_direct/<name>.json`), run by `run_evals.py` with `claude -p`. Review fixtures store the seeded-bug keywords hashed in `.eval/expect.txt` (make the lines with `evalgrade.py hash WORD...`), so an agent cannot read the answer. Samples that need git build it in `.eval/setup.sh`, run by the selftest in a temp copy.
- `specs/settings.md`: the project autonomy level (`Level: 1-4`, default 2), read and set by `spectool.py level`; every flow skill reads it.
- `specs/roadmap.md`: product, decisions and features in build order, written by potato-idea; `spectool.py roadmap [--check]` parses and checks it.
- `specs/architecture.md`: stack, components, data model, hosting and local environment, written by potato-architect, read by potato-plan.
- `specs/NNN-slug/`: brief.md (interview answers from potato-idea), research.md, spec.md, plan.md per feature; `specs/NNN-fix-slug/fix.md` per fix. Flow: context, idea (new app or epic), architect, research, spec, plan, implement, review, ship (fix is the short path).

## Commands

- Syntax check all helper scripts: `python3 -m py_compile .claude/skills/*/scripts/*.py scripts/*.py packaging/evals/_shared/evalgrade.py`
- Check the eval graders: `python3 packaging/evals/_shared/evalgrade.py selftest`
- Check the improve loop (keep rule, guard, pick): `python3 .claude/skills/potato-improve/scripts/improvetool.py selftest`
- Run the evals (uses plan usage or API spend, a few USD worth): `python3 scripts/run_evals.py [skills|build|all] [--runs 3] [--max-cost-usd C] [--case GLOB] [--no-baseline]`
- Syntax check workflows: `node --check .claude/workflows/*.js`
- Check a spec: `python3 .claude/skills/potato-spec/scripts/spectool.py check specs/NNN-slug/spec.md`
- Rebuild the plugin after changing `.claude/` or `packaging/`: `python3 scripts/build_plugin.py`; `--check` exits 1 when `plugin/` is stale.
- Validate the plugin: `claude plugin validate plugin` (and `claude plugin validate .` for the marketplace).
- Each script's usage is in its module docstring. Most print it when run with no arguments; `setuptool.py` and `board.py` act at once (setup copies files, the board starts a server), so read their docstring instead.
- Run the tests (spectool, tidytool, guard hook, eval scaffold, code rules, potato-flow loop with stubbed agents in Node): `python3 -m unittest discover -s tests`. A change to a parsed format (see `docs/formats.md`) needs a test.
- Run every free check before a commit: `python3 scripts/check.py` (CI runs it too, with ShellCheck, which is skipped where it is not installed). Try skills against sample files in a scratch directory, not in this repo.
- New eval case: scaffold it into an empty scratch folder and run its grader with no agent run first; it must print FAIL, not ERROR, and a known cheat must FAIL too (a set-based check once let a duplicate assertion line hide a deleted test).
- Test a skill end to end with `claude -p "/<skill> <args>" --allowedTools ...` in a scratch repo; the copied `.claude/settings.json` allow rules are ignored in an untrusted folder.

## Conventions

- Skill frontmatter: `name`, a `description` that says what it does and when to use it (trigger words), `argument-hint`, `allowed-tools` (as narrow as the skill allows).
- Skill bodies are short and imperative: `## Steps` (numbered), then tables or `## Rules`. Every line must change the agent's behaviour; cut the rest.
- Questions to the user go through one `AskUserQuestion` per round, recommended option first.
- Skills end with a one-line reply. Flow skills end with `Next: /potato specs/NNN-slug`; the router works out the step.
- Helper scripts: Python 3 standard library only, one file, usage in the module docstring, called as `python3 ${CLAUDE_SKILL_DIR}/scripts/<tool>.py`.
- Workflows are the one exception: plain JavaScript in `.claude/workflows/*.js`, no npm dependencies. Keep logic that reads files in a Python helper; the workflow only loops and calls agents.
- Text style: plain English, short sentences, no em dashes, no buzzwords (potato-language checks this).
- New or renamed skill: update README.md (flow skills in the "Spec-driven flow" table in run order, others under "Helpers").
- Commits: Conventional Commits (`feat(skills): ...`), imperative, no AI attribution. Use `/potato-commit`.

## Boundaries

- Always: keep skills tool-agnostic where possible; the files they write are plain Markdown that any agent can read.
- Ask first: changing the spec or plan format, since `spectool.py check` and every flow skill depend on it.
- Never: commit or push unless asked; commit to `main` unless explicitly told to (`.claude/hooks/guard-main.py` asks for confirmation); add third-party dependencies to helper scripts.
