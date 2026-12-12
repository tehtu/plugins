# Tehtu Accounts plugin

This multi-harness plugin bundle for AI coding assistants and MCP clients
provides ten focused Tehtu bookkeeping skills (plus on-demand references, live
and snapshot report Artifact templates, and an automated evaluation suite) and
one remote Streamable HTTP MCP connection at `https://tehtu.app/mcp`. Tools and
their schemas are discovered from MCP; the bundle contains no local server,
executable, tool definitions, or credentials.

- **Tehtu Accounts:** [tehtu.com](https://tehtu.com) · [Sign up / Sign in](https://tehtu.app/login?register=1) · [Marketplace repository](https://github.com/tehtu/plugins)
- **Setup and guides:** [SETUP.md](./SETUP.md) · [AI assistant guide](https://docs.tehtu.com/CLAUDE_GUIDE) ([Estonian](https://docs.tehtu.com/et/CLAUDE_GUIDE)) · [Getting started](https://docs.tehtu.com/GETTING_STARTED) ([Estonian](https://docs.tehtu.com/et/GETTING_STARTED))
- **Tools and automation:** [MCP tools reference](https://docs.tehtu.com/MCP_TOOLS) ([Estonian](https://docs.tehtu.com/et/MCP_TOOLS)) · [Accounting recipes](https://docs.tehtu.com/RECIPES) ([Estonian](https://docs.tehtu.com/et/RECIPES)) · [Tehtu CLI](https://docs.tehtu.com/CLI_INSTALL) · [Accounts API](https://docs.tehtu.com/ACCOUNTS_API)
- **Support and legal:** [FAQ](https://docs.tehtu.com/FAQ) (`support@tehtu.app`) · [Privacy Policy](https://tehtu.com/privacy) · [Terms of Service](https://tehtu.com/terms)

## Install

In Claude Code (2.1.275 or later):

```text
/plugin install tehtu-accounts --marketplace tehtu/plugins
```

See [SETUP.md](./SETUP.md) and the
[AI assistant guide](https://docs.tehtu.com/CLAUDE_GUIDE) for step-by-step
installation, OAuth sign-in, single-connection rules, and skill invocation for:

- **Claude Code & Claude Desktop / Cowork:** install from the Anthropic Plugin
  Directory or add the `tehtu/plugins` marketplace.
- **OpenAI Codex CLI:** add the `tehtu/plugins` marketplace and authenticate
  the `tehtu-accounts` MCP connector via browser OAuth.
- **Google Antigravity (AGY):** install from `tehtu/plugins`, then open
  **Settings → Customizations → Installed MCP Servers** and click
  **Authenticate** next to `tehtu` to sign in with Tehtu via browser OAuth.
- **Cursor & Grok Build:** add `tehtu/plugins` via `.cursor-plugin/marketplace.json`
  or `.agents/plugins/marketplace.json` (loads `.cursor-plugin/plugin.json`,
  `.mcp.json`, and `skills/`).
- **Gemini CLI:** install the extension backed by `gemini-extension.json`
  (`httpUrl: https://tehtu.app/mcp` and automatic `skills/` discovery).
- **VS Code & GitHub Copilot:** enable Agent Plugins from `tehtu/plugins` or
  copy `templates/vscode/mcp.json` into `.vscode/mcp.json` and point your
  workspace skills path at `plugins/tehtu-accounts/skills/`.
- **OpenCode, Cline & generic Streamable HTTP MCP clients:** copy the verified
  template from `templates/opencode/opencode.json` or
  `templates/cline/cline_mcp_settings.json` (or connect directly to
  `https://tehtu.app/mcp` with OAuth) and load `plugins/tehtu-accounts/skills/`.

## Readiness

This plugin is published via the public `tehtu/plugins` GitHub marketplace.
Tehtu Accounts is an alpha with open sign-up at `https://tehtu.app`; a Tehtu
account and company membership are required. Anthropic Plugin Directory review,
verified publisher status, and live cross-surface acceptance remain tracked in
the directory submission process.

The manifest's author is **OÜ HMB tech**, the company that operates Tehtu
Accounts and holds the copyright in `LICENSE`.

## Contents

- `.claude-plugin/plugin.json`: Claude manifest, version `0.5.5`, display name
  `Tehtu Accounts`, licence `LicenseRef-Tehtu-Proprietary` (an SPDX reference
  to the proprietary notice in `LICENSE`).
- `.codex-plugin/plugin.json`: Codex manifest, version `0.5.5`, pointing to
  `./skills/` and `./.mcp.json` under the same proprietary licence.
- `.antigravity-plugin/plugin.json`: Google Antigravity manifest, version `0.5.5`,
  paired with `mcp_config.json`.
- `.cursor-plugin/plugin.json`: Cursor & Grok Build manifest, version `0.5.5`,
  pointing to `./skills/` and `./.mcp.json`.
- `gemini-extension.json`: Gemini CLI extension manifest, version `0.5.5`,
  declaring `httpUrl: "https://tehtu.app/mcp"` with automatic `./skills/`
  discovery.
- `.mcp.json` and `mcp_config.json`: remote Streamable HTTP MCP connection at
  `https://tehtu.app/mcp` (shared by Claude, Codex, Cursor, Grok Build, and
  VS Code / GitHub Copilot, and by Antigravity respectively). All manifests are
  generated from the repository's canonical `plugin-metadata.json`.
- `SETUP.md`: setup walkthrough, single-connection guidance, available `/`
  commands, and live/snapshot Artifact notes.
- `evals/`: ten automated prompt-and-grader evaluation cases covering onboarding
  terms checks, live/snapshot reporting, KMD submit_mode ordering, supplier VAT
  mismatches, bank matching approval, PII-scrubbed feedback submission,
  migration confirmation/planning, migration timeout recovery, migration
  resume/reconciliation, and `report_trace` verification.
- `LICENSE`: the all-rights-reserved notice of OÜ HMB tech. Tehtu Accounts is
  proprietary software; the notice lets people install and use the unmodified
  plugin only with the Tehtu Accounts service under its
  [Terms of service](https://tehtu.com/terms).

### Skills

| Skill | Invocation | Purpose |
| --- | --- | --- |
| `skills/configure/SKILL.md` | Slash command only (`/tehtu-accounts:configure`) | Standard host finish-setup entry point; delegates immediately to `onboard`. |
| `skills/onboard/SKILL.md` (+ `references/vat-onboarding.md`) | Model or `/tehtu-accounts:onboard` | Guided company setup: `get_setup_status`, `create_company` (with `terms_accepted`), profile, VAT registration and grouped VAT onboarding, `sales_vat_default`, accounting defaults, ledger/bank/payment accounts, invoice settings and numbering, email hand-off, intake addresses and Gmail confirmation, opening balances, period lock and members hand-offs, employees, and one next-step suggestion. |
| `skills/switch-company/SKILL.md` | Slash command only (`/tehtu-accounts:switch-company`) | Explicit company selector that clears prior `tenant_id`, entity IDs, previews, and approvals on switch. |
| `skills/create-reports/SKILL.md` (+ `references/live-artifact.md`, `references/scheduled-updates.md`, `references/live-report-template.md`, `references/report-snapshot-template.md`) | Model or `/tehtu-accounts:create-reports` | Financial statements (`trial_balance`, `balance_sheet`, `income_statement`, `cash_flow`), account balances, overdue receivables, `report_trace` provenance drills, live and snapshot HTML Artifacts, chat tables, local files, and optional scheduled refreshes. |
| `skills/bank-matching/SKILL.md` | Model or `/tehtu-accounts:bank-matching` | Unmatched bank rows (`banking`), payment and journal-line matching (`bank_matching`), recording payments from EUR bank rows (`bank_payments`), reconciliation status reads, and Tehtu hand-offs. |
| `skills/kmd-filing/SKILL.md` | Model or `/tehtu-accounts:kmd-filing` | Estonian KMD readiness, preview, status, e-MTA access right guide, conditional 2FA assistant KMD send (`filing_send`), and TSD hand-off. |
| `skills/migrate/SKILL.md` | Model or `/tehtu-accounts:migrate` | Platform-independent bookkeeping migration: `migration_presets`, `migration_validate`, `migration_plan`, always-confirmed `migration_execute`, `resume_from_run_id` and `MIGRATION_STEP_FILE_CHANGED` recovery, post-run reconciliation checks, and `report_trace` verification. |
| `skills/tehtu-workflow/SKILL.md` | Model or `/tehtu-accounts:tehtu-workflow` | Core bookkeeping workflow: confirmation modes, company/ID resolution, draft invoices, Business Register lookup and contacts, completed payments, invoice/offer email sending, offers, expense document drafts, invoice actions, recurring templates, credit notes, document review, purchase orders, products/assets/expense reports, and uncertain-write recovery. |
| `skills/tehtu-invoice-vat-mismatch/SKILL.md` | Model or `/tehtu-accounts:tehtu-invoice-vat-mismatch` | Supplier invoice VAT rounding differences (up to 0.50 EUR) using server-derived rounding rows and owner disclosure (`expenses` group). |
| `skills/tehtu-feedback/SKILL.md` | Model or `/tehtu-accounts:tehtu-feedback` | PII-scrubbed, user-approved connector feedback submission via `feedback_send` (`feedback` group). |

There are no hooks, executables, embedded headers, tokens, client secrets or
gateway secrets. OAuth connection setup belongs to the client and service. Do
not add a second manual MCP connection alongside the plugin for the same
service.

## Local validation and testing

Both strict local validation and the directory profile passed with zero errors
and zero advice on the 0.5.4 bundle (`claude` CLI 2.1.339), marketplace
discovery and setup passed on `codex-cli` 0.174.0, and `agy plugin validate`
passed with zero errors on `agy` 1.5.25. See [SETUP.md](./SETUP.md) for local
testing details.

## Official references

- [Manifest schema and validation](https://code.claude.com/docs/en/plugins/manifest-reference)
- [Plugin components and MCP discovery](https://code.claude.com/docs/en/plugins/components#mcp-servers)
- [Release preparation and directory submission](https://code.claude.com/docs/en/plugins/publish)
- [MCP HTTP configuration and authentication](https://code.claude.com/docs/en/mcp)
- [Skill format](https://code.claude.com/docs/en/skills)
- [Directory pre-submission checklist](https://claude.com/docs/plugins/pre-submission-checklist)
