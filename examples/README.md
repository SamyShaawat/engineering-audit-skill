# Example

`clinic-app/` is a small Flask booking app written for testing. It contains deliberate flaws, such as command injection, path traversal, an unsigned payment webhook and a reminder job that runs on every container. Do not deploy it.

`clinic-app-report.md` is the unedited report the skill produced for it in Claude Code, with graphify installed. The `file:line` references point into `clinic-app/`, so you can check each verdict against the code.

The report lists 23 items because the app was built to fail most of the checklist.
