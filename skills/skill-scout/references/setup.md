# Manual first-time setup

For an explicit request to set up both skills or Skill Manager, delegate the setup to the trusted installed Skill Index if available. Follow its setup guide in this same task, including its create-only registry step and one combined manual block. Do not duplicate its work. If Index is missing, untrusted or unavailable, explain that the registry was skipped and show only the Scout block. A preview or request for copy text only never authorizes a write.

Scout-only setup is opt-in and read-only. Only respond to a direct setup request. Never start a wizard on installation, ordinary use or a quoted example. Do not edit or create instruction files, a registry, settings, backups or completion markers. Do not ask for edit permission or offer automatic setup, even when the user asks for the default method. Provide the text for the user to paste manually or let them skip it. No network, installs or scripts are needed.

1. Use the current request and trusted inventory to determine the active agent and intended skills. Use the combined block only for both skills. For Skill Scout alone use the single-skill block. If unsure, give just the block for this skill. No other skill is required.
2. Tell the user to paste the selected block **once at the end** of the active personal instructions file. For Codex this is normally `~/.codex/AGENTS.md` under the active CODEX_HOME. For Claude Code it is normally `~/.claude/CLAUDE.md` under the active Claude profile. Respect custom profile paths. For other agents use only a verified personal instructions location. If unavailable, give the text inline for session use. Do not guess paths.
3. Return exactly one matching fenced block below verbatim. If they already have a Skill Manager section, tell them to keep it and manually merge only missing, nonconflicting bullets. Do not repeat the heading in that case. If nothing is missing, simply say to skip setup. Preserve their existing instructions.
4. They may skip pasting entirely and invoke either installed skill directly. To verify, suggest a fresh session with a local-only comparison or inventory preview. Do not claim automatic invocation is guaranteed. Skill Scout alone never creates a registry.

## Both skills

```markdown
## Skill Manager
- Use `skill-scout` to compare relevant skills before work, following its mode. In Manual mode, wait for an explicit call. Check security, privacy and installed overlap before reporting external options. Show all same-name sources and wait for a choice. Never download or install through Scout.
- Use `skill-index` for inventory, security reviews, conflicts and authorized skill changes. Report security and installed overlap first. Ask which same-name source is intended. Require explicit approval after the report before any new download or installation. Disable optional telemetry and verify opt-outs during authorized installs and updates. Maintain an approved registry after verified changes. Never remove or replace a skill without permission.
- Respect existing project rules, explicit-only skills and permissions. Never edit my instruction files as part of Skill Manager setup.
```

## Skill Scout only

```markdown
## Skill Manager
- Use `skill-scout` to compare relevant skills before work, following its mode. In Manual mode, wait for an explicit call. Check security, privacy and installed overlap before reporting external options. Show all same-name sources and wait for a choice. Never download or install through Scout.
- Respect existing project rules, explicit-only skills and permissions. Never edit my instruction files as part of Skill Manager setup.
```
