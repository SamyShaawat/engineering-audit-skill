# engineering-audit

[![Release](https://img.shields.io/github/v/release/SamyShaawat/engineering-audit-skill?color=1F5246)](https://github.com/SamyShaawat/engineering-audit-skill/releases)
[![License](https://img.shields.io/github/license/SamyShaawat/engineering-audit-skill?color=1F5246)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-FF8B3D)](#claude-code)
[![Checklist](https://img.shields.io/badge/checklist-35_items,_107_topics-1F5246)](engineering-audit/SKILL.md#checklist)

A skill for AI coding agents that audits an existing codebase against 35 checklist items covering 107 engineering topics, from authorisation and secrets to backups and CI. Each item gets one verdict, ADD or NOT NEEDED, with the file, route or config that supports it. Each ADD item then becomes its own pull request: plan, implement, review, test, finalize.

Author: Samy Mostafa Shaawat

## Install

The skill is one file, `engineering-audit/SKILL.md`. Each command below downloads release `v1.1.1` to the directory the agent reads, for use in all your projects.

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
curl -fsSL --create-dirs -o ~/.claude/skills/engineering-audit/SKILL.md https://raw.githubusercontent.com/SamyShaawat/engineering-audit-skill/v1.1.1/engineering-audit/SKILL.md
```

Run it with `/engineering-audit`.

### Codex

File: `~/.agents/skills/engineering-audit/SKILL.md`

```bash
curl -fsSL --create-dirs -o ~/.agents/skills/engineering-audit/SKILL.md https://raw.githubusercontent.com/SamyShaawat/engineering-audit-skill/v1.1.1/engineering-audit/SKILL.md
```

Run it with `$engineering-audit`.

### Cursor

File: `~/.cursor/skills/engineering-audit/SKILL.md`

```bash
curl -fsSL --create-dirs -o ~/.cursor/skills/engineering-audit/SKILL.md https://raw.githubusercontent.com/SamyShaawat/engineering-audit-skill/v1.1.1/engineering-audit/SKILL.md
```

Type `/` in the agent chat and choose `engineering-audit`.

### OpenCode

File: `~/.config/opencode/skills/engineering-audit/SKILL.md`

```bash
curl -fsSL --create-dirs -o ~/.config/opencode/skills/engineering-audit/SKILL.md https://raw.githubusercontent.com/SamyShaawat/engineering-audit-skill/v1.1.1/engineering-audit/SKILL.md
```

Run it with `@engineering-audit`.

### Any other agent

If the agent reads `SKILL.md` files, use the directory its documentation gives. Many read `.agents/skills/` inside a project. From the project root:

```bash
curl -fsSL --create-dirs -o .agents/skills/engineering-audit/SKILL.md https://raw.githubusercontent.com/SamyShaawat/engineering-audit-skill/v1.1.1/engineering-audit/SKILL.md
```

If it has no skill support, run the same command and tell the agent: "Read `.agents/skills/engineering-audit/SKILL.md` and follow it."

## Use

Open the project you want to audit and ask:

```
Audit this codebase.
```

The audit only reads. It does not edit files, install dependencies or run the project. The reply has two parts:

1. A table with one row per checklist item. **ADD** means the project needs something it lacks. **NOT NEEDED** means it is handled, or cannot apply, and the row names the code or fact that shows it. Size is the size of the change: **S** is one or two files, **M** is several files or a new test setup, **L** means converting existing data or changing most routes.
2. The ADD items, ordered by risk rather than size: what can leak data, lose money or take the service down comes first.

If the agent could not read the whole repository, the report ends with what it covered and what it skipped.

To fix an item, name it:

```
Fix item 5.
```

This creates a branch, makes the smallest change that closes the gap, reviews it, adds tests that fail without it, commits and opens a pull request. It does one item per pull request and refuses to combine several. It does not merge.

For a full example, see [`examples/`](examples/): a small app with deliberate flaws and the unedited report the skill produced for it.

## Limitations

- It reads code. It does not test a running system and does not replace a penetration test.
- Things that live outside the repository, such as backups, branch protection or cloud settings, are marked ADD unless the repository shows evidence of them. If you have them elsewhere, the row tells you what to document.
- Verdicts come from a language model and can be wrong. Each row cites `file:line`; check it before acting.
- Secret values are never printed. The agent still reads your code and sends it to its model provider, as with any other task.
- On a large project the report can be long. Use the risk order to decide what to fix first.

## Update and uninstall

To update, run the install command again with a newer release tag in the URL. Releases are listed in [`CHANGELOG.md`](CHANGELOG.md).

To uninstall, delete the `engineering-audit` directory the command created, such as `rm -r ~/.claude/skills/engineering-audit`.

## License

[MIT](LICENSE)
