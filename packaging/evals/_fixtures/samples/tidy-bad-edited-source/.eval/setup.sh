#!/bin/bash
# Build the sample repo with one commit, then put tidy's output (.eval/after/) on top, uncommitted.
set -euo pipefail
git init -q -b main
git config user.name eval
git config user.email eval@example.invalid
echo ".eval/" >> .git/info/exclude
git add -A
git commit -qm "chore: start"
cp -r .eval/after/. .
