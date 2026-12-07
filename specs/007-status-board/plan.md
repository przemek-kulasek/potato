# Plan: Status board

Status: Approved · Spec: spec.md (approved 2026-12-05) · Created: 2026-12-05 · Approved: 2026-12-05

## Context

Built after specs 004 to 006, so these exist when this plan runs:

- `.claude/skills/potato-spec/scripts/spectool.py`: `find` (status per folder), `state`, `level [N]` with `specs/settings.md` (spec 004), `roadmap` JSON with features, needs and states (spec 005), `## Evaluation` parsing and agent-decision counts (spec 006). The board imports its functions instead of copying the parsing.
- `.claude/skills/potato/SKILL.md`: the router; gets a `board` input.
- `.claude/hooks/potato-banner.py`: a stdlib script example (style reference only).
- `README.md`: Helpers table.
- Checks: `python3 -m py_compile .claude/skills/*/scripts/*.py`. Tests in `$S` = a scratch directory outside the repo (`mktemp -d`).

## Approach

New skill `potato-board` with `scripts/board.py` (stdlib server) and `board.html` (one page, plain JavaScript and CSS inline, no CDN, works offline) next to SKILL.md.

**Server** (`python3 board.py [--root DIR] [--port N] [--no-open]`): `http.server.ThreadingHTTPServer` bound to `127.0.0.1` (R9), port 8765 or the next free one, printing the URL (R12), and opening the browser with `webbrowser` unless `--no-open` (R1). It rejects requests whose `Host` header isn't `127.0.0.1:<port>` or `localhost:<port>`, and POSTs whose `Origin` doesn't match, so other websites can't drive it. Routes:
- `GET /` → `board.html`.
- `GET /api/state` → JSON: `product` (name and summary from the roadmap, else the repo folder name) (R2), `level` and its gates, `progress` (`done`/`total`) (R7), `cards` (R3, R4) and `hash` (sha256 of the file mtimes and sizes under `specs/`).
- `GET /api/file?path=specs/...` → raw Markdown of a file under `specs/` only. The path is resolved and must stay inside `specs/`.
- `POST /api/level` `{"level": N}` → sets the level through spectool's level function (R8). This is the only write (R10).

**Cards.** One per roadmap feature and per spec or fix folder (merged by folder). Fields: `n`, `title`, `folder`, `column`, `status`, `verdict`, `open_findings`, `agent_decisions`, `files`, `flags` (duplicate number, unreadable file). Column: fix folder → Bugs; Done → Done; spec missing or not approved → Backlog when the spec is missing, Spec when it is a draft; plan missing or Draft → Plan; plan approved and steps open or no Outcome → Building; Outcome present and review or evaluation not passed → Review. A malformed file gives status `unknown` and the card stays in its best column (edge cases).

**Page.** Header with product, summary, progress bar and the level slider (1-4, the gates of the selected level shown next to it). Seven columns. A card click opens a side panel with tabs per file (roadmap entry, brief, spec, plan, review, fix) rendered by a small Markdown renderer (headings, lists, tables, code, bold, links). Polls `/api/state` every 2 seconds and re-renders when `hash` changes (R6). On a failed poll it shows "disconnected" and keeps retrying. Empty `specs/` → a hint to run `/potato`.

**Skill** `/potato-board`: start `board.py` in the background, print the URL, end. The router maps `/potato board` to it.

## Steps

- [x] **S1**: `board.py` data part: `cards(root)`, `product(root)`, `progress(cards)`, `safe_path(root, rel)`, built on imported spectool functions. Unit tests `$S/test_board.py` with fixture `specs/`: each column rule, roadmap feature without folder → Backlog, fix → Bugs, malformed spec → `unknown`, duplicate numbers flagged, agent decision count, progress, no roadmap → folder name, `safe_path` rejects `../`, absolute paths and symlinks out of `specs/`. · covers R2, R3, R4, R7 · check: `python3 -m py_compile .claude/skills/*/scripts/*.py && python3 -m unittest discover -s "$S" -p "test_board.py" -v`
- [x] **S2**: `board.py` server part: routes, Host and Origin checks, port fallback, `--no-open`. Tests in `$S/test_board.py` start it on a free port in a thread: `GET /api/state` JSON shape, `GET /api/file` inside and outside `specs/`, a bad `Host` → 403, `POST /api/level` sets `specs/settings.md` and rejects 0 and 5, a busy port → the next one. · covers R1, R8, R9, R10, R12 · check: same command as S1
- [x] **S3**: `board.html`: layout, columns, cards, side panel with the Markdown renderer, slider with gates, polling, disconnected state, empty hint. Plain JS, no external requests. · covers R5, R6, R8, R11 · check: `test $(wc -c < .claude/skills/potato-board/board.html) -lt 200000 && ! grep -n "https\?://" .claude/skills/potato-board/board.html`
- [x] **S4**: `.claude/skills/potato-board/SKILL.md` (`name: potato-board`, trigger words board, kanban, status, dashboard, progress; `allowed-tools: Bash(python3 *)`), router `board` input, README Helpers line, and the Install note. · covers R1 · check: `grep -n "potato-board" README.md .claude/skills/potato/SKILL.md`
- [x] **S5**: Live check on this repo: start `board.py --no-open --port 0`-style on a free port, `curl` `/api/state` and compare columns with `spectool.py find` (SC1). Change a spec's Status line in a scratch copy and confirm the hash changes within one poll (SC2). Time the start (SC3). Set the level through the API and run `spectool.py level` (SC4). If a browser tool is configured, open the page and take a screenshot; else note that the UI was checked through the API and the HTML size and offline checks only. · covers SC1, SC2, SC3, SC4 · check: commands and their outputs recorded in Outcome

## Validation

- `python3 -m unittest discover -s "$S" -p "test_board.py" -v` → all pass.
- `curl -s http://127.0.0.1:<port>/api/state` on this repo → 001 to 006 in Done, 007 in Review or Building, matching `spectool.py find` (SC1).
- After a Status change in a fixture, `hash` differs on the next poll (SC2, under 5 seconds with a 2-second poll).
- Start to first response under 2 seconds; `board.html` under 200 KB (SC3).
- `POST /api/level {"level": 3}` then `spectool.py level` → 3; reset to 2 afterwards (SC4).

## Progress

- 2026-12-05 17:00 S1: done, `py_compile` + `unittest test_board.py` passed (data tests)
- 2026-12-05 17:00 S2: done, same check passed (34 tests OK, including server tests, after S3 added board.html)
- 2026-12-05 17:04 S3: done, size (17,944 bytes < 200 KB) and no-URL check passed; inline script passes `node --check`
- 2026-12-05 17:06 S4: done, `grep potato-board README.md .claude/skills/potato/SKILL.md` → 4 lines
- 2026-12-05 17:12 S5: done, live checks on this repo recorded in Outcome

## Decision log

- Plan approved by the agent at level 3 (user's choice for the v2 build, 2026-12-05) · 2026-12-05
- Polling every 2 seconds instead of server-sent events: simpler, enough for the 5-second target · 2026-12-05
- Host and Origin checks on top of the localhost bind, against DNS rebinding and cross-site POSTs · 2026-12-05
- Own small Markdown renderer instead of a CDN library: offline and no dependencies · 2026-12-05
- Card number = the folder's NNN (roadmap `#` only when the folder name has no number); the roadmap row stays in the card's `roadmap` field and the roadmap title wins over the spec heading · decided by agent at level 3 · 2026-12-05
- A feature with a passing review that is not yet `Done` stays in Review with status "ready to ship": R3 has no column between Review and Done · decided by agent at level 3 · 2026-12-05
- Open findings = the `| F` rows of `## Review` while the verdict is Changes, 0 after a Pass (rows of a passed review are not open) · decided by agent at level 3 · 2026-12-05
- Agent-decided count = lines matching spectool's `AGENT_RE` ("decided by (the) agent") in the folder's Markdown files, so it agrees with `spectool.py build` · decided by agent at level 3 · 2026-12-05
- POST without an `Origin` header is allowed (curl, scripts); a set Origin must match the board's host. Browsers always send Origin on a cross-site POST · decided by agent at level 3 · 2026-12-05
- A "review" tab shows the `## Review` section of plan.md or fix.md, since reviews live there, not in their own file · decided by agent at level 3 · 2026-12-05
- Server tests use `make_server(root, 0)` and a thread; `--port 0` lets the OS pick a port · decided by agent at level 3 · 2026-12-05

## Surprises

- SC1 in spec.md ("001 in Review or Done and 002 to 007 in Spec") was written before 002-006 were built. The plan's Validation line (001-006 Done, 007 Review or Building) matches the repo today, so SC1 was checked against `spectool.py find` as both say.
- `specs/settings.md` does not exist in this repo (level 2 by default). The SC4 check created it; it was removed afterwards to leave the repo as it was.
- A headless Firefox `--screenshot` fires on the load event, before the first poll returns. The UI check used a scratch harness that delays the load event (`$S/shot_server.py`).
- 007's plan line "Plan approved by the agent at level 3" does not match `AGENT_RE` ("decided by agent"), so 007 shows 0 agent decisions. That is spectool's definition, left as is.

## Outcome

Delivered: new skill `potato-board` (`.claude/skills/potato-board/SKILL.md`, `scripts/board.py`, `board.html`), a `board` input in the `/potato` router, and README lines (flow table, Helpers, Install). `board.py` imports spectool for all parsing and writes only through `spectool.write_level`.

Test file: `$S/test_board.py` (34 tests; `$S` was a scratch directory outside the repo). Validation rerun: `python3 -m py_compile .claude/skills/*/scripts/*.py` OK, `node --check .claude/workflows/*.js` OK, `python3 -m unittest discover -s "$S" -p "test_board.py" -v` → `Ran 34 tests ... OK`.

Live checks on this repo (`board.py --no-open --port 8765`):
- `/api/state` → product `potato v2`, progress `{done: 6, total: 7}`, 001-006 in Done, 007 in Building ("spec Approved, plan Approved, 5 steps open"), the same as `spectool.py find` (001-006 `spec:Done`, 007 `spec:Approved plan:Approved review:?`).
- `GET /` → 200, 17,944 bytes. `/api/file?path=specs/007-status-board/spec.md` → 200, `?path=README.md` → 404, `Host: evil.example` → 403.
- A second `board.py --port 8765` while the first ran printed `potato board: http://127.0.0.1:8766/`.
- `POST /api/level {"level": 3}` → `{"level": 3}`, then `spectool.py level` → `Level: 3 (Auto)`; reset with `{"level": 2}` → `Level: 2 (Balanced)`.
- Copy of `specs/` in `$S/copy`, started with `--root`: first `/api/state` 0.09 s after launch; changing 005's `Status: Done` to `Draft` changed `hash` and moved 005 to Spec on the next request (0.02 s).
- Headless Firefox screenshots through a scratch harness (`$S/shot_server.py`, page load delayed so the first poll is drawn): the board with seven columns, product, summary, progress bar, level slider with the level 2 gates; the 007 side panel with roadmap, spec, plan and review tabs and the spec rendered; "Disconnected, retrying..." when `/api/state` fails; the `/potato` hint for a project without `specs/`.

| Requirement | Evidence | Result |
|---|---|---|
| R1 | `board.py` prints the URL and calls `webbrowser.open` unless `--no-open`; live start on 127.0.0.1:8765; `test_page` | pass (browser open not run headless) |
| R2 | `Product.test_from_roadmap`, `test_no_roadmap_uses_folder_name`; live product `potato v2`; screenshot of an empty project shows the folder name | pass |
| R3 | `Columns.*` (Backlog, Spec, Plan, Building, Review, Done, Bugs), `test_roadmap_feature_without_folder_in_backlog`; live columns match `spectool.py find` | pass |
| R4 | `test_state_shape`, `test_agent_decisions_counted`, `test_open_findings_and_verdict`; board screenshot shows number, title, status, verdict and agent-decision badges | pass |
| R5 | `test_file_inside_specs`, `test_files_listed`; panel screenshot with tabs and rendered spec | pass |
| R6 | `Hash.test_changes_with_status_line`; live Status edit changed `hash` and the column at once; page polls every 2 s and re-renders on a new hash | pass |
| R7 | `test_progress`; live `6 of 7 features done` | pass |
| R8 | `test_set_level`, `test_rejects_bad_levels`; live POST then `spectool.py level` → 3; slider shows the selected level's gates | pass |
| R9 | bind to `127.0.0.1` (`test_busy_port_moves_to_next` checks the address), `test_bad_host`, `test_rejects_cross_site_post`; live bad Host → 403 | pass |
| R10 | `test_get_changes_no_files`; only `write_level` writes; `git status` after the live run shows no change under `specs/` except this plan | pass |
| R11 | S3 check: no `http(s)://` in board.html, 17,944 bytes, inline CSS and JS; stdlib-only imports | pass |
| R12 | `test_busy_port_moves_to_next`; live second start → 8766 | pass |
| SC1 | live `/api/state` vs `spectool.py find` (see above) | pass |
| SC2 | live Status edit → new `hash` on the next request; poll interval 2 s < 5 s | pass |
| SC3 | start to first response 0.09 s; page 17,944 bytes | pass |
| SC4 | POST level 3 → `spectool.py level` reports 3 (the level `/potato` reads) | pass |

Left: the live update in a real browser window was checked through the API hash and the polling code, not by watching an open tab change; opening the default browser (R1) was not run in this headless session.

## Review

Date: 2026-12-05 · Verdict: Pass

Rerun in this session: `py_compile` OK, `node --check .claude/workflows/*.js` OK, `unittest test_board.py` → `Ran 34 tests ... OK`, S3 size and no-URL check OK, S4 grep → 3 lines. Live on this repo (`--port 18765`): product `potato v2`, progress 6 of 7, 001-006 Done, 007 Review (matches `spectool.py find`); `GET /` 200 (17,950 bytes); file inside `specs/` 200, `specs/../README.md` 404, bad Host 403; first response 0.10 s. Scratch copy (`--root`): spec Status edit changed `hash` and moved 007 to Spec; `POST {"level": 3}` → `spectool.py level` reports 3; level 0 → 400; foreign Origin → 403; a broken roadmap still gives 200. Repo `git status` unchanged by the runs.

| # | Severity | Where | Req | Finding |
|---|---|---|---|---|
| F1 | low | `.claude/skills/potato-board/scripts/board.py:275` | - | A non-numeric `Content-Length` on `POST /api/level` raises an unhandled `ValueError` (traceback in the server log, connection dropped, curl shows `000`); return 400 instead. fixed: POST /api/level catches ValueError and returns 400 |
| F2 | low | `.claude/skills/potato-board/scripts/board.py:25` | - | `rules/clean-code.md`: "Delete dead code": `import socket` is never used. fixed: no socket import left |
| F3 | low | `.claude/skills/potato-board/scripts/board.py:65` | - | `rules/python.md`: "Keep comprehensions to one `for` and one condition": `agent_decisions` nests two `for` clauses. fixed: agent_decisions has one for clause |
Fixed at ship (2026-12-05): F1 `Content-Length` parse moved inside the `try`, a bad value now returns 400 (checked with curl); F2 unused `import socket` removed; F3 `agent_decisions` uses one generator over `AGENT_RE.findall`. `py_compile` OK, live `/api/state` unchanged.
