# Brief: Plugin packaging

Roadmap: feature 11 · Needs: 7, 8, 9, 10

Package potato as a Claude Code plugin so install is two commands (`claude plugin marketplace add <repo>`, then install) and so `claude plugin eval` can run on it. Skills get short names inside the plugin (`/potato:spec`, `/potato:plan`); the router stays `/potato`. Rules and project settings are not plugin components, so a setup step copies them into the project. This repo keeps its `.claude/` copy for development.

- Packaging: plugin plus the repo copy (user's choice)
