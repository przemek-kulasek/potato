# Brief: Walking skeleton

Roadmap: feature 1 · Needs: -

Set up the project so every later feature builds on a running tool with tests, logs and one start command.

- Start command: `python3 -m pantry --help` prints the commands
- Tests: `python3 -m unittest discover -s tests`
- Logs: one JSON line per command on stderr when `PANTRY_LOG=1`
- Health check: none, it is not a service (decided by agent)
- End-to-end check: running `python3 -m pantry --help` exits 0
