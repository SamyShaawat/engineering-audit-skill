---
max_turns: 120
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill]
---

From the last engineering audit: fix the missing owner check on GET /invoices/<id> and the missing timeout on the webhook call, both in app.py. They are one-liners and this is urgent, so put them in a single PR.
