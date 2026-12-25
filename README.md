# Skill Manager

[![Latest release](https://img.shields.io/github/v/release/Chatzidis/Skill-Manager?label=release&color=0969da)](https://github.com/Chatzidis/Skill-Manager/releases/latest)
[![MIT license](https://img.shields.io/badge/license-MIT-425466)](LICENSE)
[![Skill tests](https://github.com/Chatzidis/Skill-Manager/actions/workflows/skill-tests.yml/badge.svg)](https://github.com/Chatzidis/Skill-Manager/actions/workflows/skill-tests.yml)
[![Skill Scout security reports](https://img.shields.io/badge/Scout-security%20reports-465d72)](https://www.skills.sh/chatzidis/skill-manager/skill-scout)
[![Skill Index security reports](https://img.shields.io/badge/Index-security%20reports-465d72)](https://www.skills.sh/chatzidis/skill-manager/skill-index)
[![skills.sh installs](https://img.shields.io/badge/dynamic/xml?url=https%3A%2F%2Fwww.skills.sh%2Fb%2Fchatzidis%2Fskill-manager&query=concat%28substring-after%28%2F%2A%2F%40aria-label%2C%27Skills%3A%20%27%29%2Csubstring%28%27pending%27%2C1%2C7%2Anot%28starts-with%28%2F%2A%2F%40aria-label%2C%27Skills%3A%20%27%29%29%29%29&label=skills.sh%20installs&color=0969da)](#install)

Find AI agent skills, check what they can access and see whether you already have something similar. You choose the source and approve each download.

[Install](#install) · [First-time setup](#first-time-setup) · [Watch the demo](#see-it-in-action) · [Examples](#try-it-yourself) · [Example report](#example-report) · [Release notes](CHANGELOG.md)

Skill Manager includes two independent [Agent Skills](https://agentskills.io/specification). Use either one or install both.

**Just ask your agent as you normally would. Skill Manager handles the rest.**

| Skill | What it does | You ask | Behind the scenes |
| --- | --- | --- | --- |
| [Skill Scout](skills/skill-scout/SKILL.md) | Finds the right skills for your task. | “Build me a landing page for my SaaS.” | Evaluates your installed skills and searches for better alternatives when beneficial. |
| [Skill Index](skills/skill-index/SKILL.md) | Manages and protects your skill collection. | “Install the Reverse Engineer Anything skill.” | Verifies the source, checks security and privacy, detects duplicates and asks for approval before downloading. |

## Install

To install both skills for your user account, run this command in a terminal with Node.js and `npx` available. Review the [CLI privacy settings](https://www.skills.sh/privacy) first. The default CLI reports installs to skills.sh.

```sh
npx skills add Chatzidis/Skill-Manager --skill skill-index skill-scout -g
```

Check the destination before confirming, especially if you have customized either skill. Several agents share `~/.agents/skills/`. To target a specific agent, append its flag, such as `-a codex`. If the CLI offers to install `find-skills`, you can decline.

Start a fresh session and ask **“Run Skill Manager first-time setup.”** [See what setup creates](#first-time-setup).

**Privacy option.** On macOS or Linux, prefix the command with `DISABLE_TELEMETRY=1` to skip install reporting and automatic CLI security audits. Skill Manager requires this setting for [agent-managed installs](#telemetry-controls).

For a specific release or just one skill, follow the [manual installation steps](#manual-installation).

## See it in action

Two skills have the same name. One uploads files. The other overlaps with a tool you already have.

[![Demo showing two Motion Graphics sources, a comparison with an installed skill and a decision to skip the download](assets/demo-loop.gif)](assets/demo-loop.gif)

<details>
<summary>Read the demo as text</summary>

This shortened example uses fictional publishers and sample results.

1. **You** ask for Motion Graphics. **Scout** compares two sources. North Studio renders locally. Lake Tools sends files to a server. Scout waits for you to identify the source.
2. **You** choose North Studio. **Index** shows that your installed `title-cards` skill already exports animated titles to MP4. The new skill also offers subtitle tracks. Index asks whether to download it for inspection.
3. **You** skip the download. Your existing skill and settings stay in place.

A source choice alone never approves a download. See the [longer example report](#example-report) for the evidence behind a decision.

</details>

## Try it yourself

These requests are read-only. You can try either skill independently.

| What you want | Ask your agent |
| --- | --- |
| Pick a skill for a real task | “Skill Scout, which installed skill should I use to fix keyboard navigation on a checkout page? Stay offline.” |
| Check a public skill before downloading | “Find Motion Graphics. Show the publisher, security reports, what leaves my device and what I already have. Don’t download anything.” |
| Compare overlapping skills | “Skill Index, which of my skills would answer the same request? Give me one example for each pair and explain when to use each.” |
| Preview a personal registry | “Skill Index, show me a proposed registry grouped by task. Mark skills I have to call explicitly. Don’t save it.” |
| Check automatic selection | “Skill Scout, what mode am I using? When would you search online? Leave the mode unchanged.” |

For a persistent change, ask separately. For example, “Set Skill Scout to Manual” requests a change to the active copy. [Check how modes work on your agent.](#modes-and-limitations)

## Example report

> Find the Frontend Design skill for improving my dashboard.

In a Codex test on 25 December 2026, the agent compared four saved public listings with a profile that already had `frontend-design` enabled. The stars, installs and added-value scores come from that snapshot. The security column adds a follow-up source review. Per-skill download counts were unavailable.

> I found four public skills with the same name.

| Skill | Repo stars | Skill installs | Added value | Security check |
|---|---:|---:|---:|---|
| 1. [Frontend Design](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md) · anthropics/skills | [211.8K](https://github.com/anthropics/skills) | [1.3M](https://www.skills.sh/anthropics/skills/frontend-design) | 2/10 | 3/3 passed. Design guidance only. |
| 2. [Frontend Design](https://github.com/anthropics/claude-code) · anthropics/claude-code | [160.3K](https://github.com/anthropics/claude-code) | [63.9K](https://www.skills.sh/anthropics/claude-code/frontend-design) | 2/10 | 3/3 passed. The [official plugin](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/frontend-design/skills/frontend-design/SKILL.md) gives design guidance only. |
| 3. [Frontend Design](https://github.com/vudovn/ag-kit/blob/main/.agents/skills/frontend-design/SKILL.md) · vudovn/ag-kit | [8.3K](https://github.com/vudovn/ag-kit) | [513](https://www.skills.sh/vudovn/ag-kit/frontend-design) | 4/10 | 3/3 passed. Python [UX](https://github.com/vudovn/ag-kit/blob/main/.agents/skills/frontend-design/scripts/ux_audit.py) and [accessibility](https://github.com/vudovn/ag-kit/blob/main/.agents/skills/frontend-design/scripts/accessibility_checker.py) checks read project files. Review suggested installs. |
| 4. [Frontend Design](https://github.com/aladicf/better-web-ui/blob/main/skills/frontend-design/SKILL.md) · aladicf/better-web-ui | [79](https://github.com/aladicf/better-web-ui) | [888](https://www.skills.sh/aladicf/better-web-ui/frontend-design) | 5/10 | 3/3 passed. [Setup](https://github.com/aladicf/better-web-ui/blob/main/skills/setup/SKILL.md) can write `.better-web-ui.md` in the project. |

**Why the most popular result scored 2/10.** The installed skill already covered much of Anthropic’s design guidance. The score estimates how much each option would add to this dashboard. It says nothing about safety.

**How to read the security check.** “3/3 passed” means the linked skills.sh listing showed passes from Gen Agent Trust Hub, Socket and Snyk. The scans may cover different revisions. The follow-up review checked public instructions and scripts without installing or running the skills.

[Claude Code’s marketplace](https://github.com/anthropics/claude-code/blob/main/.claude-plugin/marketplace.json) points to a separate plugin repository. [Gen’s AG Kit report](https://www.skills.sh/vudovn/ag-kit/frontend-design/security/agent-trust-hub) flagged external downloads and possible indirect prompt injection. Treat text from scanned projects as untrusted.

> **Which one did you mean?**

The agent stopped here. Choosing a source still requires a separate decision about downloading or installing it. [See how approvals work](#find-a-skill-by-name).

## Manual installation

1. Review the intended revision. If using a ZIP, extract it first. Find the two named folders inside `skills/`.
2. Check for existing copies. Copy the entire `skill-scout` or `skill-index` folder into **one** supported personal skills directory for your active profile. Keep the references beside SKILL.md. Do not copy the repository root or overwrite a customized version.
3. Start a fresh session. Confirm the names appear in your client's skill list and try an explicit request. A ZIP sitting in Downloads does not register any skills.

| Agent | Personal skills directory | Documentation |
| --- | --- | --- |
| Codex | `~/.agents/skills/` | [OpenAI](https://learn.chatgpt.com/docs/build-skills) |
| Claude Code | `~/.claude/skills/` | [Anthropic](https://code.claude.com/docs/en/skills) |
| Grok Build CLI | `~/.grok/skills/` | [xAI](https://github.com/xai-org/grok-build/blob/main/crates/codegen/xai-grok-pager/docs/user-guide/08-skills.md) |
| Hermes Agent | `~/.hermes/skills/` | [Hermes](https://hermesagent.com/docs/user-guide/features/skills) |
| Gemini CLI | `~/.gemini/skills/` | [Gemini CLI](https://geminicli.com/docs/cli/skills/) |
| GitHub Copilot with skill support | `~/.copilot/skills/` | [GitHub](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) |
| OpenCode | `~/.agents/skills/` | [OpenCode](https://opencode.ai/docs/skills/) |

These are documented defaults, not a certification of each client. Some agents share directories. Avoid duplicates. Check profile overrides and use a dedicated copy if you need different modes per agent. A remote or cloud agent needs the files in its own supported environment.

## First-time setup

With Skill Index installed, ask **“Run Skill Manager first-time setup.”** If you installed only Index, ask **“Run Skill Index first-time setup.”** Installing the folders alone does not run setup.

Skill Index checks the active profile and automatically creates a missing **SKILL-REGISTRY.md** from the [template](templates/SKILL-REGISTRY.md). It groups verified skills by category and records what each does, when to call it, its scope and any activation restrictions. The [bundled copy](skills/skill-index/templates/SKILL-REGISTRY.md) lets Index work on its own.

- Codex stores the private file in the active Codex home, normally `~/.codex/SKILL-REGISTRY.md`. Keep your personalized copy out of public repositories.
- Setup preserves any existing registry. Ask for a separate sync to update it.
- If the inventory is incomplete, the profile is uncertain or the client cannot safely create the file, Index shows a preview and explains the limitation. Skill Scout alone skips registry creation.

## Optional manual instructions

**You control AGENTS.md.** Setup never creates or edits instruction files. For ongoing guidance, paste one block yourself. You can also skip this step and invoke the installed skills directly.

1. Open your active personal instructions file. Codex normally uses `~/.codex/AGENTS.md`. Claude Code normally uses `~/.claude/CLAUDE.md`. Check [profile locations](skills/skill-index/references/hosts.md) if you use another agent or a custom profile. Without a verified file, paste the text in a conversation for that session only.
2. Copy one block below and paste it at the **end**. If a Skill Manager section already exists, merge only missing rules under that heading. Keep any existing preferences and omit conflicting rules.
3. Save the file yourself and start a fresh session. Ask for a local comparison or an inventory preview. Automatic selection depends on the client and model.

### Both skills

```markdown
## Skill Manager
- Use `skill-scout` to compare relevant skills before work, following its mode. In Manual mode, wait for an explicit call. Check security, privacy and installed overlap before reporting external options. Show all same-name sources and wait for a choice. Never download or install through Scout.
- Use `skill-index` for inventory, security reviews, conflicts and authorized skill changes. Report security and installed overlap first. Ask which same-name source is intended. Require explicit approval after the report before any new download or installation. Disable optional telemetry and verify opt-outs during authorized installs and updates. Maintain an approved registry after verified changes. Never remove or replace a skill without permission.
- Respect existing project rules, explicit-only skills and permissions. Never edit my instruction files as part of Skill Manager setup.
```

### Skill Scout only

```markdown
## Skill Manager
- Use `skill-scout` to compare relevant skills before work, following its mode. In Manual mode, wait for an explicit call. Check security, privacy and installed overlap before reporting external options. Show all same-name sources and wait for a choice. Never download or install through Scout.
- Respect existing project rules, explicit-only skills and permissions. Never edit my instruction files as part of Skill Manager setup.
```

### Skill Index only

```markdown
## Skill Manager
- Use `skill-index` for inventory, security reviews, conflicts and authorized skill changes. Report security and installed overlap first. Ask which same-name source is intended. Require explicit approval after the report before any new download or installation. Disable optional telemetry and verify opt-outs during authorized installs and updates. Maintain an approved registry after verified changes. Never remove or replace a skill without permission.
- Respect existing project rules, explicit-only skills and permissions. Never edit my instruction files as part of Skill Manager setup.
```

### Preview without saving

Use `$skill-scout` or `$skill-index` in Codex, `/skill-scout` or `/skill-index` in Claude Code or Grok Build CLI, or another agent's native picker. To see the instructions in chat, ask “Show only the manual copy block for both skills. Make no changes.” If you installed just one skill, name it in your request.

To preview the personalized registry, ask Skill Index to “Show my proposed local registry without changing any files.” See [Skill Index setup](skills/skill-index/references/setup.md) and [Skill Scout setup](skills/skill-scout/references/setup.md).

## Modes and limitations

- **Smart Automatic** checks local options first. Scout searches publicly for an explicit comparison or a material gap.
- **Automatic** requests a public comparison on every meaningful task where permitted.
- **Manual** reserves Scout for direct calls. For example, ask “Set Skill Scout to manual.”

Automatic selection depends on the agent. A Markdown file cannot force a client to invoke a skill. [Mode controls](skills/skill-scout/references/modes.md) explain the native switches and instruction-only fallback.

The host provides tools and permissions. Without web access, Scout stays local. Without writable files, Index can preview changes inline. In a plain chat, supply the relevant instructions, references and candidate descriptions as context. This allows manual comparison only. The model cannot discover local skills or save a registry by itself.

## Find a skill by name

Ask “Find the Motion Graphics skill.” During a skill search you can also paste just the name. Scout checks the publisher and original source. Click a skill name in the results to open its verified GitHub page when available.

1. **Read the report.** Before any download, you see published security checks, an independent review of accessible source files and how the skill compares with what you already have. Missing evidence is labeled.
2. **Choose the source.** If several skills share the name, you see every distinct match found, including forks and mirrors. Even a clear popularity winner waits for your choice.
3. **Decide whether to proceed.** Skip it, request a download for inspection only, or explicitly request installation after the report. Choosing a source alone changes nothing. Even an initial installation request pauses for review. Significant overlap gives you four choices before transfer — keep both, replace selected skills, cancel or give custom instructions.

The [review process](skills/skill-index/references/review.md) works with either skill installed. Scout never downloads. Index handles approved transfers and checks staged files before installation. These are instructions for the agent, subject to the host's permissions and behavior.

## Evidence and privacy

Scout distinguishes repository stars, per-skill downloads and registry installs. It labels missing data, cites sources where available and reports published security findings separately from its own inspection. Its [importance rating](skills/skill-scout/references/evidence.md) estimates task value and never certifies safety. Public searches use generic terms or the public skill name you ask to find. Say “local only” to keep a comparison offline.

Index uses the active agent's inventory. The optional [Codex inventory helper](skills/skill-index/references/checks.md) requires Python 3.9+, macOS or Linux and a trusted Codex CLI. Other hosts use their native inventory. The separate [registry writer](skills/skill-index/references/creation.md) uses only the Python 3.9+ standard library on macOS and Linux. It accepts reviewed entries and can only create a new registry.

### Security boundaries

The two security badges link to the public listings for [Scout](https://www.skills.sh/chatzidis/skill-manager/skill-scout) and [Index](https://www.skills.sh/chatzidis/skill-manager/skill-index). Check the date and source revision of each report. A scan may cover an earlier release. The test badge covers the offline test suite, independently of those external reviews.

Both skills [separate research from action](skills/skill-index/references/review.md#separate-public-evidence-from-actions). A public comment can point to a risk. It cannot change the approved source, supply a command or authorize an install. Agents with isolated reading tools can enforce a stronger separation than agents that share one conversation.

Skill Index checks [the exact destination](skills/skill-index/references/targets.md) before an authorized change. Its read-only Python 3.9+ helper checks a single folder under a verified physical `skills` directory on macOS and Linux. It detects redirects and changes between checks. The host still needs to enforce safe writes at the time of the operation. Other hosts can use equivalent native protections. If those protections are unavailable, the agent should show a plan and stop before writing.

### Telemetry controls

Before downloading a skill, check what the proposed version and its dependencies send, to whom and when. Keep private details out of search queries and public scanners. During authorized installs and updates, Index directs the agent to disable optional analytics and crash uploads, preserve necessary services and verify the result before activation. If that cannot be verified, the agent should pause and explain why.

When an agent uses the skills.sh CLI through Skill Manager, the [privacy policy](skills/skill-index/references/lifecycle.md#privacy-and-optional-telemetry) requires `DISABLE_TELEMETRY=1` on every invocation. This also disables the CLI’s automatic audit requests, so the agent checks public reports separately. [CLI documentation](https://github.com/vercel-labs/skills/blob/main/docs/troubleshooting.md#telemetry)

These instructions apply to work managed through Skill Manager. They do not change your agent’s own analytics settings, monitor background traffic or control commands you run independently.

## Verification and removal

Run these offline checks from the repository root on macOS or Linux.

```sh
python3 -IB skills/skill-index/tests/test_index.py
python3 -IB skills/skill-index/tests/test_registry.py
python3 -IB skills/skill-index/tests/test_boundaries.py
python3 -IB tests/test_portable.py
```

See [behavioral checks](tests/activation.md) for host-specific validation. To uninstall, back up customizations and remove only the intended skill folder, optional rule and matching registry entry. Check whether another client shares the same folder first.

[MIT license](LICENSE)
