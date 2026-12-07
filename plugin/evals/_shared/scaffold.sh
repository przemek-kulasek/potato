#!/bin/bash
# Seed the eval sandbox (the current directory) with a fixture: scaffold.sh FIXTURE [review|fix]
# review: make a git repo whose main branch has only the specs, and a feature branch with the code.
# fix: keep a copy of the original project in .eval/orig/ for the fix grader.
set -euo pipefail

EVALS="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
readonly EVALS
# spectool sits in the built plugin, or in .claude/ when run from the source tree.
readonly SPECTOOLS=(
  "${EVALS}/../skills/spec/scripts/spectool.py"
  "${EVALS}/../../.claude/skills/potato-spec/scripts/spectool.py"
)

# Git with a fixed author and default branch, so commits work without user config.
git() {
  command git -c user.name=eval -c user.email=eval@example.invalid -c init.defaultBranch=main "$@"
}

# Copy the grader and the first spectool found into .eval/.
copy_tools() {
  mkdir -p .eval
  cp "${EVALS}/_shared/evalgrade.py" .eval/
  local tool
  for tool in "${SPECTOOLS[@]}"; do
    if [[ -f "${tool}" ]]; then
      cp "${tool}" .eval/
      return 0
    fi
  done
}

# Commit the specs on main, then the code on feat/001, so the review sees the code as the diff.
seed_review() {
  git init -q
  echo ".eval/" >> .git/info/exclude
  git add CLAUDE.md specs
  git reset -q -- 'specs/*/plan.md'
  git commit -qm "chore: spec"
  git checkout -qb feat/001
  git add -A
  git commit -qm "feat: implement"
}

# Keep a copy of the project before the agent runs, for graders that compare.
seed_fix() {
  mkdir -p .eval/orig
  tar --exclude=./.eval -cf - . | tar -xf - -C .eval/orig
}

main() {
  if (( $# < 1 )); then
    echo "usage: scaffold.sh FIXTURE [review|fix]" >&2
    exit 2
  fi
  local fixture="${EVALS}/_fixtures/$1"
  if [[ ! -d "${fixture}" ]]; then
    echo "scaffold: no fixture $1" >&2
    exit 1
  fi
  cp -r "${fixture}/." .
  copy_tools
  case "${2:-}" in
    review) seed_review ;;
    fix) seed_fix ;;
  esac
}

main "$@"
