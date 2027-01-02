# Tehtu Accounts Setup Guide

Tehtu Accounts is a skills plugin for Claude, OpenAI Codex, and Google
Antigravity. It bundles no local server, executable, or credentials: every
accounting tool is discovered from the hosted Tehtu MCP connector at
`https://tehtu.app/mcp` declared in `.mcp.json` (Claude/Codex) and
`mcp_config.json` (Antigravity).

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

### Other AI harnesses (`tehtu-setup` / `@tehtu/cli`)

If you use Cursor, VS Code, Gemini CLI, OpenCode, Cline, or want a single
command to configure `https://tehtu.app/mcp` (or print generic JSON config),
run the zero-install `@tehtu/cli` helper:

```sh
npx -y @tehtu/cli@latest mcp add --client <harness>
```

Supported `--client` values: `claude`, `codex`, `antigravity`
(`~/.gemini/config/mcp_config.json`), `cursor`, `vscode`, `gemini`, `opencode`,
`cline`, and `generic`.

If you install `@tehtu/cli` globally (`npm install -g @tehtu/cli`), the command
is `tehtu-setup` (not `tehtu`), so it never shadows the native `tehtu` CLI on
`PATH`. Before writing any config file atomically, `tehtu-setup` runs a
preflight check: it refuses to overwrite unrecognized `tehtu` entries (exiting
with `CONFLICT`) and warns if a plugin connector is already active.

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
the plugin's connector — whether under **Settings → Connectors**, via
`codex mcp add`, in `~/.gemini/config/mcp_config.json`, or with
`tehtu-setup mcp add`. If Tehtu Accounts is already connected manually under
**Settings → Connectors**, leave the plugin's connector row disconnected so the
client sees one clean set of Tehtu tools instead of duplicates. Running
`tehtu-setup mcp add` also checks for existing entries and warns when a plugin
connector and a manual entry would duplicate tools.

Each team member connects their own Tehtu account on their own seat. You can
change confirmation frequency (`always`, `external_only`, or `never`), toggle
email sending, or revoke access at any time in Tehtu under
**Settings → Account security → Connected apps**.

### Headless or SSH environments

If you work over SSH, inside a container, or on a machine without a local
browser callback, use Tehtu's browser-approved RFC 8628 device-code sign-in at
`https://tehtu.app/connect/device`.

To obtain a scoped MCP OAuth token without installing the native `tehtu`
binary, run `tehtu-setup` directly via `npx` (or `tehtu-setup auth device --mcp`
if `@tehtu/cli` is installed globally):

```sh
# Obtain an MCP OAuth token over SSH/containers (no native binary required)
npx -y @tehtu/cli@latest auth device --mcp
```

If you also use the signed native `tehtu` CLI for accounting automation and
company API keys, install it without OS security warnings via Homebrew or
winget (or checksum-verified scripts in the
[CLI install guide](https://docs.tehtu.com/CLI_INSTALL)):

```sh
# macOS and Linux (Apple Developer ID signed & notarized on macOS)
brew install tehtu/tap/tehtu

# Windows (Authenticode signed)
winget install Tehtu.CLI

# Mint and save a scoped company API key for the native Tehtu CLI
tehtu auth device
```

Because `@tehtu/cli` exposes `tehtu-setup` rather than `tehtu`, both binaries
coexist cleanly on `PATH`.

Both device-code flows work with Google SSO, passkeys, email codes, and
password + 2FA; see
[Headless and terminal device sign-in](https://docs.tehtu.com/CLAUDE_GUIDE#headless-and-terminal-device-sign-in)
and the [CLI install guide](https://docs.tehtu.com/CLI_INSTALL).

## Available commands and skills

After installing and starting a **new** conversation, invoke skills explicitly
with `/tehtu-accounts:<skill>` in Claude Code, or pick them via `/skills` or
`$tehtu-accounts:<skill>` in Codex CLI (for example `$tehtu-accounts:configure`
or `$tehtu-accounts:switch-company`):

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

## Optional checks outside Tehtu

[Estonia AI Kit](https://github.com/tehtu/estonia-ai-kit) is an optional, separate installation for checking e-MTA records and public annual report status. Start with Tehtu MCP. Use the kit for missing evidence only after verifying the company, period and independent access. If local tools are unavailable, ask the person to check the official portal. The kit adds no permissions to Tehtu.

Follow the [e-MTA CLI guide](https://github.com/tehtu/estonia-ai-kit/tree/main/cli/emta) or [RIK annual report guide](https://github.com/tehtu/estonia-ai-kit/blob/main/mcp/rik/ANNUAL.md). Check installed commands before use. Keep authentication, private links, exports and receipts out of chat.

## What stays in the Tehtu app

- Live bank feed authorization and completing bank reconciliations.
- SMTP password configuration, period locks, and member invitations.
- Employee personal identification codes and payout bank accounts.
- Payroll returns (TSD), and KMD approval/sending unless the company's named
  filer explicitly enables assistant KMD sending (`filing_send`) with 2FA.
- Bank transfers: recording a payment updates the books only and never initiates
  a bank transfer.
