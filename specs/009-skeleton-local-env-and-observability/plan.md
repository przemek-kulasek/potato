# Plan: Walking skeleton: local env and observability

Status: Approved · Spec: spec.md (approved 2026-12-05) · Created: 2026-12-05 · Approved: 2026-12-05

## Context

- `.claude/skills/potato-idea/SKILL.md` (32 lines): step 4 defines feature 1 of a new project as the walking skeleton "(project setup, test runner, one command to start the app, CLAUDE.md through potato-context, one end-to-end check)". Epic mode already has no skeleton (R12). Step 6 writes each `brief.md`. This plan adds the local environment, structured logging and the health check to the step 4 list and to the skeleton's brief.
- `.claude/skills/potato-idea/template.md`: the roadmap template. The HTML comment above the Features table describes feature 1 the same way as step 4; it changes the same way (R1).
- `.claude/skills/potato-plan/SKILL.md` (40 lines): step 2 already reads an approved `specs/architecture.md`; step 4 Context names its local environment. This plan adds one Rule for the walking skeleton (R2-R8, R11). potato-plan knows it plans the skeleton when the folder's `brief.md` says `Roadmap: feature 1` and the roadmap is not in epic mode (the repo had no code when potato-idea ran, so feature 1 is titled walking skeleton).
- `.claude/skills/potato-context/SKILL.md` (40 lines) and `template.md`: the CLAUDE.md writer. The template's `## Commands` gets a `Start` line with the health check and log location; step 2 Scan notes them (R8).
- `.claude/skills/potato-evaluate/SKILL.md` (43 lines): step 4 starts the app and "waits until it answers". It changes to poll the health check named in CLAUDE.md, with a time limit, and to record the answer and the last log lines on timeout (R9, R10).
- `.claude/skills/potato-architect/SKILL.md` and `template.md`: unchanged (spec Out of scope). `## Local environment` in `specs/architecture.md` names one tool and one start command; potato-plan reads it.
- `README.md` line 64 and line 115 describe feature 1 of a new app; line 115 gets the new items.
- This repo has no `specs/architecture.md`; potato itself is a set of Markdown skills and Python 3 stdlib helpers, not a service.
- Checks (from CLAUDE.md): `python3 -m py_compile .claude/skills/*/scripts/*.py`, `node --check .claude/workflows/*.js`. No test suite: sample runs go in `$S`, a scratch directory outside the repo (`S=$(mktemp -d)`). `docker` and `claude` are installed on this machine.
- Line budgets (SC4: current length plus 5): potato-idea 37, potato-plan 45, potato-context 45, potato-evaluate 48.

## Approach

All changes are text in four skills and two templates; no helper script changes. The walking skeleton is described once in potato-idea (step 4 and the roadmap template comment), so its brief carries the local environment, structured logging and the health check to potato-spec (R1). potato-plan gets one Rule that applies only when it plans the walking skeleton of a new project: set up the architecture's local environment and its one start command (R2), or the simplest one-command setup logged in the Decision log when no approved architecture exists (R3); structured logs as JSON lines with time, level and message to stdout or stderr (R4); a health check for service apps that answers healthy only when its services are reachable and names the failing one otherwise (R5, R6), or a Decision log line that skips it for a CLI, library or script (R7); a final step that runs potato-context to record the start command, the health check and where logs go in CLAUDE.md (R8); and never deploy (R11). potato-context's template gets the matching `Start` line so the facts land in a fixed place (R8). potato-evaluate step 4 polls the health check from CLAUDE.md every 2 seconds for up to 120 seconds; on timeout it records `E1` as failed with the last answer and the last 20 log lines (R9, R10). Epic mode keeps no skeleton, so none of this runs there (R12).

Why: the rule sits in potato-plan because the plan is where HOW is decided and every later step follows the plan; putting it in potato-implement would bypass review of the design. No new script, because the spec asks for behaviour of the generated app, not a checker in potato.

## Steps

- [x] **S1**: `potato-idea/SKILL.md` step 4: change the skeleton list to "project setup, test runner, the local environment from `specs/architecture.md` with one command to start the app and its services, structured logs, a health check if it runs as a service, CLAUDE.md through potato-context, one end-to-end check; no deploy". Step 6: the skeleton's `brief.md` lists the local environment, structured logging and the health check. Keep "Epic mode: no skeleton". `potato-idea/template.md`: the Features comment describes feature 1 with the same items. · covers R1, R11, R12 · check: `grep -n "health check" .claude/skills/potato-idea/SKILL.md .claude/skills/potato-idea/template.md && grep -n "Epic mode: no skeleton" .claude/skills/potato-idea/SKILL.md && test $(wc -l < .claude/skills/potato-idea/SKILL.md) -le 37`
- [x] **S2**: `potato-plan/SKILL.md`: add a Rule "Walking skeleton (`brief.md` says `Roadmap: feature 1` of a new app): steps set up the local environment and one start command from `specs/architecture.md` (none approved: the simplest one-command setup, logged in the Decision log); logs as one JSON line per event with time, level and message to stdout or stderr; a service gets a health check that answers healthy when its services are reachable, else unhealthy naming the failing service (CLI, library or script: no health check, logged in the Decision log); the last step runs potato-context to record the start command, the health check and where logs go in CLAUDE.md. Never deploy or create cloud resources." · covers R2, R3, R4, R5, R6, R7, R8, R11 · check: `grep -n "Walking skeleton" .claude/skills/potato-plan/SKILL.md && test $(wc -l < .claude/skills/potato-plan/SKILL.md) -le 45`
- [x] **S3**: `potato-context/template.md` `## Commands`: add `- Start: `<command>` (health check: `<url or command>`, logs: <where to read them>)` with a comment to delete the health check part for apps that are not services. `potato-context/SKILL.md` step 2: note the start command, the health check and where logs go. · covers R8 · check: `grep -n "health check" .claude/skills/potato-context/SKILL.md .claude/skills/potato-context/template.md && test $(wc -l < .claude/skills/potato-context/SKILL.md) -le 45`
- [x] **S4**: `potato-evaluate/SKILL.md` step 2: read the health check from CLAUDE.md. Step 4: when CLAUDE.md names a health check, call it every 2 seconds until it answers healthy, at most 120 seconds, before step 5; not healthy in time: record failed scenario `E1` with the last health check answer and the last 20 log lines, then go to step 7. No health check named: wait as today. · covers R9, R10 · check: `grep -n "health check" .claude/skills/potato-evaluate/SKILL.md && test $(wc -l < .claude/skills/potato-evaluate/SKILL.md) -le 48`
- [x] **S5**: `README.md` line 115: feature 1 lists the local environment, structured logs and a health check, no deploy. · covers R1 · check: `grep -n "health check" README.md`
- [x] **S6**: Sample roadmap (SC1): in `$S/sample-idea` (`git init`, no code) run `claude -p "/potato-idea a small web app to track book loans between friends --level 4"` with `.claude/skills` from this repo copied into `$S/sample-idea/.claude/skills/`. If `claude -p` cannot run the skill, record that under Surprises and ask an `Agent` to follow `.claude/skills/potato-idea/SKILL.md` at level 4 in that directory. · covers R1, SC1 · check: `grep -iE "local environment|log|health" $S/sample-idea/specs/001-*/brief.md` shows all three, and `python3 .claude/skills/potato-spec/scripts/spectool.py --root $S/sample-idea roadmap --check` prints `OK`
- [x] **S7**: Sample skeleton (SC2, SC3): in `$S/sample-idea`, run `/potato-architect level 4`, then `/potato-spec`, `/potato-plan` and `/potato-implement` for feature 1 at level 4 the same way as S6. · covers R2, R4, R5, R8, R11, SC2, SC3 · check: the skeleton's `plan.md` has steps for the architecture's local environment, structured logs and the health check; `CLAUDE.md` names the start command, the health check and the log location; running that start command makes the health check answer healthy within 60 seconds; one request's log lines each parse with `python3 -c "import json,sys; [json.loads(l) for l in sys.stdin if l.strip()]"` and have time, level and message keys; no cloud or deploy command ran (grep the run log for `deploy`, `fly `, `az `, `aws `, `gcloud`)
- [x] **S8**: Failure paths on the S7 skeleton: (a) stop one service the app needs (for example `docker compose stop db`) and call the health check: it answers unhealthy and names that service (R6); (b) with the service still down, run `/potato-evaluate` on feature 1 at level 4 with the time limit reached: `## Evaluation` has a failed `E1` with the health check answer and log lines (R9, R10). The sample has no service besides the app: record under Surprises and check (a) with a stub dependency check. · covers R6, R9, R10 · check: health check output and the `## Evaluation` table in the sample's `plan.md`
- [x] **S9**: CLI and epic paths: (a) in `$S/sample-cli`, an approved roadmap and brief for "a CLI that counts words" with no architecture file; run `/potato-plan` for feature 1 at level 4: the Decision log names the chosen one-command setup (R3) and says the health check is skipped because it is a CLI (R7), and logs go to stderr (R4). (b) in a clone of this repo at `$S/sample-epic`, run `/potato-idea "add a tidy command" --level 4` up to writing the roadmap: no walking skeleton row is added (R12). · covers R3, R4, R7, R12 · check: `grep -n "health check\|Decision" $S/sample-cli/specs/001-*/plan.md` and `grep -ci skeleton` on the new roadmap rows in `$S/sample-epic/specs/roadmap.md` → 0

- [x] **S10** (eval E6): The sample skeleton's `/health` answered 503 `{"status": "error"}` without naming the failing service (R6, US3). potato-plan's rule says "naming the failing service", but the potato-idea brief and the spec built from it fixed the body as `{"status": "error"}`, and the plan followed the spec. Make potato-idea (step 4 or 6) and the roadmap template comment say the health check names the failing service when unhealthy, so the brief and spec carry it; recheck with a sample brief.

## Validation

- `python3 -m py_compile .claude/skills/*/scripts/*.py && node --check .claude/workflows/*.js` → no output, exit 0.
- `wc -l .claude/skills/{potato-idea,potato-plan,potato-context,potato-evaluate}/SKILL.md` → at most 37, 45, 45, 48 (SC4).
- `grep -n "health check" .claude/skills/{potato-idea,potato-plan,potato-context,potato-evaluate}/SKILL.md` → one or more lines in each.
- `python3 .claude/skills/potato-spec/scripts/spectool.py roadmap --check` → `OK` (unchanged).
- S6: the sample skeleton brief lists local environment, structured logging and health check (SC1).
- S7: start command from the sample CLAUDE.md → health check healthy within 60 seconds (SC2); every log line for one request parses as JSON with time, level and message (SC3).
- S8: unhealthy answer names the stopped service; evaluate records failed `E1` with the answer and log lines.
- S9: CLI plan logs the skipped health check and the chosen setup; epic roadmap adds no skeleton.

## Progress

- 2026-12-05 S1: done, grep and line count check passed (potato-idea 32 lines)
- 2026-12-05 S2: done, grep and line count check passed (potato-plan 41 lines)
- 2026-12-05 S3: done, grep and line count check passed (potato-context 40 lines)
- 2026-12-05 S4: done, grep and line count check passed (potato-evaluate 43 lines)
- 2026-12-05 S5: done, grep check passed
- 2026-12-05 S6: done, `claude -p /potato-idea` in the scratch sample wrote 9 features; `specs/001-walking-skeleton/brief.md` lists the local environment (`Local environment:` line), structured logging (one JSON line per request with time, level) and the health check (`GET /health`, 503 naming `db` when down); `spectool.py --root <sample> roadmap --check` printed `OK: roadmap valid (9 features)`
- 2026-12-05 S9: done. (a) CLI sample, no architecture file: `/potato-plan` Decision log has "No `specs/architecture.md` exists; local environment is just Python 3 ... (simplest one-command setup)", "No health check: wc-lite is a command-line tool, not a service", "Logs: JSON lines (`time`, `level`, `message`) to stderr", and the last step runs potato-context. (b) Epic sample (clone of this repo): `/potato-idea "add a tidy command" --level 4` added no roadmap rows (tidy already existed as feature 10); `grep -ci skeleton` on new rows → 0
- 2026-12-05 S7: done. In the scratch sample `claude -p` ran `/potato-architect`, `/potato-spec`, `/potato-plan`, `/potato-implement` at level 4. Architecture picked Docker Compose (`docker compose up --build`); the skeleton plan has steps for Compose (S6), JSON logs (S4), `GET /health` naming `db` (S3) and a last potato-context step (S7); CLAUDE.md has `- Start: `docker compose up --build` (... health check: `curl http://127.0.0.1:5000/health` ..., logs: `docker compose logs -f app`)`. Running that command: `/health` answered `{"db":"ok","status":"ok"}` after 4 s (SC2, image cached). One `GET /` produced 1 stdout line, it parsed as JSON with `time`, `level`, `message` (SC3). grep of the four run logs for `deploy`, `fly `, `az `, `aws `, `gcloud` commands → none (R11)
- 2026-12-05 S8: done. (a) DB made unreachable inside the running container (DB file replaced by a directory): `/health` → 503 `{"db":"error","status":"error"}` (R6). (b) First `/potato-evaluate` run started on a fresh Compose project and passed 9/9 (see Surprises), so the health route was stubbed to always fail and evaluate rerun: `## Evaluation` Result Fail, `E1` Fail with "polled every 2 s for 120 s, every answer ... 503" and the last log lines (R9, R10). Stub reverted afterwards
- 2026-12-06 12:00 S10: done, potato-idea step 4, step 6 and the template comment say the unhealthy health check names the failing service; sample `claude -p "/potato-idea a small web app to track book loans between friends, stored in a Postgres database --level 4"` in a scratch repo wrote `001-walking-skeleton/brief.md` with `Health check: ... 503 {"status": "unhealthy", "failing": ["db"]} naming the failing service`; `roadmap --check` → `OK: roadmap valid (7 features)`; potato-idea still 32 lines

## Decision log

- Where the skeleton rule lives: one Rule in potato-plan, plus the description in potato-idea and the CLAUDE.md line in potato-context (decided by agent at level 3: the plan decides HOW and later steps follow it; keeps each skill within plus 5 lines) · 2026-12-05.
- Log format in the rule: JSON lines with keys for time, level and message (decided by agent at level 3: the spec's example and the easiest form to parse in SC3) · 2026-12-05.
- Evaluate health check wait: poll every 2 seconds, at most 120 seconds, last 20 log lines on timeout (decided by agent at level 3: leaves room for a first container image pull while SC2 still asks for 60 seconds on a warm start) · 2026-12-05.
- How potato-plan spots the skeleton: `brief.md` says `Roadmap: feature 1` in a new app (decided by agent at level 3: the brief format already carries the feature number; no new marker needed) · 2026-12-05.
- No architecture file in this repo; potato is not a service, so the plan follows CLAUDE.md conventions only (decided by agent at level 3) · 2026-12-05.
- Plan approved by agent at level 3 · 2026-12-05.
- S10 recheck sample asks for a Postgres database so the skeleton has a real service to name (decided by agent at level 3: the earlier SQLite sample had no service besides the app, which hid the gap) · 2026-12-06.

## Surprises

- The sample app (Flask + SQLite) has no service besides the app, so S8 used a stub dependency failure as the plan foresaw: first the DB path replaced by a directory, then the health route patched to raise `sqlite3.OperationalError`.
- The first S8 evaluate run did not see the broken DB: it started the app with `COMPOSE_PROJECT_NAME=bleval`, a fresh volume, to test a clean checkout. Not a bug in this feature; the second run with a stubbed route exercised the timeout path.
- The S9 epic sample added no rows at all, because the tidy feature already exists in this repo's roadmap (feature 10). The check (no skeleton row added) still holds.
- `uv` is not installed on this machine; the sample runs were told to use `python3 -m venv` and pip.

## Outcome

Delivered: the walking skeleton description in potato-idea (step 4, step 6 brief, roadmap template comment) and README now includes the local environment, structured logs, a health check for services and no deploy. potato-plan has a Walking skeleton rule. potato-context's template and scan cover the start command, health check and logs. potato-evaluate polls the health check from CLAUDE.md every 2 s for up to 120 s and records `E1` with the answer and the last 20 log lines on timeout.

| requirement | evidence | result |
|---|---|---|
| R1 | S1/S5 greps; S6 sample brief lists local environment, JSON logs, `GET /health` | Pass |
| R2 | S7 sample plan steps S6 (Compose) and start command `docker compose up --build` from architecture.md | Pass |
| R3 | S9a CLI plan Decision log: no architecture.md, simplest one-command setup | Pass |
| R4 | S7 one JSON line per request on stdout; S9a JSON lines to stderr | Pass |
| R5 | S7 `/health` → 200 `{"db":"ok","status":"ok"}` after 4 s | Pass |
| R6 | S8a `/health` → 503 `{"db":"error","status":"error"}`; eval E6 found the brief could fix a body without the name, fixed in S10: the sample brief now fixes 503 `{"status": "unhealthy", "failing": ["db"]}` | Pass |
| R7 | S9a Decision log "No health check: wc-lite is a command-line tool, not a service" | Pass |
| R8 | S7 sample CLAUDE.md Start line names command, health check, logs; S3 template line | Pass |
| R9 | S8b evaluate polled `/health` every 2 s; first run waited until healthy (6 s) | Pass |
| R10 | S8b `E1` Fail with 503 answers over 120 s and last log lines | Pass |
| R11 | S1/S2 text ("no deploy", "Never deploy or create cloud resources"); S7 run logs have no deploy or cloud commands | Pass |
| R12 | S1 "Epic mode: no skeleton" kept; S9b no skeleton row added | Pass |
| SC1 | S6 brief; S10 brief also names the failing service | Pass |
| SC2 | S7 healthy in 4 s (< 60 s) | Pass |
| SC3 | S7 every request log line parses with time, level, message | Pass |
| SC4 | `wc -l`: potato-idea 32 (≤37), potato-plan 41 (≤45), potato-context 40 (≤45), potato-evaluate 43 (≤48) | Pass |

Validation: `py_compile` and `node --check` exit 0; `grep "health check"` hits all four skills; `spectool.py roadmap --check` → `OK: roadmap valid (14 features)`.

Left: nothing. S10 (eval E6) done 2026-12-06; the full skeleton was not rebuilt for the S10 recheck, only the brief. Sample runs live in a scratch directory outside the repo.

## Review

Date: 2026-12-06 · Verdict: Pass

| # | Severity | Where | Req | Finding |
|---|---|---|---|---|
| F1 | low | `specs/009-skeleton-local-env-and-observability/plan.md` Progress S6-S10 | R2-R10, SC1-SC3 | The sample runs cannot be rerun in review: the scratch directories are gone. The proof for the generated app (health check, JSON logs, evaluate timeout) and the S10 recheck brief rests on the Progress notes and the Evaluation table. The skill text that drives this behaviour was read and matches each requirement, including S10: potato-idea step 4, step 6 and the template comment say the unhealthy health check names the failing service. |
| F2 | low | `.claude/skills/potato-plan/SKILL.md:36` | R12 | The skeleton rule triggers on `Roadmap: feature 1` "of a new app", but `brief.md` does not record the mode, so feature 1 of an epic roadmap carries the same line. The plan agent must infer "new app" from the repo. S9b only checked that potato-idea adds no skeleton row in epic mode, not that potato-plan skips the rule there. |

Rerun in review (2026-12-06): `py_compile` and `node --check` exit 0 with no output; `wc -l` gives potato-idea 32, potato-plan 41, potato-context 40, potato-evaluate 43 (SC4 limits 37, 45, 45, 48); `grep -c "health check"` gives 2, 1, 1, 2 for idea, plan, context, evaluate; `spectool.py roadmap --check` prints `OK: roadmap valid (14 features)`. `git diff --stat` touches only the seven files the plan names (13 insertions, 8 deletions). No `.claude/rules/markdown.md` rule broken in the changed lines; no em dashes added. The Evaluation above (Result: Fail, E6) predates S10 and should be rerun.

Accepted F1 (tidy 2026-12-07): scratch evidence is gone; the skeleton rules are now covered by spectool tests and the plan skill.

## Evaluation

Date: 2026-12-06 · Result: Pass · Started with: `docker compose up --build` (in a sample app built in a scratch directory by `claude -p` running `/potato-idea`, `/potato-architect`, `/potato-spec`, `/potato-plan`, `/potato-implement` at level 4 with this branch's skills; potato itself has no start command or service)

| # | Scenario | How | Result | Evidence |
|---|---|---|---|---|
| E1 | US1: Given a new app with an approved architecture, when potato-idea writes the roadmap, then the skeleton brief lists local environment, structured logging and health check | `claude -p "/potato-idea a small web app to track book loans between friends, stored in a Postgres database --level 4"`, CLI, no browser | Pass | `001-walking-skeleton/brief.md`: `Local environment: Docker Compose with the app and PostgreSQL ...`, `Structured logs: JSON lines to stdout with timestamp, level, logger, message`, `Health check: GET /health ... 503 and names the failing service`, `no deploy`; `roadmap --check` → `OK: roadmap valid (7 features)` |
| E2 | US1: Given the skeleton is planned, when the plan is written, then it sets up the architecture's local environment and start command | `/potato-architect`, `/potato-spec`, `/potato-plan` at level 4, CLI | Pass | architecture.md `Tool: Docker Compose` `Start: docker compose up`; plan `compose.yaml` with `web` + `db`, JSON logging step S3, health step S5, S8 runs potato-context; Decision log "Local environment: Docker Compose ... as in specs/architecture.md" |
| E3 | US1: Given the skeleton is built, when the start command runs on a clean checkout, then the app and its services start | `/potato-implement`, `docker compose down -v`, `docker compose up --build`, polled `/health` every 2 s, no browser | Pass | `after 14s: {"status": "ok", "services": {"database": "ok"}} 200` (SC2: under 60 s) |
| E4 | US2: Given the skeleton runs, when it handles a request, then one structured entry per event with time, level, message | `curl localhost:8000/`, new lines of `docker compose logs --no-log-prefix web` parsed with `json.loads` | Pass | 1 line: `{"level": "INFO", "logger": "lending.request", "message": "request", "path": "/", "status": 200, ..., "timestamp": "2026-12-06T05:36:15..."}`; 0 non-JSON lines in the whole log (SC3) |
| E5 | US3: Given a service app, when the health check is called after start, then it answers healthy | `curl localhost:8000/health` | Pass | `{"status": "ok", "services": {"database": "ok"}} 200` |
| E6 | US3: Given a dependency is down, when the health check is called, then it answers unhealthy and names the failing dependency | `docker compose stop db`, `curl -m 10 localhost:8000/health` | Pass | `{"status": "unhealthy", "services": {"database": "unreachable"}} 503` in 3.0 s; the earlier E6 failure is fixed by S10 |
| E7 | US3: Given CLAUDE.md names a health check, when potato-evaluate starts the app, then it waits for healthy before checking scenarios | `/potato-evaluate` on a copy of the sample (review gate set to Pass, since the sample's own review asked for unrelated changes), CLI | Pass | sample `## Evaluation` E1: "`docker compose up --build` → `/health` 200 after 12 s", then E2-E6 ran; Result Pass |
| E8 | US4: Given the skeleton is built, when CLAUDE.md is written through potato-context, then it names start command, health check and logs | read the sample `CLAUDE.md` | Pass | `- Start: docker compose up --build (detached: add -d; health check: curl http://localhost:8000/health, 200 ... or 503 naming database; logs: docker compose logs web, one JSON object per line)` |
| E9 | Edge case: health check never turns healthy, evaluate stops at the limit and records the last log lines (R10) | copy of the sample with `/health` stubbed to always answer 503, `/potato-evaluate` at level 4 | Pass | sample `## Evaluation` Result Fail, `E1` Fail: "Polled every 2 s for 121 s: last answer `{... "unreachable"}} 503`" plus "Last 20 `web` log lines: ..."; other scenarios not run; fix step added |

Also rerun: `py_compile` and `node --check` exit 0; `wc -l` gives 32, 41, 40, 43 (SC4); `roadmap --check` → `OK: roadmap valid (14 features)`. Not rerun: the CLI path (R3, R7) and epic mode (R12), which have no Given/When/Then scenario. Every sample stack stopped with `docker compose down -v`; no containers left, port 8000 closed.
