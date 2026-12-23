<!-- mcp-name: io.github.vmware-skills/vmware-log-insight -->

MCP onboarding: [positioning, connections, safety and audit](https://github.com/vmware-skills/marketplace/blob/main/docs/mcp-guide.md).

# VMware-Log-Insight

<!-- weekly-highlights:2026-12-07:start -->
## This week — 7–13 December 2026

Based on main and published releases at the time of this update.

- No new runtime changes or GitHub release during 7–13 December. Existing log-query behavior is unchanged.
- The family release does not add new Log Insight APIs or platform compatibility evidence.

See [release notes](RELEASE_NOTES.md) for details.
<!-- weekly-highlights:2026-12-07:end -->

<a id="readme-overview"></a>

Search and correlate infrastructure logs without changing the source system.

English · [简体中文](https://github.com/vmware-skills/VMware-Log-Insight/blob/main/README-CN.md)

Community-maintained · MIT · Not an official VMware/Broadcom product.

[![24-second illustrative investigation demo](https://raw.githubusercontent.com/vmware-skills/marketplace/main/assets/demos/vmware-skills-en.gif)](https://github.com/vmware-skills/marketplace/releases/download/demos-2026-11-13-operations/vmware-skills-en.mp4)

Synthetic-data GIF; video includes redacted historical screenshots. [Download the AI-narrated family introduction (~3 min)](https://github.com/vmware-skills/marketplace/releases/download/demos-2026-11-13-operations/vmware-skills-en.mp4)

<a id="readme-capabilities-and-workflows"></a>

## Why use it?

- Search log events and discover fields.
- Aggregate results and inspect log spikes.
- Keep pagination and evidence limits visible.

<a id="readme-quick-start"></a>

## Get started

Install the published CLI and inspect its commands:

```sh
uv tool install vmware-log-insight==2.4.4
vmware-log-insight --help
```

Requires uv and Python >=3.10. Configure targets and credentials locally before remote queries. [Setup guide](https://github.com/vmware-skills/VMware-Log-Insight/blob/main/skills/vmware-log-insight/references/setup-guide.md).

One-click installs, after local setup: [Claude Desktop extension (.mcpb)](https://github.com/vmware-skills/VMware-Log-Insight/releases/download/v2.4.4/vmware-log-insight-2.4.4.mcpb) · [Install in VS Code](https://insiders.vscode.dev/redirect/mcp/install?name=vmware-log-insight&config=%7B%22type%22%3A%22stdio%22%2C%22command%22%3A%22uvx%22%2C%22args%22%3A%5B%22--from%22%2C%22vmware-log-insight%3D%3D2.4.4%22%2C%22vmware-log-insight-mcp%22%5D%7D). Both run the same pinned 2.4.4 server.

For agent-host installation, use the [setup guide](https://github.com/vmware-skills/VMware-Log-Insight/blob/main/skills/vmware-log-insight/references/setup-guide.md) and [Cursor, Codex, Gemini CLI, Cline and local-model examples](https://github.com/vmware-skills/marketplace/blob/main/docs/agent-hosts.md).

Choose a model with the [shared model-fit workflow](https://github.com/vmware-skills/marketplace/blob/main/model-fit/RUNNER.md): compare the same tasks, review quality and safety, then select the smallest tested passing configuration per task group; this is not a production guarantee.

<a id="readme-safety-and-audit"></a>

## Know the boundaries

Remote operations are read-only. Product versions and authentication contracts differ; current support and unverified Log Management 9.1 boundaries are documented.

<a id="readme-mcp-configuration"></a> <a id="readme-troubleshooting"></a> <a id="readme-reference"></a>

## Go deeper

- [Capabilities](https://github.com/vmware-skills/VMware-Log-Insight/blob/main/skills/vmware-log-insight/references/capabilities.md)
- [CLI reference](https://github.com/vmware-skills/VMware-Log-Insight/blob/main/skills/vmware-log-insight/references/cli-reference.md)
- [Agent guardrails](https://github.com/vmware-skills/VMware-Log-Insight/blob/main/skills/vmware-log-insight/references/agent-guardrails.md)
- [Detailed usage and architecture](https://github.com/vmware-skills/VMware-Log-Insight/blob/main/skills/vmware-log-insight/references/detailed-guide.md)
- [MCP launch configuration](https://github.com/vmware-skills/VMware-Log-Insight/blob/main/.mcp.json)
- [Canonical skill instructions](https://github.com/vmware-skills/VMware-Log-Insight/blob/main/skills/vmware-log-insight/SKILL.md)

<a id="readme-companion-skills"></a>

Part of [VMware Skills](https://github.com/vmware-skills/marketplace): 15 skills, 14 MCP servers and one shared Policy library. If it helps your work, star the family portal.

<a id="readme-license"></a>

[Issues and feedback](https://github.com/vmware-skills/VMware-Log-Insight/issues) · [MIT](https://opensource.org/license/mit/)

Testing: [local tests and validation boundaries](TESTING.md).
