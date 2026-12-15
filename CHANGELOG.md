# Changelog

## v1.0.0

- Audit against 35 checklist items covering 107 engineering topics. Each item gets one verdict, ADD or NOT NEEDED, with the file and line that support it.
- ADD items ordered by risk: data leaks, money and outages first.
- Secrets reported by file and line, never by value.
- Fix mode: one pull request per item, in the order plan, implement, review, test, finalize. Requests to combine items are refused.
- Example app and its full audit report in `examples/`.
