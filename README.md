<p>
  <a href="https://tehtu.com">
    <img src="plugins/tehtu-accounts/assets/icon.png" alt="Tehtu Accounts" width="64" height="64">
  </a>
</p>

# Tehtu Plugins

Official AI agent plugin marketplace and MCP configuration repository for
**Tehtu Accounts** ([tehtu.com](https://tehtu.com) · [app](https://tehtu.app) · [docs](https://docs.tehtu.com)),
operated by OÜ HMB tech. Works across Claude, OpenAI Codex, Google Antigravity,
Cursor, Grok Build, Gemini CLI, VS Code / GitHub Copilot, OpenCode, Cline, and
generic Streamable HTTP MCP clients using one hosted MCP endpoint
(`https://tehtu.app/mcp`) and one shared `plugins/tehtu-accounts/skills/`
directory.

> [!IMPORTANT]
> Review previews, VAT rates, and accounting details before confirming any
> write or email send. Tehtu Accounts never initiates bank transfers through
> the connector. See the [Tehtu Privacy Policy](https://tehtu.com/privacy) and
> [Terms of Service](https://tehtu.com/terms).

## Plugins

| Plugin | Description | Version |
| --- | --- | --- |
| [**tehtu-accounts**](plugins/tehtu-accounts) | Estonian bookkeeping in Tehtu Accounts: company setup, bookkeeping migration, live and snapshot financial reports, draft invoices, offers, bank matching, expenses, KMD VAT return checks, and connector feedback. | See `plugin.json` |

## Installation

### Claude Code (one-step install)

```text
/plugin install tehtu-accounts --marketplace tehtu/plugins
```

Or from your terminal:

```sh
claude plugin marketplace add tehtu/plugins
claude plugin install tehtu-accounts@tehtu
```

Verify installation:

```sh
claude plugin list
```

Update to the latest version:

```sh
claude plugin marketplace update tehtu
```

### Claude Desktop / Cowork

Open **Cowork → Customize → Plugins**, add the `tehtu/plugins` marketplace,
enable **Tehtu Accounts**, and start a new conversation. See
[plugins/tehtu-accounts/SETUP.md](plugins/tehtu-accounts/SETUP.md) for single-connection
rules, available `/` commands, and live report Artifact prerequisites.

### OpenAI Codex CLI

```sh
codex plugin marketplace add tehtu/plugins
codex plugin add tehtu-accounts@tehtu
codex mcp login tehtu-accounts
```

`codex plugin add` registers the bundled `tehtu-accounts` MCP server without
signing in; run `codex mcp login tehtu-accounts` (or `/mcp login tehtu-accounts`
inside Codex) to complete browser OAuth with Tehtu, and select skills via
`/skills` or `$tehtu-accounts:<skill>`.

Update to the latest version:

```sh
codex plugin marketplace upgrade tehtu
```

Use one Tehtu connection: do not keep both the plugin connector and a manual
`codex mcp add tehtu` connection at the same time.

### Google Antigravity (AGY)

```sh
agy plugin install https://github.com/tehtu/plugins/tree/main/plugins/tehtu-accounts
```

After installing, open **Settings → Customizations → Installed MCP Servers**
and click **Authenticate** next to `tehtu` to complete browser OAuth with
Tehtu. Use one Tehtu connection: do not keep a duplicate manual entry for
`https://tehtu.app/mcp` in `~/.gemini/config/mcp_config.json` alongside the
plugin.

### Cursor & Grok Build

Add `tehtu/plugins` as a plugin marketplace (discovered via
`.cursor-plugin/marketplace.json` and `.agents/plugins/marketplace.json`) and
install **Tehtu Accounts** (`plugins/tehtu-accounts/.cursor-plugin/plugin.json`).

- **OAuth:** After enabling the plugin, trigger browser OAuth for the bundled
  `tehtu-accounts` MCP server (`https://tehtu.app/mcp`) from the MCP settings
  panel.
- **Skills:** All ten shared skills under `plugins/tehtu-accounts/skills/` are
  loaded automatically via `.cursor-plugin/plugin.json` (`"skills": "./skills/"`).
- **Single-connection rule:** Do not register a duplicate manual
  `https://tehtu.app/mcp` entry in `.cursor/mcp.json` or global MCP settings
  alongside the plugin.
- **Reports:** Live report Artifacts (`references/live-report-template.md`)
  automatically fall back to static HTML snapshots
  (`references/report-snapshot-template.md`) or Markdown tables.

### Gemini CLI

Install from a local checkout (or link for development) so Gemini CLI loads
`plugins/tehtu-accounts/gemini-extension.json` (`httpUrl: "https://tehtu.app/mcp"`)
and automatically discovers `plugins/tehtu-accounts/skills/`:

```sh
git clone https://github.com/tehtu/plugins.git
gemini extensions install ./plugins/plugins/tehtu-accounts
```

- **OAuth:** Run `/mcp auth tehtu-accounts` inside Gemini CLI to complete
  browser OAuth with Tehtu.
- **Skills:** Gemini CLI automatically discovers all ten `SKILL.md` files under
  `plugins/tehtu-accounts/skills/`.
- **Single-connection rule:** Do not keep a duplicate manual `https://tehtu.app/mcp`
  entry in `~/.gemini/settings.json` alongside the extension.
- **Reports:** Live report Artifacts fall back automatically to static HTML
  snapshots or Markdown tables.

### VS Code & GitHub Copilot

**Option A — Agent Plugins (recommended):** Add `tehtu/plugins` in VS Code
Agent Plugins settings (`chat.pluginLocations` / marketplace discovery via
`.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json`, or
`.cursor-plugin/marketplace.json`) to install the plugin, MCP server, and
shared `skills/` together.

**Option B — Workspace `.vscode/mcp.json`:** Copy
[`templates/vscode/mcp.json`](templates/vscode/mcp.json) to `.vscode/mcp.json`:

```json
{
  "servers": {
    "tehtu-accounts": {
      "type": "http",
      "url": "https://tehtu.app/mcp"
    }
  }
}
```

- **OAuth:** Click **Start** on `tehtu-accounts` in `.vscode/mcp.json` (or run
  **MCP: List Servers**) and complete browser OAuth when prompted.
- **Skills:** When using `.vscode/mcp.json` without Agent Plugins, point your
  workspace skills setting at `plugins/tehtu-accounts/skills/`.
- **Single-connection rule:** Do not enable both the Agent Plugin connector and
  a manual `.vscode/mcp.json` / user-level `https://tehtu.app/mcp` entry.
- **Reports:** Live report Artifacts fall back automatically to static HTML
  snapshots or Markdown tables.

### OpenCode

Copy [`templates/opencode/opencode.json`](templates/opencode/opencode.json)
(or merge the `mcp` block into your project/global `opencode.json`):

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "tehtu-accounts": {
      "type": "remote",
      "url": "https://tehtu.app/mcp",
      "enabled": true,
      "oauth": {}
    }
  }
}
```

- **OAuth:** Run `opencode mcp auth tehtu-accounts` to complete browser OAuth.
- **Skills:** Load the shared `plugins/tehtu-accounts/skills/` directory via
  OpenCode's skill paths (for example copying or symlinking into
  `.opencode/skills/`).
- **Single-connection rule:** Register `https://tehtu.app/mcp` only once
  (either in project `opencode.json` or global config, not both).
- **Reports:** Live report Artifacts fall back automatically to static HTML
  snapshots or Markdown tables.

### Cline

Copy [`templates/cline/cline_mcp_settings.json`](templates/cline/cline_mcp_settings.json)
(or merge into Cline's MCP Servers configuration):

```json
{
  "mcpServers": {
    "tehtu-accounts": {
      "type": "streamableHttp",
      "url": "https://tehtu.app/mcp",
      "disabled": false
    }
  }
}
```

- **OAuth:** Save the config in Cline's **MCP Servers** panel and complete the
  browser OAuth prompt when Cline connects to `https://tehtu.app/mcp`.
- **Skills:** Point Cline's skills/rules loader at
  `plugins/tehtu-accounts/skills/` (all ten `SKILL.md` files).
- **Single-connection rule:** Do not register a second `https://tehtu.app/mcp`
  server entry in Cline.
- **Reports:** Live report Artifacts fall back automatically to static HTML
  snapshots or Markdown tables.

### Generic Streamable HTTP MCP clients

Any MCP client that supports Streamable HTTP and OAuth 2.1 can connect directly
to:

- **Endpoint:** `https://tehtu.app/mcp`
- **Transport:** Streamable HTTP (`type: "http"` or `"streamableHttp"`)
- **Authentication:** Browser OAuth (or `tehtu auth device --mcp` for headless
  / SSH environments; see [plugins/tehtu-accounts/SETUP.md](plugins/tehtu-accounts/SETUP.md))
- **Shared skills:** Point your client's `SKILL.md` loader at
  `plugins/tehtu-accounts/skills/` so all confirmation and accounting guardrails
  apply.
- **Single-connection rule:** Register `https://tehtu.app/mcp` only once per
  client so tools are not duplicated.
- **Reports:** Non-Claude clients automatically fall back from live report
  Artifacts (`references/live-report-template.md`) to static HTML snapshots
  (`references/report-snapshot-template.md`) or Markdown tables.

## Maintaining manifests

All harness plugin manifests and MCP configuration templates are generated from
a single canonical metadata file at the repository root:

- **Canonical metadata:** [`plugin-metadata.json`](plugin-metadata.json)
- **Generator & parity validator:** [`scripts/generate_manifests.py`](scripts/generate_manifests.py)

After editing `plugin-metadata.json` (for example, bumping `plugin.version` or
updating descriptions and links), regenerate and verify parity:

```sh
python3 scripts/generate_manifests.py
python3 scripts/generate_manifests.py --check
```

CI runs `python3 scripts/generate_manifests.py --check` on every pull request
and fails if any manifest drifts from `plugin-metadata.json` or violates schema
or bundle hygiene rules.

## Documentation and Links

- **Tehtu website and app:** [tehtu.com](https://tehtu.com) · [Sign up / Sign in](https://tehtu.app/login?register=1)
- **Plugin setup guide:** [plugins/tehtu-accounts/SETUP.md](plugins/tehtu-accounts/SETUP.md) · [Plugin README](plugins/tehtu-accounts/README.md)
- **AI assistant guide:** [docs.tehtu.com/CLAUDE_GUIDE](https://docs.tehtu.com/CLAUDE_GUIDE) ([Estonian](https://docs.tehtu.com/et/CLAUDE_GUIDE))
- **MCP tools reference:** [docs.tehtu.com/MCP_TOOLS](https://docs.tehtu.com/MCP_TOOLS) ([Estonian](https://docs.tehtu.com/et/MCP_TOOLS))
- **Getting started with an AI agent:** [docs.tehtu.com/GETTING_STARTED](https://docs.tehtu.com/GETTING_STARTED) ([Estonian](https://docs.tehtu.com/et/GETTING_STARTED))
- **Accounting recipes:** [docs.tehtu.com/RECIPES](https://docs.tehtu.com/RECIPES) ([Estonian](https://docs.tehtu.com/et/RECIPES))
- **Tehtu CLI and Accounts API:** [Install Tehtu CLI](https://docs.tehtu.com/CLI_INSTALL) ([Estonian](https://docs.tehtu.com/et/CLI_INSTALL)) · [Accounts API](https://docs.tehtu.com/ACCOUNTS_API) ([Estonian](https://docs.tehtu.com/et/ACCOUNTS_API))
- **Support and legal:** [FAQ](https://docs.tehtu.com/FAQ) (`support@tehtu.app`) · [Privacy Policy](https://tehtu.com/privacy) · [Terms of Service](https://tehtu.com/terms)

## License

Proprietary software of OÜ HMB tech. See [LICENSE](LICENSE).
