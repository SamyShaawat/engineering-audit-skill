# engineering-audit

A skill for AI coding agents that audits an existing codebase against 35 checklist items covering 107 engineering topics, from authorisation and secrets to backups and CI. Each item gets one verdict, ADD or NOT NEEDED, with the file, route or config that supports it. Each ADD item then becomes its own pull request: plan, implement, review, test, finalize.

Author: Samy Mostafa Shaawat

## Install

The skill is one file, `engineering-audit/SKILL.md`. Each command below downloads it to the directory the agent reads, for use in all your projects. Run the same command to update.

### Claude Code

File: `~/.claude/skills/engineering-audit/SKILL.md`

```bash
curl -fsSL --create-dirs -o ~/.claude/skills/engineering-audit/SKILL.md https://raw.githubusercontent.com/SamyShaawat/engineering-audit-skill/dev/engineering-audit/SKILL.md
```

Run it with `/engineering-audit`.

### Codex

File: `~/.agents/skills/engineering-audit/SKILL.md`

```bash
curl -fsSL --create-dirs -o ~/.agents/skills/engineering-audit/SKILL.md https://raw.githubusercontent.com/SamyShaawat/engineering-audit-skill/dev/engineering-audit/SKILL.md
```

Run it with `$engineering-audit`.

### Cursor

File: `~/.cursor/skills/engineering-audit/SKILL.md`

```bash
curl -fsSL --create-dirs -o ~/.cursor/skills/engineering-audit/SKILL.md https://raw.githubusercontent.com/SamyShaawat/engineering-audit-skill/dev/engineering-audit/SKILL.md
```

Type `/` in the agent chat and choose `engineering-audit`.

### OpenCode

File: `~/.config/opencode/skills/engineering-audit/SKILL.md`

```bash
curl -fsSL --create-dirs -o ~/.config/opencode/skills/engineering-audit/SKILL.md https://raw.githubusercontent.com/SamyShaawat/engineering-audit-skill/dev/engineering-audit/SKILL.md
```

Run it with `@engineering-audit`.

### Any other agent

If the agent reads `SKILL.md` files, use the directory its documentation gives. Many read `.agents/skills/` inside a project. From the project root:

```bash
curl -fsSL --create-dirs -o .agents/skills/engineering-audit/SKILL.md https://raw.githubusercontent.com/SamyShaawat/engineering-audit-skill/dev/engineering-audit/SKILL.md
```

If it has no skill support, run the same command and tell the agent: "Read `.agents/skills/engineering-audit/SKILL.md` and follow it."

## Use

Open the project you want to audit and ask:

```
Audit this codebase.
```

Then pick an item from the report:

```
Fix item 5.
```

The audit changes no files.
