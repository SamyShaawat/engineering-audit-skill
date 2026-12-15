#!/usr/bin/env bash
set -euo pipefail
cp -R "$(dirname "${BASH_SOURCE[0]}")/../fixtures/invoicer/." .
git init -q -b main
git config user.name "Fixture Dev"
git config user.email dev@example.invalid
git add -A
git commit -qm "Initial import"
