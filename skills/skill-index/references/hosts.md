# Choose the active agent and scope

Use the host's available skill list, discovery tools or skill picker first. Confirm the trusted profile and any overrides. Never load a different agent's inventory just because a path exists. Use supplied metadata only if the host offers no inventory. Label missing information, including disabled state and activation, as unknown.

The paths below are defaults. The registry is an optional Skill Manager catalogue, separate from native agent configuration. Preserve an existing approved location. An explicit setup request that includes Skill Index authorizes creation of a missing registry in the trusted active profile. Keep the existing location when one exists. If unsure, give an inline preview. Instructions always remain manual. Do not mix agents, profiles or projects.

| Active host | Personal skills | Proposed registry | Manual paste destination |
| --- | --- | --- | --- |
| Codex | `~/.agents/skills/` | `$CODEX_HOME/SKILL-REGISTRY.md`, default `~/.codex/SKILL-REGISTRY.md` | `AGENTS.md` in the active Codex home |
| Claude Code | `~/.claude/skills/` | `~/.claude/SKILL-REGISTRY.md` | `~/.claude/CLAUDE.md`. Respect CLAUDE_CONFIG_DIR for custom profiles. |
| Grok Build CLI | `~/.grok/skills/` or shared `~/.agents/skills/` | `~/.grok/SKILL-REGISTRY.md` | Only a verified user instruction location, otherwise inline |
| Hermes Agent | `~/.hermes/skills/` | `~/.hermes/SKILL-REGISTRY.md` | Use the active Hermes profile. Offer inline text by default. |
| Other hosts | Confirm the native skill location and scope | User-approved file outside skill discovery, or inline | Never guess the filename |

For Hermes prefer `skills_list` and `skill_view` for discovery and supporting documents if available. Only Codex may use the optional Codex app-server helper. For every other host, use native discovery or compare user-provided information and skip Codex commands. Never request another agent's credentials. For remote sessions check the remote environment separately.

When write access, trusted paths or safe rollback are unavailable, show suggested registration and setup text inline without applying it. If source verification cannot be completed, leave installations pending. In a chat without native skills these instructions are a manual checklist only.
