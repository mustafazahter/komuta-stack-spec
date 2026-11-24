# .claude/skills/

Shared stack skills vendored from komuta-stack-kit (add-tool, add-hook, add-bridge, emit-event, add-mcp-client, deploy-to-komuta, validate-stack). Add stack-specific skills next to them.
Refresh with `scripts/sync-kit.sh <this-repo> --skills` run in the kit repo (existing folders are kept).

Each skill is a `.claude/skills/<name>/SKILL.md` file (frontmatter: `name`, `description`). Short, one job,
containing only commands that were run and verified. The shared skills come from the kit; stack-specific ones are added here.
