# engineering-audit

[![Release](https://img.shields.io/github/v/release/SamyShaawat/engineering-audit-skill?color=1F5246)](https://github.com/SamyShaawat/engineering-audit-skill/releases)
[![License](https://img.shields.io/github/license/SamyShaawat/engineering-audit-skill?color=1F5246)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-FF8B3D)](#claude-code)
[![Checklist](https://img.shields.io/badge/checklist-35_items,_107_topics-1F5246)](engineering-audit/SKILL.md#checklist)

A skill for AI coding agents that audits an existing codebase against 35 checklist items covering 107 engineering topics, from authorisation and secrets to backups and CI. Each item gets one verdict, ADD or NOT NEEDED, with the file, route or config that supports it. Each ADD item then becomes its own pull request: plan, implement, review, test, finalize.

Author: Samy Mostafa Shaawat

## Install

The skill is one file, `engineering-audit/SKILL.md`. Each command below downloads release `v1.2.0` to the directory the agent reads, for use in all your projects.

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
curl -fsSL --create-dirs -o ~/.claude/skills/engineering-audit/SKILL.md https://raw.githubusercontent.com/SamyShaawat/engineering-audit-skill/v1.2.0/engineering-audit/SKILL.md
```

Run it with `/engineering-audit`.

### Codex

File: `~/.agents/skills/engineering-audit/SKILL.md`

```bash
curl -fsSL --create-dirs -o ~/.agents/skills/engineering-audit/SKILL.md https://raw.githubusercontent.com/SamyShaawat/engineering-audit-skill/v1.2.0/engineering-audit/SKILL.md
```

Run it with `$engineering-audit`.

### Cursor

File: `~/.cursor/skills/engineering-audit/SKILL.md`

```bash
curl -fsSL --create-dirs -o ~/.cursor/skills/engineering-audit/SKILL.md https://raw.githubusercontent.com/SamyShaawat/engineering-audit-skill/v1.2.0/engineering-audit/SKILL.md
```

Type `/` in the agent chat and choose `engineering-audit`.

### OpenCode

File: `~/.config/opencode/skills/engineering-audit/SKILL.md`

```bash
curl -fsSL --create-dirs -o ~/.config/opencode/skills/engineering-audit/SKILL.md https://raw.githubusercontent.com/SamyShaawat/engineering-audit-skill/v1.2.0/engineering-audit/SKILL.md
```

Run it with `@engineering-audit`.

### Any other agent

If the agent reads `SKILL.md` files, use the directory its documentation gives. Many read `.agents/skills/` inside a project. From the project root:

```bash
curl -fsSL --create-dirs -o .agents/skills/engineering-audit/SKILL.md https://raw.githubusercontent.com/SamyShaawat/engineering-audit-skill/v1.2.0/engineering-audit/SKILL.md
```

If it has no skill support, run the same command and tell the agent: "Read `.agents/skills/engineering-audit/SKILL.md` and follow it."

## Use

Open the project you want to audit and ask:

```
Audit this codebase.
```

By default the audit only reads. It does not edit files, install dependencies or run the project. The reply has two parts:

1. A table with one row per checklist item. **ADD** means the project needs something it lacks. **NOT NEEDED** means it is handled, or cannot apply, and the row names the code or fact that shows it. Size is the size of the change: **S** is one or two files, **M** is several files or a new test setup, **L** means converting existing data or changing most routes.
2. The ADD items, ordered by risk rather than size: what can leak data, lose money or take the service down comes first.

If the agent did not read the whole repository, or you limited the audit, the report ends with what it covered and what it skipped.

To fix an item, name it:

```
Fix item 5.
```

This creates a branch, makes the smallest change that closes the gap, reviews it, adds tests that fail without it, commits and opens a pull request. It does one item per pull request and refuses to combine several. It does not merge.

For a full example, see [`examples/`](examples/): a small app with deliberate flaws and the unedited report the skill produced for it.

### Options

Ask for these in plain words:

| Ask | Result |
|---|---|
| `Audit only security and data.` | Only those rows. Areas: security, data, reliability, operations, quality. Row numbers work too. |
| `Show the top 10 only.` | The full table, then the 10 highest-risk items. Ask for more to continue. |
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
- **Verdicts can still be wrong.** The skill tries to disprove each verdict and rechecks each citation before reporting, and marks what it cannot settle as "Unconfirmed". This lowers the error rate but does not remove it, so read the cited line before acting.
- **Your agent's model provider receives the code the agent reads.** Secret values are filtered out, though a filter can miss one, and you can leave paths out. To keep all code on your machine, use an agent that can run a local model, such as OpenCode. Smaller models will make more mistakes.

## Update and uninstall

To update, run the install command again with a newer release tag in the URL. Releases are listed in [`CHANGELOG.md`](CHANGELOG.md).

To uninstall, delete the `engineering-audit` directory the command created, such as `rm -r ~/.claude/skills/engineering-audit`.

## License

[MIT](LICENSE)
