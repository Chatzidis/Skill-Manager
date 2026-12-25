# Release notes

## v1.5.1

This update hardens both skills while keeping skill discovery, approval choices, registry setup and manual instructions available.

### Public reviews

Skill Scout and Skill Index separate public research from local decisions. They treat community comments as untrusted evidence, check suspicious claims against independent sources and pass along verified facts and unresolved concerns. A page cannot grant approval or redirect an install.

### Local changes

Skill Index includes a read-only Python checker for one skill folder on macOS and Linux. It checks paths, ownership, permissions and file types. A second check detects changes since review. Installation and removal still require authorization, a backup and safe operations from the host. The checker cannot lock a directory or enforce another tool’s actions.

Registry creation rejects duplicate fields, embedded link markup and unsafe templates. Inventory checks stop if the registry changes during reading. Skill Scout checks for redirected paths before saving an explicitly requested mode change.

### Updating

Back up any customizations. Update the complete folders you use, including their references and scripts. Start a new session and check that your agent discovers them. Existing registries and manual instruction blocks remain compatible.

The two skills retain their telemetry opt-out instructions. External audit results are independent and may reflect earlier revisions.

## v1.5.0

Skill Manager pairs **Skill Scout** for comparing skills with **Skill Index** for managing them. You can install either one separately.

### What you can do

- **Compare before installing.** See which skills you already have, what a new one adds and where it overlaps. Ask for a local-only comparison to keep the search offline.
- **Check the source.** If several publishers use the same name, the agent lists the matches it found and asks which one you meant. Selecting a source does not authorize a download.
- **Review the evidence.** See published security reports alongside the agent’s own source review. Results distinguish repository stars, skill installs and downloads, and flag missing information.
- **Control changes.** Approve downloads and installations after review. If skills overlap substantially, keep both, choose which to replace, cancel or give custom instructions.
- **Keep a private registry.** First-time setup creates a missing registry from the verified inventory and preserves an existing one. You decide whether to paste optional guidance into your instructions.

### Privacy and limits

During approved installs and updates, Skill Index directs the agent to disable optional telemetry and verify the result before activation. These safeguards depend on the agent’s tools and permissions. They cannot enforce network restrictions or guarantee a skill is safe.

### Get started

Copy the complete folders you want from `skills/` into your agent’s personal skills directory. Start a new session and check that your agent lists them. With both installed, ask **“Run Skill Manager first-time setup.”** The README covers setup for individual skills and other supported profiles.
