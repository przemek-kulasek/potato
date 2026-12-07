# Plan: Plugin packaging

Status: Done · Spec: spec.md (approved 2026-12-06) · Created: 2026-12-06 · Approved: 2026-12-06 · Done: 2026-12-06

## Context

What exists today (all paths relative to the repo root `/home/cash/Projects/potato`):

- `.claude/skills/<name>/`: 17 skills (`potato`, `potato-architect`, `potato-board`, `potato-commit`, `potato-context`, `potato-evaluate`, `potato-fix`, `potato-format-md`, `potato-idea`, `potato-implement`, `potato-language`, `potato-plan`, `potato-research`, `potato-review`, `potato-ship`, `potato-spec`, `potato-tidy`). Each has `SKILL.md`, optional `template.md`, optional `scripts/*.py`. The single source for skills.
- Skills reach helpers with `${CLAUDE_SKILL_DIR}/scripts/x.py` and `${CLAUDE_SKILL_DIR}/../potato-spec/scripts/spectool.py`. `${CLAUDE_SKILL_DIR}` is substituted inside a plugin too, so these paths work as long as the sibling folder names are rewritten with the skill names.
- `.claude/skills/potato-board/scripts/board.py` and `.claude/skills/potato-tidy/scripts/tidytool.py` do `sys.path.insert(0, os.path.join(HERE, "..", "..", "potato-spec", "scripts"))` then `import spectool`.
- `.claude/workflows/potato-flow.js`: `meta.name` is `potato-flow`; it runs `python3 .claude/skills/potato-spec/scripts/spectool.py state|build` (lines 13-14) through agents and starts steps with `Use the Skill tool to run the skill "potato-${step}"` (lines 69, 118, 198 use `potato-...`).
- `.claude/hooks/guard-main.py` (PreToolUse on Bash) and `.claude/hooks/potato-banner.py` (SessionStart), wired in `.claude/settings.json` with `$CLAUDE_PROJECT_DIR/.claude/hooks/...`.
- `.claude/output-styles/potato.md`, `.claude/rules/*.md` (16 rule files), `.claude/agents/` (empty, so there are no agents to ship).
- `specs/settings.md` is created by `spectool.py level N` (`write_level` in `.claude/skills/potato-spec/scripts/spectool.py`); `Level: 2` is the default when the file is missing. Format: `# potato settings`, blank line, `Level: N`.
- No `.claude-plugin/`, no `plugin/`, no `scripts/` at the repo root yet. `.gitignore` has `__pycache__/`.
- Facts checked on Claude Code 2.1.337 in a scratch plugin: `skills/potato/SKILL.md` in a plugin named `potato` runs as `/potato` (and `/potato:potato`); `skills/spec/SKILL.md` runs as `/potato:spec`. Plugin `workflows/` scripts are namespaced by plugin name (`meta.name: flow` runs as `/potato:flow`). `bin/` files in a plugin are on the Bash tool's PATH. `${CLAUDE_PLUGIN_ROOT}` resolves in hook commands and skill bodies, not in Bash commands. `claude plugin eval` reads `evals/<case>/prompt.md` plus `graders/*.md` from the plugin root.

Build and test commands (CLAUDE.md): `python3 -m py_compile .claude/skills/*/scripts/*.py`, `node --check .claude/workflows/*.js`, `python3 .claude/skills/potato-spec/scripts/spectool.py check specs/NNN-slug/spec.md`. Scripts are tested in a scratch directory, not in this repo.

## Approach

The repo copy in `.claude/` stays the one source. A new generator, `scripts/build_plugin.py`, builds the plugin folder `plugin/` from it and writes the result into git. A `--check` mode rebuilds in memory and fails when `plugin/` differs, so the two cannot drift (R12, SC5). Alternatives rejected: symlinks (the plugin skill `name` and the sibling paths need different text, so a plain link cannot work) and a hand-kept second copy (drifts).

The generator:

1. Copies each `.claude/skills/potato-X/` to `plugin/skills/X/` (router `potato` stays `potato`), rewriting text files (`.md`, `.py`, `.js`): a path use of a skill folder (`../potato-spec`, `"potato-spec"` in a path join) becomes the short name, every other `potato-X` that names a skill or the workflow `flow` becomes `potato:X` (so `/potato-spec` becomes `/potato:spec` and `Skill "potato-${step}"` becomes `"potato:${step}"`), and `name: potato-X` in frontmatter becomes `name: X`.
2. Copies `.claude/rules/` to `plugin/rules/`, `.claude/output-styles/` to `plugin/output-styles/`, `.claude/hooks/*.py` to `plugin/hooks/`, and `.claude/workflows/potato-flow.js` to `plugin/workflows/flow.js` with `meta.name: 'flow'` and the two `python3 .claude/skills/potato-spec/scripts/spectool.py` commands replaced by `potato-spectool`.
3. Copies the hand-written static files from `packaging/` (`plugin.json`, `hooks.json`, `bin/potato-spectool`, `evals/`) into `plugin/`.

Workflow agents run plain Bash, where `${CLAUDE_PLUGIN_ROOT}` is not set. So the workflow calls `potato-spectool`, a small shell wrapper in the plugin's `bin/` (on PATH) that runs `skills/spec/scripts/spectool.py` relative to its own location and prints `potato: missing <path>` and exits 2 when the file is not there (the spec's "script path cannot be resolved" edge case). Skills use `${CLAUDE_SKILL_DIR}`, which already points into the plugin. Python helpers stay standard library only.

The setup step is a normal skill, `potato-setup` (plugin name `/potato:setup`), with a script `setuptool.py` that finds the rule files at `<skill dir>/../../rules` (that path is `.claude/rules` in the repo and `plugin/rules` in the plugin) and copies them to the project's `.claude/rules/`, plus a default `specs/settings.md`. It never overwrites and lists copied and skipped files. The repo gets `/potato-setup` too, which keeps one source.

Layout after the change: `.claude-plugin/marketplace.json` (repo root, one plugin, source `./plugin`), `plugin/` (generated plus static), `packaging/` (static inputs), `scripts/build_plugin.py`. The marketplace is the repo, so install is `claude plugin marketplace add <repo>` then `claude plugin install potato@potato`. The output style cannot be activated by a plugin (`outputStyle` is a settings key), so the README tells users to run `/config` or set `"outputStyle": "potato:potato"`. No agents exist, so `plugin/agents/` is not created (logged below).

## Steps

- [x] **S1**: Add the setup skill. Create `.claude/skills/potato-setup/SKILL.md` (frontmatter: `name: potato-setup`, `description` with trigger words "set up potato, install rules, init project", `argument-hint: [--dry-run]`, `allowed-tools: Bash(python3 *)`; steps: run `python3 ${CLAUDE_SKILL_DIR}/scripts/setuptool.py` from the project root, show its copied and skipped lists, end with `Next: /potato`). Create `.claude/skills/potato-setup/scripts/setuptool.py` (stdlib only, usage in docstring): finds the rules folder at `HERE/../../../rules`, copies each `*.md` to `./.claude/rules/` only when the target is missing, creates `./specs/` if needed and writes `./specs/settings.md` (`# potato settings`, blank line, `Level: 2`) only when missing, prints one `copied: <path>` or `skipped: <path> (exists)` line per file and a final `N copied, M skipped` line, supports `--dry-run`, exits 2 with `potato: rules folder not found: <path>` when the rules folder is missing · covers R6, R7, R8 · check: `python3 -m py_compile .claude/skills/potato-setup/scripts/setuptool.py`, then in a scratch dir `S=$(mktemp -d) && cd $S && python3 <repo>/.claude/skills/potato-setup/scripts/setuptool.py` prints 17 `copied:` lines (16 rules plus settings), a second run prints 17 `skipped:` lines and `0 copied`, and after editing one rule file the edit survives a third run
- [x] **S2**: Add the static packaging inputs. `packaging/plugin.json` (`name: potato`, `version: 0.1.0`, description, `author`, `license`, `keywords`; no component paths, defaults are used). `packaging/hooks.json` (the `hooks` wrapper with `SessionStart` matcher `startup` running `python3 "${CLAUDE_PLUGIN_ROOT}/hooks/potato-banner.py"` timeout 5, and `PreToolUse` matcher `Bash` running `python3 "${CLAUDE_PLUGIN_ROOT}/hooks/guard-main.py"` timeout 10). `packaging/bin/potato-spectool` (executable `#!/bin/sh` wrapper: resolves its own directory, checks `../skills/spec/scripts/spectool.py` exists else prints `potato: missing <path>` to stderr and exits 2, else `exec python3 <path> "$@"`). `packaging/evals/setup-lists-files/prompt.md` plus `graders/skill-fired.md` (a `tool_used` grader on `Skill` with `input_match` for `potato:setup`) as the one smoke case so `claude plugin eval` has something to run (real eval content is feature 013). `.claude-plugin/marketplace.json` at the repo root: `name: potato`, `owner`, one plugin entry `name: potato`, `source: ./plugin`, description · covers R1, R4, R10 · check: `python3 -c "import json;[json.load(open(p)) for p in ('packaging/plugin.json','packaging/hooks.json','.claude-plugin/marketplace.json')]"` exits 0 and `sh -n packaging/bin/potato-spectool` exits 0
- [x] **S3**: Write `scripts/build_plugin.py` (stdlib only, usage in the docstring: `build_plugin.py [--check]`, run from anywhere, root found from the script location). It deletes and rebuilds `plugin/` from the steps in Approach (skip `__pycache__`, keep file modes, `bin/potato-spectool` stays executable). Name rewriting uses one function over the skill names list (the 17 existing skills plus `setup`, plus `flow`), longest name first so `potato-format-md` wins over `potato-fix`: path contexts (`../potato-X`, `"potato-X"` as a `os.path.join` argument) become `X`; any other `potato-X` not followed by `.js`, `.py`, `.md` or a word character becomes `potato:X`; the `name:` line in each `SKILL.md` frontmatter becomes the short name (the router keeps `potato`). `--check` builds into a temp dir, compares file names and bytes with `plugin/`, prints each difference and exits 1, else prints `plugin/ is up to date` and exits 0 · covers R2, R3, R5, R12 · check: `python3 -m py_compile scripts/build_plugin.py`, then `python3 scripts/build_plugin.py && python3 scripts/build_plugin.py --check` exits 0; after appending a line to `plugin/skills/spec/SKILL.md`, `--check` exits 1 naming that file (then rebuild)
- [x] **S4**: Generate and validate the plugin. Run `python3 scripts/build_plugin.py`; commit nothing. Check by inspection that `plugin/skills/` holds `potato`, `architect`, `board`, `commit`, `context`, `evaluate`, `fix`, `format-md`, `idea`, `implement`, `language`, `plan`, `research`, `review`, `setup`, `ship`, `spec`, `tidy`; that `grep -rn "potato-\(spec\|plan\|flow\|fix\|review\|ship\|idea\|architect\|board\|tidy\|setup\|research\|implement\|evaluate\|context\|commit\|language\|format-md\)" plugin/skills plugin/workflows plugin/hooks` prints nothing except file names such as `potato-banner.py` that are not skill names; that `plugin/skills/board/scripts/board.py` joins `"..", "..", "spec", "scripts"`; and that `plugin/workflows/flow.js` has `name: 'flow'`, calls `potato-spectool state`, and says `Skill tool to run the skill "potato:${step}"`. Fix the generator when any of this is wrong · covers R2, R3, R4, R5, R9 · check: `claude plugin validate plugin` reports `Validation passed` with 0 errors, `claude plugin validate .` (the marketplace) reports 0 errors, `python3 -m py_compile plugin/skills/*/scripts/*.py plugin/hooks/*.py` and `node --check plugin/workflows/flow.js` exit 0
- [x] **S5**: Smoke test the install in a clean scratch project (`S=$(mktemp -d); cd $S; git init -q`). Run `claude plugin marketplace add /home/cash/Projects/potato` then `claude plugin install potato@potato --scope project` (exactly these 2 commands). Then run `claude -p "/potato:spec" --allowedTools "Skill,Read"` and `claude -p "/potato:setup" --allowedTools "Skill,Bash(python3 *)"` in `$S`, and `claude -p "/potato" --allowedTools "Skill,Bash,Read"`. In `$S` also run `claude -p "Run potato-spectool level and show the output" --allowedTools "Bash"`. Remove the marketplace afterwards with `claude plugin marketplace remove potato`. If `claude plugin install` cannot run non-interactively, use `claude --plugin-dir /home/cash/Projects/potato/plugin -p ...` for the skill runs and record the install result in the Decision log · covers R1, R2, R3, R4, R5, R6, R7, R8 · check: both install commands exit 0, `/potato:spec` starts the spec flow (asks for a feature description), `/potato` starts the router, `$S/.claude/rules/` has 16 files and `$S/specs/settings.md` has `Level: 2`, a second `/potato:setup` reports 0 copied, and `potato-spectool level` prints `Level: 2 (Balanced)`
- [x] **S6**: Run the plugin evaluation: `claude plugin eval plugin --trust-plugin --ablation none` from a scratch directory. If the first-run or case format needs a fix, adjust `packaging/evals/` and rebuild. The result may pass or fail on model behaviour; what is required is that the command runs the case and prints a result · covers R10 · check: the command prints a scored result for `setup-lists-files` and does not exit with a load error ("no cases found", "case file failed to load")
- [x] **S7**: Document it. In `README.md`, replace the `## Install` section with the two-command install (`claude plugin marketplace add <repo-url-or-path>`, `claude plugin install potato@potato`), the `/potato:setup` step (copies rules and `specs/settings.md`, never overwrites), the short names (`/potato:spec`, `/potato`), the output style note (`"outputStyle": "potato:potato"` in settings), and a "Develop potato" paragraph: repo `.claude/` is the source, run `python3 scripts/build_plugin.py` after changing it, `--check` fails when `plugin/` is stale; keep the old copy-by-hand text as a short alternative for the repo copy. Add `/potato-setup` to the Helpers table. In `.claude/CLAUDE.md` Layout add `plugin/` (generated), `packaging/` and `scripts/build_plugin.py`, and add `python3 scripts/build_plugin.py --check` and `claude plugin validate plugin` to Commands. Use plain English, no em dashes · covers R13 · check: `grep -c "marketplace add" README.md` prints at least 1, `grep -c "potato-setup" README.md` prints at least 1, and `python3 .claude/skills/potato-language/scripts/langtool.py --help` is not needed (read the new text once for em dashes with `grep -n "—" README.md .claude/CLAUDE.md` printing nothing new)
- [x] **S8**: Final regression and drift check for the repo copy · covers R11, R12, SC3, SC5 · check: `python3 -m py_compile .claude/skills/*/scripts/*.py scripts/build_plugin.py`, `node --check .claude/workflows/*.js`, `python3 scripts/build_plugin.py --check` all exit 0; `git status --short .claude` shows only the new `potato-setup` folder and the CLAUDE.md edit (no other skill, hook, workflow or settings file changed); `python3 .claude/skills/potato-spec/scripts/spectool.py level` still prints `Level: 2 (Balanced)` first line

## Validation

Run from `/home/cash/Projects/potato` unless noted.

- `python3 scripts/build_plugin.py --check` → `plugin/ is up to date`, exit 0 (R12, SC5).
- `claude plugin validate plugin` → `Validation passed`, 0 errors (R9, SC2); `claude plugin validate .` → 0 errors (marketplace).
- `python3 -m py_compile .claude/skills/*/scripts/*.py plugin/skills/*/scripts/*.py plugin/hooks/*.py scripts/build_plugin.py && node --check .claude/workflows/*.js plugin/workflows/flow.js` → no output, exit 0 (SC3).
- In a scratch project: `claude plugin marketplace add /home/cash/Projects/potato` then `claude plugin install potato@potato --scope project` → both succeed (R1, SC1); `claude -p "/potato:spec" --allowedTools "Skill,Read"` starts the spec skill and `claude -p "/potato" --allowedTools "Skill,Bash,Read"` starts the router (R2, R3, SC1).
- In the scratch project: `python3 /home/cash/Projects/potato/plugin/skills/setup/scripts/setuptool.py` → 17 `copied:` lines, `17 copied, 0 skipped`; run again → 17 `skipped:` lines, `0 copied, 17 skipped` and `find .claude specs -type f | xargs sha256sum` is identical before and after the second run (R6, R7, R8, SC4).
- Edit `$S/.claude/rules/python.md`, rerun setup → the edit is still there and the file shows as `skipped:` (R7).
- `rm -rf $S/specs && python3 .../setuptool.py` → `specs/settings.md` is created (edge case: no `specs/` folder).
- `mv plugin/skills/spec/scripts/spectool.py /tmp/x; PATH=$PWD/plugin/bin:$PATH potato-spectool level; echo $?` → `potato: missing ...spectool.py` and exit 2; move the file back by rebuilding (edge case: unresolved script path).
- `claude plugin eval plugin --trust-plugin --ablation none` → runs the `setup-lists-files` case and prints a result (R10, SC4 of feature 013 is out of scope).
- `/potato-spec` in this repo (repo copy) still resolves and `git status --short .claude` shows only the added `potato-setup` skill and CLAUDE.md edit (R11, US5).

## Progress

- 2026-12-06 11:38 S1: done, py_compile passed; scratch run printed 17 copied, second run 17 skipped and `0 copied, 17 skipped`, an edited rule survived a third run
- 2026-12-06 11:38 S2: done, JSON load of plugin.json, hooks.json and marketplace.json passed, `sh -n` on bin/potato-spectool passed
- 2026-12-06 11:38 S3: done, py_compile passed, build then `--check` exit 0; after appending to plugin/skills/spec/SKILL.md `--check` exit 1 naming that file, rebuilt
- 2026-12-06 11:38 S4: done, `claude plugin validate plugin` and `claude plugin validate .` passed with 0 errors, py_compile and `node --check plugin/workflows/flow.js` passed; 18 skills under plugin/skills, board.py and tidytool.py join `"..", "..", "spec", "scripts"`, flow.js has `name: 'flow'`, `potato-spectool state` and `skill "potato:${step}"`
- 2026-12-06 11:38 S5: done, marketplace add and install both exit 0 in a clean scratch repo; `/potato:spec` asked for a feature, `/potato` started the router, `/potato:setup` copied 16 rules and settings (Level: 2), second run 0 copied, `potato-spectool level` printed `Level: 2 (Balanced)`; plugin uninstalled and marketplace removed
- 2026-12-06 11:38 S6: done, `claude plugin eval` ran `setup-lists-files` and printed a score (1.00 after the dry-run fix, see Surprises)
- 2026-12-06 11:38 S7: done, README has `marketplace add` (1) and `potato-setup` (1), no new em dashes in README.md or .claude/CLAUDE.md
- 2026-12-06 11:38 S8: done, py_compile, node --check and `build_plugin.py --check` passed; `git status --short .claude` shows only potato-setup/ and CLAUDE.md; `spectool.py level` prints `Level: 2 (Balanced)`

## Decision log

- Single source: `.claude/skills/` stays the source and `plugin/` is generated and committed, with `scripts/build_plugin.py --check` as the drift test (reason: plugin skill names and sibling paths differ from the repo copy, so symlinks cannot work, and a hand-kept copy drifts; the spec asked for link or generate) · decided by agent at level 3 · 2026-12-06
- SC5 is read as "every plugin file equals the generator output for its source file"; the only differences between copies are the name rewrites the generator applies · decided by agent at level 3 · 2026-12-06
- Marketplace is the repo itself with the plugin in `plugin/` (reason: plugin root must not contain the repo's `specs/` and dev files, and the repo needs `.claude/` for development) · decided by agent at level 3 · 2026-12-06
- `bin/potato-spectool` wrapper for the workflow's `spectool.py` calls (reason: workflow agents run plain Bash where `${CLAUDE_PLUGIN_ROOT}` is not set, and `bin/` is on PATH; skills keep using `${CLAUDE_SKILL_DIR}`) · decided by agent at level 3 · 2026-12-06
- No `plugin/agents/` (reason: `.claude/agents/` is empty; R4 says provide what the repo copy provides) · decided by agent at level 3 · 2026-12-06
- Hand-written plugin parts live in `packaging/` and the generator copies them, so `plugin/` can be rebuilt from scratch every time · decided by agent at level 3 · 2026-12-06
- The setup skill is shared source (`potato-setup` in the repo, `setup` in the plugin) and reads rules from `<skill dir>/../../rules` in both places (reason: one script, no path switch) · decided by agent at level 3 · 2026-12-06
- The plugin cannot set the output style or the `spectool.py`/`tidytool.py` allow rules; the README tells users how to enable the style and skills ask for permission as they do today · decided by agent at level 3 · 2026-12-06
- Eval content is one smoke case only; real eval cases belong to feature 013 (spec: out of scope) · decided by agent at level 3 · 2026-12-06
- Plan approved by agent at level 3 · 2026-12-06
- The name rewrite also covers dynamic forms (`potato-{step}`, `potato-${step}`, `potato-<skill>`), which become `potato:`, so spectool's `Next: /potato:spec` lines and the router's `/potato:<skill>` match plugin names (reason: spectool.py builds next-step commands from `f"/potato-{step}"`) · decided by agent at level 3 · 2026-12-06
- The rewrite runs on rules, output styles and hooks too, so the banner shows `/potato:context` (reason: the plugin user has only the `potato:` names) · decided by agent at level 3 · 2026-12-06
- The generator stops with an error when a workflow edit (`name: 'potato-flow'`, the spectool command) is not found, so a source change cannot slip through unrewritten · decided by agent at level 3 · 2026-12-06
- The marketplace got a top-level `description` and the plugin `homepage`/`repository` (reason: `claude plugin validate .` warned without it) · decided by agent at level 3 · 2026-12-06
- README install uses `przemek-kulasek/potato` (the GitHub remote) as the marketplace source and notes that a local clone path works too · decided by agent at level 3 · 2026-12-06

## Surprises

- `claude plugin eval` denies Bash unless the operator passes `--allow-tools Bash` (`Bash(python3 *)` and `Bash(python3:*)` did not grant it), and its sandbox makes `.claude/` read-only (`OSError: [Errno 30] Read-only file system: '.claude/rules'`). The smoke case now asks for `--dry-run`, and README shows `--allow-tools Bash`.
- `claude plugin eval` writes results to `<plugin>/evals/results/` by default, which would make `build_plugin.py --check` fail; run it with `--output-dir` outside `plugin/`.
- `claude plugin validate plugin` warns that claude.ai refuses plugins with files in `bin/` and that there is no icon. Both are warnings only; publishing to a public marketplace is out of scope.
- The plugin is shown as `potato:potato` too in `validate`; `/potato` also works, as checked in the S5 smoke run.

## Outcome

Delivered: potato is a Claude Code plugin in `plugin/`, generated from `.claude/` by `scripts/build_plugin.py` (with `--check` as the drift test), plus hand-written parts in `packaging/`, a repo marketplace in `.claude-plugin/marketplace.json`, a new `potato-setup` skill (`/potato:setup`) that copies rules and `specs/settings.md` without overwriting, a `potato-spectool` wrapper in `plugin/bin/` for the workflow, one eval smoke case, and README and CLAUDE.md docs.

| Requirement | Evidence | Result |
|---|---|---|
| R1 | scratch repo: `claude plugin marketplace add /home/cash/Projects/potato`, `claude plugin install potato@potato --scope project` both exit 0 | Pass |
| R2 | `claude plugin validate plugin` lists `potato:spec` ... `potato:setup`; `claude -p "/potato:spec"` asked for a feature description | Pass |
| R3 | `claude -p "/potato"` in the scratch repo ran the router (level 2, asked what to build) | Pass |
| R4 | validate lists 2 hooks, 18 skills, output style `potato:potato`, workflow `potato:flow`; no agents exist in `.claude/agents/` | Pass |
| R5 | plugin skills use `${CLAUDE_SKILL_DIR}/../spec/...`; board.py and tidytool.py join `"spec"`; flow.js calls `potato-spectool`; `potato-spectool level` worked from the scratch repo; with spectool.py moved away it printed `potato: missing .../spectool.py` and exit 2 | Pass |
| R6 | setuptool.py in scratch: 16 rules and `specs/settings.md` (Level: 2) copied; with `specs/` deleted it recreated `specs/settings.md` | Pass |
| R7 | second run: 17 `skipped: ... (exists)`; an edited `python.md` kept its edit | Pass |
| R8 | each run prints `copied:`/`skipped:` lines and `N copied, M skipped` | Pass |
| R9 | `claude plugin validate plugin`: `Validation passed with warnings`, 0 errors | Pass |
| R10 | `claude plugin eval plugin --trust-plugin --ablation none --runs 1 --allow-tools Bash`: `setup-lists-files score 1.00` | Pass |
| R11 | `git status --short .claude`: only `potato-setup/` added and CLAUDE.md edited; `spectool.py level` unchanged | Pass |
| R12 | `python3 scripts/build_plugin.py --check`: `plugin/ is up to date`; a hand edit makes it exit 1 | Pass |
| R13 | README `## Install`: two commands, `/potato:setup`, short names, output style, Develop potato; `/potato-setup` in Helpers | Pass |
| SC1 | 2 install commands, then `/potato:spec` ran | Pass |
| SC2 | validate: 0 errors (plugin and marketplace) | Pass |
| SC3 | `py_compile` on all scripts and `node --check` on both workflows exit 0 | Pass |
| SC4 | sha256 of `.claude` and `specs` files identical before and after the second setup run | Pass |
| SC5 | `build_plugin.py --check` exit 0: every plugin file equals the generator output | Pass |

Left: nothing for this spec. The plugin is not committed yet. Publishing to a public marketplace, an icon and moving `bin/` for claude.ai are out of scope.

## Review

Date: 2026-12-06 · Verdict: Pass
Security check: not needed (no auth, secrets or dependency changes; the setup and build scripts write fixed paths, and the `potato-spectool` wrapper passes `"$@"` quoted to a fixed script)

Rerun in this session: `build_plugin.py --check` printed `plugin/ is up to date` (exit 0); `claude plugin validate plugin` printed `Validation passed with warnings` (icon only) and `claude plugin validate .` `Validation passed`; `py_compile` on all repo and plugin scripts and `node --check` on both workflows exit 0. In a scratch project, setuptool printed `17 copied, 0 skipped`, then `0 copied, 17 skipped` with an edited `python.md` kept, and after `rm -rf specs` `1 copied, 16 skipped` with `Level: 2`. A plugin copy without `spectool.py` made `potato-spectool level` print `potato: missing .../spectool.py` and exit 2; with it, `Level: 2 (Balanced)`. In a clean scratch git repo, `claude plugin marketplace add /home/cash/Projects/potato` and `claude plugin install potato@potato --scope project` both succeeded, `/potato:spec` asked for a feature description and `/potato` ran the router; then uninstalled and removed. `claude plugin eval plugin --trust-plugin --ablation none --runs 1 --allow-tools Bash --output-dir <scratch>` scored `setup-lists-files 1.00`, and `--check` still passed afterwards. `git status --short .claude` shows only `potato-setup/` and CLAUDE.md (R11). No `potato-X` skill names are left in `plugin/` except file names (`potato-banner.py`, `potato-spectool`) and `/tmp/potato-language-changes.json`.

| # | Severity | Where | Req | Finding |
|---|---|---|---|---|
| F1 | low | `scripts/build_plugin.py:51`, `.claude/skills/potato-setup/scripts/setuptool.py:34` | - | `rules/python.md`: "Add type hints to every public function signature." `make_rewriter(names: list)` and `write_text(text: str)` have no return type. |
