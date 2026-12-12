# Tehtu Accounts Setup Guide

Tehtu Accounts is a multi-harness skills plugin for AI coding assistants and
MCP clients. It bundles no local server, executable, or credentials: every
accounting tool is discovered from the hosted Tehtu Streamable HTTP MCP
connector at `https://tehtu.app/mcp` declared in `.mcp.json` (Claude, Codex,
Cursor, Grok Build, VS Code / GitHub Copilot), `mcp_config.json` (Antigravity),
and `gemini-extension.json` (Gemini CLI), or configured via the verified
templates under `templates/` (VS Code, OpenCode, Cline). Every harness loads
the same shared `plugins/tehtu-accounts/skills/` directory so all accounting
and human-in-the-loop confirmation guardrails remain identical.

## Install the plugin

### Claude Code (one-step install)

```text
/plugin install tehtu-accounts --marketplace tehtu/plugins
```

Or from your terminal:

```sh
claude plugin marketplace add tehtu/plugins
claude plugin install tehtu-accounts@tehtu
```

To test directly from a local checkout without installing:

```sh
claude --plugin-dir ./plugins/tehtu-accounts
```

### Claude Desktop / Cowork

Add the `tehtu/plugins` marketplace in **Cowork → Customize → Plugins**, enable
**Tehtu Accounts**, and start a **new** chat or Cowork task so the skills load.

### OpenAI Codex CLI

```sh
codex plugin marketplace add tehtu/plugins
codex plugin add tehtu-accounts@tehtu
codex mcp login tehtu-accounts
```

`codex plugin add` registers the bundled `tehtu-accounts` MCP server without
signing in; run `codex mcp login tehtu-accounts` (or `/mcp login tehtu-accounts`
inside a Codex session) to complete browser OAuth with Tehtu. Use one Tehtu
connection: do not keep both the plugin connector and a manual
`codex mcp add tehtu` connection at the same time.

In Codex, live report Artifacts (`references/live-report-template.md`, which
require claude.ai connector Artifacts) automatically fall back to static HTML
snapshots (`references/report-snapshot-template.md`) or Markdown tables.

### Google Antigravity (AGY)

Follow the [Google Antigravity setup guide](https://docs.tehtu.com/CLAUDE_GUIDE#google-antigravity)
to install this plugin from the `tehtu/plugins` repository.

After installing, open **Settings → Customizations → Installed MCP Servers**
(or **Additional Options (...) → MCP Servers**) and click **Authenticate** next
to `tehtu` to complete browser OAuth with Tehtu. Use one Tehtu connection: do
not keep a duplicate manual entry for `https://tehtu.app/mcp` in
`~/.gemini/config/mcp_config.json` alongside the plugin. In Antigravity, live
report Artifacts (`references/live-report-template.md`) fall back automatically
to static HTML snapshots (`references/report-snapshot-template.md`) or Markdown
tables.

### Cursor & Grok Build

Add the `tehtu/plugins` marketplace in Cursor or Grok Build (discovered via
`.cursor-plugin/marketplace.json` and `.agents/plugins/marketplace.json`) and
install **Tehtu Accounts** (`plugins/tehtu-accounts/.cursor-plugin/plugin.json`).

1. **Authenticate (OAuth):** Open MCP settings in Cursor or Grok Build and
   complete browser OAuth for the `tehtu-accounts` server
   (`https://tehtu.app/mcp`).
2. **Skills:** `.cursor-plugin/plugin.json` loads all ten shared skills from
   `plugins/tehtu-accounts/skills/` automatically. Invoke them by name or by
   asking naturally (for example, `onboard`, `create-reports`, `bank-matching`,
   or `tehtu-workflow`).
3. **Single-connection rule:** Do not register a duplicate manual
   `https://tehtu.app/mcp` entry in `.cursor/mcp.json` or global MCP settings
   alongside the plugin.
4. **Report Artifacts:** Live report Artifacts
   (`references/live-report-template.md`, which require claude.ai connector
   Artifacts) automatically fall back to static HTML snapshots
   (`references/report-snapshot-template.md`) or Markdown tables.

### Gemini CLI

Install the extension from a local checkout so Gemini CLI loads
`plugins/tehtu-accounts/gemini-extension.json` (`httpUrl: "https://tehtu.app/mcp"`)
alongside `plugins/tehtu-accounts/skills/`:

```sh
git clone https://github.com/tehtu/plugins.git
gemini extensions install ./plugins/plugins/tehtu-accounts
```

To test directly from a local checkout without copying:

```sh
gemini extensions link ./plugins/plugins/tehtu-accounts
```

1. **Authenticate (OAuth):** Inside Gemini CLI, run `/mcp auth tehtu-accounts`
   to complete browser OAuth with Tehtu.
2. **Skills:** Gemini CLI automatically discovers all ten `SKILL.md` skills
   under `plugins/tehtu-accounts/skills/`.
3. **Single-connection rule:** Do not keep a duplicate manual
   `https://tehtu.app/mcp` entry in `~/.gemini/settings.json` alongside the
   extension.
4. **Report Artifacts:** Live report Artifacts
   (`references/live-report-template.md`) fall back automatically to static
   HTML snapshots (`references/report-snapshot-template.md`) or Markdown tables.

### VS Code & GitHub Copilot

**Option A — Agent Plugins (recommended):** Add `tehtu/plugins` in VS Code
Agent Plugins (`chat.pluginLocations` or marketplace discovery via
`.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json`, or
`.cursor-plugin/marketplace.json`) so VS Code loads the plugin manifest,
`.mcp.json`, and `plugins/tehtu-accounts/skills/` together.

**Option B — Workspace `.vscode/mcp.json`:** Copy `templates/vscode/mcp.json`
from the repository root to `.vscode/mcp.json` in your workspace:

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

1. **Authenticate (OAuth):** Start the `tehtu-accounts` server in VS Code
   (**MCP: List Servers** or the CodeLens **Start** button in `.vscode/mcp.json`)
   and complete browser OAuth with Tehtu.
2. **Skills:** When using `.vscode/mcp.json` without Agent Plugins, add
   `plugins/tehtu-accounts/skills/` to your VS Code / Copilot skills directory
   so all ten `SKILL.md` workflows and confirmation guardrails load.
3. **Single-connection rule:** Do not keep both the Agent Plugin connector and
   a manual `.vscode/mcp.json` or user-level `https://tehtu.app/mcp` entry at
   the same time.
4. **Report Artifacts:** Live report Artifacts
   (`references/live-report-template.md`) fall back automatically to static
   HTML snapshots (`references/report-snapshot-template.md`) or Markdown tables.

### OpenCode

Copy `templates/opencode/opencode.json` from the repository root (or merge the
`mcp` entry into your project or global `opencode.json`):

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

1. **Authenticate (OAuth):** Run `opencode mcp auth tehtu-accounts` to complete
   browser OAuth with Tehtu.
2. **Skills:** Point OpenCode at the shared `plugins/tehtu-accounts/skills/`
   directory (for example by copying or symlinking the skill folders into
   `.opencode/skills/` or `~/.config/opencode/skills/`).
3. **Single-connection rule:** Do not register a duplicate
   `https://tehtu.app/mcp` entry across project and global `opencode.json`
   files.
4. **Report Artifacts:** Live report Artifacts
   (`references/live-report-template.md`) fall back automatically to static
   HTML snapshots (`references/report-snapshot-template.md`) or Markdown tables.

### Cline

Copy `templates/cline/cline_mcp_settings.json` from the repository root (or
merge the `tehtu-accounts` block into Cline's `cline_mcp_settings.json`):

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

1. **Authenticate (OAuth):** Save the configuration in Cline's **MCP Servers**
   panel and follow the browser OAuth prompt to sign in to Tehtu.
2. **Skills:** Load the shared `plugins/tehtu-accounts/skills/` directory in
   Cline so all ten `SKILL.md` bookkeeping workflows and approval checkpoints
   are active.
3. **Single-connection rule:** Do not register a second `https://tehtu.app/mcp`
   server entry in Cline.
4. **Report Artifacts:** Live report Artifacts
   (`references/live-report-template.md`) fall back automatically to static
   HTML snapshots (`references/report-snapshot-template.md`) or Markdown tables.

### Generic Streamable HTTP MCP clients

Any MCP client that supports Streamable HTTP and OAuth 2.1 can connect directly
to Tehtu Accounts without a local bridge or proxy:

- **Server URL:** `https://tehtu.app/mcp`
- **Transport:** Streamable HTTP
- **Authentication:** OAuth 2.1 browser flow (or `tehtu auth device --mcp` for
  headless / SSH environments; see below).
- **Skills:** Point your client's `SKILL.md` loader at
  `plugins/tehtu-accounts/skills/` so all ten shared skills and mandatory
  confirmation checkpoints (`prepare_invoice`, `create_invoice` with
  `confirmed=true`, `send_invoice_email` / `send_offer_email` with
  `preview_digest`) remain intact.
- **Single-connection rule:** Register `https://tehtu.app/mcp` only once per
  client so the assistant sees one clean set of Tehtu tools instead of
  duplicates.
- **Report Artifacts:** In all non-Claude clients, live report Artifacts
  (`references/live-report-template.md`) automatically fall back to static HTML
  snapshots (`references/report-snapshot-template.md`) or Markdown tables.

## Prerequisites

- A Tehtu account (open sign-up at `https://tehtu.app/login?register=1`) and
  membership in the Estonian company you work with.
- Permissions chosen when connecting Tehtu via OAuth:
  - **Read only** (`accounting:read`, default): read companies, invoices,
    offers, contacts, chart of accounts, balances, reports, setup status, and
    previews.
  - **Bookkeeping** (`accounting:write`): create/update draft invoices, offers,
    contacts, payments, purchase drafts, connector feedback, and enabled
    operational writes.
  - **Bookkeeping and company settings** (`accounting:admin`, owners/admins
    only): change company profile, VAT registration, accounting defaults,
    invoice settings, and bank accounts.
  - **Email sending** (`accounting:send`, optional checkbox): send invoice
    emails, reminders, and offer emails when enabled by the operator.

## Connect Tehtu once

Do not add a second manual MCP connection for `https://tehtu.app/mcp` alongside
the plugin's connector. If Tehtu Accounts is already connected manually under
**Settings → Connectors**, leave the plugin's connector row disconnected so
Claude sees one clean set of Tehtu tools instead of duplicates.

Each team member connects their own Tehtu account on their own seat. You can
change confirmation frequency (`always`, `external_only`, or `never`), toggle
email sending, or revoke access at any time in Tehtu under
**Settings → Account security → Connected apps**.

### Headless or SSH environments

If you work over SSH, inside a container, or on a machine without a local
browser callback, use Tehtu's browser-approved device-code sign-in at
`https://tehtu.app/connect/device`:

```sh
# Obtain an MCP OAuth token using the public tehtu-device client
tehtu auth device --mcp

# Or mint and save a scoped company API key for the Tehtu CLI
tehtu auth device
```

Both flows work with Google SSO, passkeys, email codes, and password + 2FA; see
[Headless and terminal device sign-in](https://docs.tehtu.com/CLAUDE_GUIDE#headless-and-terminal-device-sign-in)
and the [CLI install guide](https://docs.tehtu.com/CLI_INSTALL).

## Available commands and skills

Every supported harness loads the same ten shared `SKILL.md` skills from
`plugins/tehtu-accounts/skills/`. After installing and starting a **new**
conversation, invoke skills explicitly with `/tehtu-accounts:<skill>` in Claude
Code, pick them via `/skills` or `$tehtu-accounts:<skill>` in Codex CLI (for
example `$tehtu-accounts:configure` or `$tehtu-accounts:switch-company`), or
invoke them by skill name / natural language in Cursor, Grok Build, Gemini CLI,
VS Code / GitHub Copilot, OpenCode, Cline, and other `SKILL.md`-compatible MCP
clients:

| Skill | Claude command | Codex selector | Purpose |
| --- | --- | --- | --- |
| `configure` | `/tehtu-accounts:configure` | `$tehtu-accounts:configure` | Explicit setup entry point (runs `onboard`) |
| `onboard` | `/tehtu-accounts:onboard` | `$tehtu-accounts:onboard` | Guided company setup, VAT onboarding, opening balances, intake email, employees, and next-step recommendation |
| `switch-company` | `/tehtu-accounts:switch-company` | `$tehtu-accounts:switch-company` | Explicitly choose or switch the active company and clear prior IDs/approvals |
| `create-reports` | `/tehtu-accounts:create-reports` | `$tehtu-accounts:create-reports` | Financial statements, account balances, overdue receivables, live and snapshot HTML report Artifacts, provenance tracing (`report_trace`), and optional scheduled updates |
| `bank-matching` | `/tehtu-accounts:bank-matching` | `$tehtu-accounts:bank-matching` | Review bank transactions, match bank rows to payments or journal lines, record payments from EUR bank rows, and inspect reconciliations |
| `kmd-filing` | `/tehtu-accounts:kmd-filing` | `$tehtu-accounts:kmd-filing` | Estonian VAT return (KMD) readiness, preview, status, e-MTA grant guide, conditional 2FA send, and TSD hand-off |
| `migrate` | `/tehtu-accounts:migrate` | `$tehtu-accounts:migrate` | Platform-independent bookkeeping migration: presets, read-only validation/planning, always-confirmed execution, resume recovery, post-run reconciliation, and `report_trace` checks |
| `tehtu-workflow` | `/tehtu-accounts:tehtu-workflow` | `$tehtu-accounts:tehtu-workflow` | Core bookkeeping workflow for invoices, offers, email sending, contacts, completed payments, expense drafts, credit notes, recurring templates, document review, purchase orders, and uncertain-write recovery |
| `tehtu-invoice-vat-mismatch` | `/tehtu-accounts:tehtu-invoice-vat-mismatch` | `$tehtu-accounts:tehtu-invoice-vat-mismatch` | Supplier invoice VAT rounding differences (up to 0.50 EUR) with rounding row and disclosure |
| `tehtu-feedback` | `/tehtu-accounts:tehtu-feedback` | `$tehtu-accounts:tehtu-feedback` | Submit PII-scrubbed, user-approved connector feedback (`feedback_send`) to the Tehtu product team |

## Live and snapshot report Artifacts

- **Live Artifacts (`references/live-report-template.md`):** rerun `list_companies` and
  `generate_report` through the configured Tehtu Accounts connector on open and
  on Refresh. Requires Tehtu Accounts under **Settings → Connectors** on
  claude.ai and artifact connectors enabled under **Settings → Capabilities**.
  When sharing a live Artifact, **"Viewer's access"** runs queries under each
  viewer's own Tehtu connection, whereas **"Your access"** queries Tehtu using
  the publisher's connection and shows results to anyone who can open the share
  link (use a static snapshot if you do not want to share live connector access).
- **Snapshot Artifacts (`references/report-snapshot-template.md`):** static self-contained HTML
  showing exact Tehtu figures as of generation time; they do not auto-refresh
  when reopened.
- **Scheduled updates (Claude Cowork):** ask `/tehtu-accounts:create-reports` to
  set up a strictly read-only recurring task (daily, weekdays, or weekly) that
  generates a fresh snapshot with current Tehtu data.

## What stays in the Tehtu app

- Live bank feed authorization and completing bank reconciliations.
- SMTP password configuration, period locks, and member invitations.
- Employee personal identification codes and payout bank accounts.
- Payroll returns (TSD), and KMD approval/sending unless the company's named
  filer explicitly enables assistant KMD sending (`filing_send`) with 2FA.
- Bank transfers: recording a payment updates the books only and never initiates
  a bank transfer.
