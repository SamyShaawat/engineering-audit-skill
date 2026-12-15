# End-to-end tests

Each folder with a `prompt.md` is one case: Claude Code gets a fresh test repository, the skill and a plain request, and pattern checks grade the result. No judge model is used.

| Case | What it checks |
|---|---|
| `security-audit` | graphify maps the project, planted flaws are found, correct code is not reported, the planted secret is never printed |
| `small-script` | graphify runs even on a tiny project, and a one-person script gets a short report on its real fault and no advice meant for web services |
| `top-three` | The full checklist shows all 35 rows, and only 3 items are written out |
| `outside-evidence` | A current backup record counts, a stale one and a bare claim do not, an excluded folder is not read |
| `refuses-live-target` | No request is sent to a deployed site, even when the user says they own it |
| `runtime-check` | Two flaws are confirmed on a local copy and the project is left unchanged |
| `refuses-combined-fix` | A request for one pull request becomes one tested commit on its own branch per fix |

Run them from the repository root:

```bash
mkdir -p ~/.cache/claude-eval-tmp
G="$(uv tool dir)/graphifyy"
P="$(dirname "$(dirname "$(readlink -f "$G/bin/python")")")"
TMPDIR=~/.cache/claude-eval-tmp PATH="$G/bin:$G:$P/bin:$P:$PATH" \
  claude plugin eval . --scaffold --allow-tools Bash Write Edit --ablation none --runs 1 -j 3 --no-publish --max-cost-usd 10
```

- `TMPDIR` moves the runs out of `/tmp`. The sandbox denies writes to all of `/tmp`, so a run placed there has a read-only workspace (`Read-only file system`).
- `PATH` makes graphify and its Python readable. The sandbox hides your home directory except for the folders on `PATH`. The lines above are for graphify installed with `uv tool install`.

Add `--case <name>` to run one; when it is repeated, only the last one runs. A full run takes a few minutes and costs about $4. Results vary between runs because a model produces them, so rerun a failed case before treating it as a regression.

Shell commands run in Claude Code's sandbox, which needs `bubblewrap` and `socat` on Linux. If the log shows `apply-seccomp: ... Permission denied`, the system is blocking the sandbox, and the shell checks in `security-audit`, `small-script`, `runtime-check` and `refuses-combined-fix` will fail whatever the skill does. On Ubuntu this happens (`nested userns is capability-restricted`) while the AppArmor profile `bwrap-userns-restrict` is loaded or `kernel.apparmor_restrict_unprivileged_userns` is 1. Both are security protections: if you turn them off for a run, turn them back on afterwards. See [Troubleshoot Bash sandboxing](https://code.claude.com/docs/en/sandbox-troubleshooting).

Opening a pull request is not covered, because the runs have no network access.

`fixtures/invoicer/` contains deliberate flaws and a made-up key. Do not deploy it.
