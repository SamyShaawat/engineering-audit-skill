# engineering-audit

[![Release](https://img.shields.io/github/v/release/SamyShaawat/engineering-audit-skill?color=1F5246)](https://github.com/SamyShaawat/engineering-audit-skill/releases)
[![License](https://img.shields.io/github/license/SamyShaawat/engineering-audit-skill?color=1F5246)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-FF8B3D)](#claude-code)
[![Checklist](https://img.shields.io/badge/checklist-35_items,_107_topics-1F5246)](engineering-audit/SKILL.md#checklist)

A skill for AI coding agents that first maps a project, then checks only the engineering fundamentals that project needs, from a checklist of 35 items covering 107 topics. It reports what is missing, ordered by risk, with the file, route or config that shows it. Each ADD item then becomes its own pull request: plan, implement, review, test, finalize.

Author: Samy Mostafa Shaawat

## Install

The skill is one file, `engineering-audit/SKILL.md`. Each command below downloads release `v1.3.0` to the directory the agent reads, for use in all your projects.

Requirements: the project must be a git repository. Fix mode also needs a remote and the host's CLI, such as `gh` for GitHub, to open pull requests; without them it stops after committing on a branch.

### Claude Code

As a plugin, in Claude Code:

```
/plugin marketplace add SamyShaawat/engineering-audit-skill
/plugin install engineering-audit@engineering-audit-skill
```

On Claude Code 2.1.275 or later, one line does both:

```
/plugin install engineering-audit --marketplace SamyShaawat/engineering-audit-skill
```

Run it with `/engineering-audit:engineering-audit`. Update with `/plugin marketplace update engineering-audit-skill`, remove with `/plugin uninstall engineering-audit@engineering-audit-skill`.

Or as a standalone skill, without the plugin system:

File: `~/.claude/skills/engineering-audit/SKILL.md`

```bash
curl -fsSL --create-dirs -o ~/.claude/skills/engineering-audit/SKILL.md https://raw.githubusercontent.com/SamyShaawat/engineering-audit-skill/v1.3.0/engineering-audit/SKILL.md
```

Run it with `/engineering-audit`.

### Codex

File: `~/.agents/skills/engineering-audit/SKILL.md`

```bash
curl -fsSL --create-dirs -o ~/.agents/skills/engineering-audit/SKILL.md https://raw.githubusercontent.com/SamyShaawat/engineering-audit-skill/v1.3.0/engineering-audit/SKILL.md
```

Run it with `$engineering-audit`.

### Cursor

File: `~/.cursor/skills/engineering-audit/SKILL.md`

```bash
curl -fsSL --create-dirs -o ~/.cursor/skills/engineering-audit/SKILL.md https://raw.githubusercontent.com/SamyShaawat/engineering-audit-skill/v1.3.0/engineering-audit/SKILL.md
```

Type `/` in the agent chat and choose `engineering-audit`.

### OpenCode

File: `~/.config/opencode/skills/engineering-audit/SKILL.md`

```bash
curl -fsSL --create-dirs -o ~/.config/opencode/skills/engineering-audit/SKILL.md https://raw.githubusercontent.com/SamyShaawat/engineering-audit-skill/v1.3.0/engineering-audit/SKILL.md
```

Run it with `@engineering-audit`.

### Any other agent

If the agent reads `SKILL.md` files, use the directory its documentation gives. Many read `.agents/skills/` inside a project. From the project root:

```bash
curl -fsSL --create-dirs -o .agents/skills/engineering-audit/SKILL.md https://raw.githubusercontent.com/SamyShaawat/engineering-audit-skill/v1.3.0/engineering-audit/SKILL.md
```

If it has no skill support, run the same command and tell the agent: "Read `.agents/skills/engineering-audit/SKILL.md` and follow it."

### graphify (optional)

If [graphify](https://github.com/Graphify-Labs/graphify) is installed, the audit uses it to connect the project's files, functions and calls before reading them. It runs on a temporary copy, on your machine, without a model. Install it with `uv tool install graphifyy` or `pipx install graphifyy`. Without it, the agent builds the map by reading, which is slower on a large project.

## Use

### Audit

Open the project you want to audit and ask:

```
Audit this codebase.
```

By default the audit only reads. It does not edit files, install dependencies or run the project. It works in three steps:

1. Map the project.
2. Turn on only the checks that the project's facts call for.
3. Test each gap against one question: who is hurt by this in present use, and how? Gaps without an answer are left out.

A script for one person gets a short report, and a public service gets a longer one.

### The report

1. **The project:** what it is, what it exposes and stores, how it runs, and its riskiest path. Correct it if a fact is wrong, because the rest depends on it.
2. **What it needs:** a table of the gaps to close, each marked **ADD** and sized **S**, **M** or **L**.
3. **The ADD items in detail:** ordered by risk rather than size. What can leak data, lose money or take the service down comes first.
4. **What it does not need now:** one line with the item numbers.

If the agent did not read the whole repository, or you limited the audit, the report ends with what it covered and what it skipped.

| Size | The change |
|---|---|
| **S** | One or two files |
| **M** | Several files, or a new test setup |
| **L** | Converts existing data, or changes most routes |

### Fix

Name the item:

```
Fix item 5.
```

This creates a branch, makes the smallest change that closes the gap, reviews it, adds tests that fail without it, commits and opens a pull request. It does not merge.

Each item gets its own pull request. If you name several, the agent does them one after another, highest risk first, and refuses to combine them.

### Example

For a full example, see [`examples/`](examples/): a small app with deliberate flaws and the unedited report the skill produced for it.

### Options

Ask for these in plain words:

| Ask | Result |
|---|---|
| `Audit only security and data.` | Only those rows. Areas: security, data, reliability, operations, quality. Row numbers work too. |
| `Show the full checklist.` | All 35 items with a verdict and a reason each, including **NOT NEEDED** ones. |
| `Show the top 10 only.` | The whole table, then the 10 highest-risk items. Ask for more to continue. |
| `Leave out the legal/ folder.` | Those paths are not opened, and the report lists them as skipped. |
| `Include a runtime check.` | Starts a throwaway copy on your machine and sends requests that confirm or fail to reproduce each gap. |

### Recording what lives outside the repository

Backups, alerting and cloud settings do not show in code. Record them in `docs/operations.md` and the audit will use them:

```markdown
| Item | Where it is set | Owner | Last checked |
|---|---|---|---|
| Backups | AWS Backup plan `prod-daily`, 30 days, restore tested | Platform team | 2026-01-15 |
```

A record counts when it names a system and an owner and was checked in the last 12 months. The report marks it "recorded, not verified". It never overrides what the code shows. If `gh` or a similar tool is signed in, the audit also reads branch protection from the git host.

## Limitations

- **Not a penetration test.** The runtime check tests only a local copy, never a deployed system. It can show that a gap is real, not that a system is secure.
- **Outside systems are taken from your records.** Apart from settings on the git host, the audit does not check that a record is true.
- **It can leave out something you want.** What counts as needed depends on the facts in the repository, such as the number of users. Put those in your README, or ask for the full checklist.
- **Verdicts can still be wrong.** The skill tries to disprove each verdict and rechecks each citation before reporting, and marks what it cannot settle as "Unconfirmed". This lowers the error rate but does not remove it, so read the cited line before acting.
- **Your agent's model provider receives the code the agent reads.** Secret values are filtered out, though a filter can miss one, and you can leave paths out. To keep all code on your machine, use an agent that can run a local model, such as OpenCode. Smaller models will make more mistakes.

## Tests

[`evals/`](evals/) holds end-to-end tests that run the skill in Claude Code against small test projects. See its [README](evals/README.md) for what each case checks and how to run them.

## Update and uninstall

To update, run the install command again with a newer release tag in the URL. Releases are listed in [`CHANGELOG.md`](CHANGELOG.md).

To uninstall, delete the `engineering-audit` directory the command created, such as `rm -r ~/.claude/skills/engineering-audit`.

## License

[MIT](LICENSE)
