# Tehtu Accounts Setup Guide

Tehtu Accounts is a skills plugin for Claude, OpenAI Codex, and Google
Antigravity. It bundles no local server, executable, or credentials: every
accounting tool is discovered from the hosted Tehtu MCP connector at
`https://tehtu.app/mcp` declared in `.mcp.json` (Claude/Codex) and
`mcp_config.json` (Antigravity).

## Install the plugin

Choose one connection per client. If you already use Tehtu MCP, check for a
manual connection before enabling the bundled connector. Keep one active and
start a new conversation after changing the setup.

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

### Connect without installing the plugin

For Claude Code or Codex CLI, the optional [npm setup helper](https://docs.tehtu.com/CLAUDE_GUIDE)
requires Node.js 22 or later and the selected client on your PATH.

```sh
npx -y @tehtu/cli@latest mcp add
```

Choose the client and sign in through its browser prompt. This configures
the hosted server as `tehtu` without installing the skills. For a different
client, use its HTTP MCP settings and `https://tehtu.app/mcp`. The separate
[native Tehtu CLI](https://docs.tehtu.com/CLI_INSTALL) handles accounting
commands and device sign-in.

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

## Check the connection

Choose **Read only** for a first check. Start a new conversation and ask the agent:

> Check my Tehtu profile and list my companies. Wait for me to choose one.
> Change nothing.

Expect `get_profile` and `list_companies` to succeed. Use the chosen company's
`id` as `tenant_id`. If authentication fails, sign in again. If a tool is
missing, inspect `tools/list` on this connection and check the company, role,
OAuth permissions and enabled features against the [MCP tool reference](https://docs.tehtu.com/MCP_TOOLS).
Do not try to bypass a missing permission with a second connector.

Clients may use `readOnlyHint`, `destructiveHint`, `idempotentHint` and
`openWorldHint` to describe a tool's effects. These hints grant no access.
Even a preview can require write permission. Follow the active schema and
keep required approvals, including explicit confirmation for migration and
reconciliation completion, in every confirmation mode.

## Limit the tool list for one workflow

The bundled connection requests the usual catalogue. For a manual HTTP client
that supports custom headers, send `X-MCP-Toolsets: reporting,readonly` on
every request to `https://tehtu.app/mcp`. Check `tools/list` for the expected
reads and absence of writes. A client or older server that ignores the header
may still show the full list. Choose **Read only** at consent to limit permissions.

For migration checks, use `migration,reporting,readonly`. Remove the filter
to return to the normal list and refresh discovery before changing workflows.
Keep a single connection active.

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
| `bank-matching` | `/tehtu-accounts:bank-matching` | `$tehtu-accounts:bank-matching` | Review bank transactions, match bank rows to payments or journal lines, record payments from EUR bank rows, and complete eligible reconciliations after approval |
| `kmd-filing` | `/tehtu-accounts:kmd-filing` | `$tehtu-accounts:kmd-filing` | Estonian VAT return (KMD) readiness, preview, status, e-MTA grant guide, conditional 2FA send, and TSD hand-off |
| `migrate` | `/tehtu-accounts:migrate` | `$tehtu-accounts:migrate` | Platform-independent bookkeeping migration: presets, read-only validation/planning, always-confirmed execution, resume recovery, post-run reconciliation, and `report_trace` checks |
| `tehtu-workflow` | `/tehtu-accounts:tehtu-workflow` | `$tehtu-accounts:tehtu-workflow` | Core bookkeeping workflow for invoices, offers, email sending, contacts, completed payments, expense drafts, credit notes, recurring templates, document review, purchase orders, and uncertain-write recovery |
| `tehtu-invoice-vat-mismatch` | `/tehtu-accounts:tehtu-invoice-vat-mismatch` | `$tehtu-accounts:tehtu-invoice-vat-mismatch` | Supplier invoice VAT rounding differences (up to 0.50 EUR) with rounding row and disclosure |
| `tehtu-feedback` | `/tehtu-accounts:tehtu-feedback` | `$tehtu-accounts:tehtu-feedback` | Submit PII-scrubbed, user-approved connector feedback (`feedback_send`) to the Tehtu product team |

## Live and snapshot report Artifacts

- **Inline reports (MCP Apps).** A compatible client can display the result of
  `generate_report` with local account and month selection. This is a snapshot.
  Ask for a new report to fetch fresh figures. If the client cannot display
  the inline view, use a dated HTML snapshot or a table.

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

- Bank-side authorization, signing payments and changing completed reconciliations.
- SMTP password configuration, member invitations and close-pack sign-off.
- Employee personal identification codes and payout bank accounts.
- Payroll returns (TSD), and KMD approval/sending unless the company's named
  filer explicitly enables assistant KMD sending (`filing_send`) with 2FA.
- Recording a payment only updates the books. An enabled LHV connection can
  submit a separate pending payment for a person to sign in the bank.
