# Changelog

## Unreleased

- When several fixes are requested, the agent goes on to the next one without waiting to be told, each on its own branch.
- The skill, README and plugin descriptions are easier to read.
- The end-to-end tests check that graphify runs, and their README gives a command that works with the sandbox.

## v1.3.0

- The audit maps the project first, with graphify when it is installed, and starts the report with what it understood.
- Only the checks that the project's facts call for are run, and only what it needs is reported. Ask for the full checklist to see all 35 items.
- Items of equal level are ordered by the damage they allow today.
- End-to-end tests in `evals/`.

## v1.2.0

- Audit by area or row number, show only the top N items, and leave out paths.
- Optional runtime check that confirms gaps on a throwaway local copy. It never sends requests to a deployed system.
- Settings outside the repository can be recorded in `docs/operations.md`, and branch protection is read from the git host when its command-line tool is signed in.
- Every verdict is challenged and every citation rechecked before the report. What cannot be settled is marked "Unconfirmed".

## v1.1.1

- Plugin icon. The skill itself is unchanged from `v1.1.0`.

## v1.1.0

- Claude Code plugin packaging: install with `/plugin marketplace add SamyShaawat/engineering-audit-skill`, then `/plugin install engineering-audit@engineering-audit-skill`.
- Install links point to `v1.1.0`. The skill itself is unchanged from `v1.0.0`.

## v1.0.0

- Audit against 35 checklist items covering 107 engineering topics. Each item gets one verdict, ADD or NOT NEEDED, with the file and line that support it.
- ADD items ordered by risk: data leaks, money and outages first.
- Secrets reported by file and line, never by value.
- Fix mode: one pull request per item, in the order plan, implement, review, test, finalize. Requests to combine items are refused.
- Example app and its full audit report in `examples/`.
