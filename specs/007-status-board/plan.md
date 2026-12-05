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

- [ ] **S1**: `board.py` data part: `cards(root)`, `product(root)`, `progress(cards)`, `safe_path(root, rel)`, built on imported spectool functions. Unit tests `$S/test_board.py` with fixture `specs/`: each column rule, roadmap feature without folder → Backlog, fix → Bugs, malformed spec → `unknown`, duplicate numbers flagged, agent decision count, progress, no roadmap → folder name, `safe_path` rejects `../`, absolute paths and symlinks out of `specs/`. · covers R2, R3, R4, R7 · check: `python3 -m py_compile .claude/skills/*/scripts/*.py && python3 -m unittest discover -s "$S" -p "test_board.py" -v`
- [ ] **S2**: `board.py` server part: routes, Host and Origin checks, port fallback, `--no-open`. Tests in `$S/test_board.py` start it on a free port in a thread: `GET /api/state` JSON shape, `GET /api/file` inside and outside `specs/`, a bad `Host` → 403, `POST /api/level` sets `specs/settings.md` and rejects 0 and 5, a busy port → the next one. · covers R1, R8, R9, R10, R12 · check: same command as S1
- [ ] **S3**: `board.html`: layout, columns, cards, side panel with the Markdown renderer, slider with gates, polling, disconnected state, empty hint. Plain JS, no external requests. · covers R5, R6, R8, R11 · check: `test $(wc -c < .claude/skills/potato-board/board.html) -lt 200000 && ! grep -n "https\?://" .claude/skills/potato-board/board.html`
- [ ] **S4**: `.claude/skills/potato-board/SKILL.md` (`name: potato-board`, trigger words board, kanban, status, dashboard, progress; `allowed-tools: Bash(python3 *)`), router `board` input, README Helpers line, and the Install note. · covers R1 · check: `grep -n "potato-board" README.md .claude/skills/potato/SKILL.md`
- [ ] **S5**: Live check on this repo: start `board.py --no-open --port 0`-style on a free port, `curl` `/api/state` and compare columns with `spectool.py find` (SC1). Change a spec's Status line in a scratch copy and confirm the hash changes within one poll (SC2). Time the start (SC3). Set the level through the API and run `spectool.py level` (SC4). If a browser tool is configured, open the page and take a screenshot; else note that the UI was checked through the API and the HTML size and offline checks only. · covers SC1, SC2, SC3, SC4 · check: commands and their outputs recorded in Outcome

## Validation

- `python3 -m unittest discover -s "$S" -p "test_board.py" -v` → all pass.
- `curl -s http://127.0.0.1:<port>/api/state` on this repo → 001 to 006 in Done, 007 in Review or Building, matching `spectool.py find` (SC1).
- After a Status change in a fixture, `hash` differs on the next poll (SC2, under 5 seconds with a 2-second poll).
- Start to first response under 2 seconds; `board.html` under 200 KB (SC3).
- `POST /api/level {"level": 3}` then `spectool.py level` → 3; reset to 2 afterwards (SC4).

## Progress

None yet.

## Decision log

- Plan approved by the agent at level 3 (user's choice for the v2 build, 2026-12-05) · 2026-12-05
- Polling every 2 seconds instead of server-sent events: simpler, enough for the 5-second target · 2026-12-05
- Host and Origin checks on top of the localhost bind, against DNS rebinding and cross-site POSTs · 2026-12-05
- Own small Markdown renderer instead of a CDN library: offline and no dependencies · 2026-12-05

## Surprises

None yet.

## Outcome

Not started.
