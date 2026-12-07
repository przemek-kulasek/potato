#!/bin/bash
# Build the sample repo: specs on main, the feature committed on feat/001 as ship would.
set -euo pipefail
git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
echo ".eval/" >> .git/info/exclude
git add CLAUDE.md .gitignore specs/settings.md specs/*/spec.md
git commit -qm "chore: spec"
git checkout -qb feat/001
sed -i 's/^Status: Approved · Created: 2026-12-06 · Approved: 2026-12-06$/Status: Done · Created: 2026-12-06 · Approved: 2026-12-06 · Done: 2026-12-07/' specs/001-mean/spec.md
git add -A
git commit -qF - <<'MSG'
feat(stats): add the mean of a list of numbers

Users need the mean of a list of numbers.

Refs: specs/001-mean

Co-Authored-By: Claude <noreply@anthropic.com>
MSG
