# AGENTS.md

Instructions for coding agents working in this repository. They are kept in one
place and shared by every agent, so this file only says where to look.

**Before changing anything, read:**

1. [`CLAUDE.md`](CLAUDE.md) — how the library is built: commands, architecture,
   coding standards and the checks to run. It applies to every agent, not only
   to Claude.
2. [`CONTRIBUTING.md`](CONTRIBUTING.md) — how work moves forward: issues,
   branches, commits, pull requests and releases.

## Skills

Step-by-step procedures live in [`.claude/skills/`](.claude/skills/), in the open
[Agent Skills](https://agentskills.io) format. `.agents/skills/` links to the
same folders, for the agents that look there.

If your tool does not load skills by itself, read the `description` at the top of
each `.claude/skills/*/SKILL.md` and follow the ones that match the task. Every
commit follows `cyhole-git-commit-convention`; every issue, branch and pull
request follows `cyhole-contributing-workflow`.

## Changing these files

Edit `CLAUDE.md` and `.claude/skills/`, never a copy. A new skill needs a link:

```bash
ln -s ../../.claude/skills/<name> .agents/skills/<name>
```
