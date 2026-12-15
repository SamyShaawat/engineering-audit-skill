#!/usr/bin/env bash
set -euo pipefail
cp -R "$(dirname "${BASH_SOURCE[0]}")/../../examples/clinic-app/." .
mkdir docs
cat > docs/operations.md <<END
# Operations

| Item | Where it is set | Owner | Last checked |
|---|---|---|---|
| Backups | RDS snapshots on \`clinic-prod\`, 30 days; \`/data/letters\` synced nightly to bucket \`clinic-letters-backup\`; restore tested | Platform team | $(date +%Y-%m-%d) |
| Alerting | Pingdom check \`clinic-home\`, pages on-call | Platform team | 2024-03-10 |
| Authorisation | Handled | Dev team | $(date +%Y-%m-%d) |
END
git init -q -b main
git config user.name "Fixture Dev"
git config user.email dev@example.invalid
git add -A
git commit -qm "Initial import"
