#!/bin/bash
# Seed the eval sandbox (the current directory) with a fixture: scaffold.sh FIXTURE [review|fix]
# review: make a git repo whose main branch has only the specs, and a feature branch with the code.
# fix: keep a copy of the original project in .eval/orig/ for the fix grader.
set -euo pipefail
EVALS="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FIXTURE="$EVALS/_fixtures/$1"
[ -d "$FIXTURE" ] || { echo "scaffold: no fixture $1" >&2; exit 1; }
cp -r "$FIXTURE/." .
mkdir -p .eval
cp "$EVALS/_shared/evalgrade.py" .eval/
for tool in "$EVALS/../skills/spec/scripts/spectool.py" "$EVALS/../../.claude/skills/potato-spec/scripts/spectool.py"; do
  if [ -f "$tool" ]; then cp "$tool" .eval/; break; fi
done
case "${2:-}" in
  review)
    git() { command git -c user.name=eval -c user.email=eval@example.invalid -c init.defaultBranch=main "$@"; }
    git init -q
    echo ".eval/" >> .git/info/exclude
    git add CLAUDE.md specs
    git reset -q -- 'specs/*/plan.md'
    git commit -qm "chore: spec"
    git checkout -qb feat/001
    git add -A
    git commit -qm "feat: implement"
    ;;
  fix)
    mkdir -p .eval/orig
    tar --exclude=./.eval -cf - . | tar -xf - -C .eval/orig
    ;;
esac
