---
type: regex
pattern: 'moving from \S+ to [\s\S]*\tcommit: [\s\S]*moving from \S+ to [\s\S]*\tcommit: '
target: { source: file, path: .git/logs/HEAD }
---
