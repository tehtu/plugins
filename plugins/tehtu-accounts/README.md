# Tehtu Accounts plugin (Claude, Codex & Google Antigravity)

Use ten accounting skills with one hosted [Tehtu MCP connection](https://tehtu.app/mcp).
The plugin includes workflow instructions and report templates. Your client
discovers the available tools and their input fields after you sign in.
The plugin contains no credentials.

- **Tehtu Accounts:** [tehtu.com](https://tehtu.com) · [Sign up / Sign in](https://tehtu.app/login?register=1) · [Marketplace repository](https://github.com/tehtu/plugins)
- **Setup and guides:** [SETUP.md](./SETUP.md) · [AI agent guide](https://docs.tehtu.com/CLAUDE_GUIDE) ([Estonian](https://docs.tehtu.com/et/CLAUDE_GUIDE)) · [Getting started](https://docs.tehtu.com/GETTING_STARTED) ([Estonian](https://docs.tehtu.com/et/GETTING_STARTED))
- **Tools and automation:** [MCP tools reference](https://docs.tehtu.com/MCP_TOOLS) ([Estonian](https://docs.tehtu.com/et/MCP_TOOLS)) · [Accounting recipes](https://docs.tehtu.com/RECIPES) ([Estonian](https://docs.tehtu.com/et/RECIPES)) · [Tehtu CLI](https://docs.tehtu.com/CLI_INSTALL) · [Accounts API](https://docs.tehtu.com/ACCOUNTS_API)
- **Support and legal:** [FAQ](https://docs.tehtu.com/FAQ) (`support@tehtu.app`) · [Privacy Policy](https://tehtu.com/privacy) · [Terms of Service](https://tehtu.com/terms)

## Install

In Claude Code (2.1.275 or later):

```text
/plugin install tehtu-accounts --marketplace tehtu/plugins
```

See [SETUP.md](./SETUP.md) and the
[Claude, Codex & Antigravity guide](https://docs.tehtu.com/CLAUDE_GUIDE) for
step-by-step installation and sign-in instructions for:

- **Claude Desktop / Cowork:** add the `tehtu/plugins` marketplace in Claude.
- **OpenAI Codex CLI:** add the `tehtu/plugins` marketplace and authenticate
  the `tehtu-accounts` MCP connector via browser OAuth.
- **Google Antigravity (AGY):** follow the
  [Google Antigravity setup guide](https://docs.tehtu.com/CLAUDE_GUIDE#google-antigravity)
  to add this plugin from `tehtu/plugins`, then open
  **Settings → Customizations → Installed MCP Servers** and click
  **Authenticate** next to `tehtu` to sign in with Tehtu via browser OAuth.

[Estonia AI Kit](https://github.com/tehtu/estonia-ai-kit) is an optional, separate installation for checking e-MTA records and public annual report status. Start with Tehtu MCP. Use the kit for missing evidence only after verifying the company, period and independent access. If local tools are unavailable, ask the person to check the official portal. The kit adds no permissions to Tehtu.

## Verify the connection

Start a new conversation and ask the agent to check your profile, list your
companies and wait for your choice. If you see duplicate tools, keep just one
connection. See [connection checks](./SETUP.md#check-the-connection) for
permissions, missing tools and read-only previews.

## Availability

This plugin is published via the public `tehtu/plugins` GitHub marketplace.
You need a Tehtu account and access to the company you select for bookkeeping.

The manifest's author is **OÜ HMB tech**, the company that operates Tehtu
Accounts and holds the copyright in `LICENSE`.

## Contents

- `.claude-plugin/plugin.json`: Claude manifest, display name
  `Tehtu Accounts`, licence `LicenseRef-Tehtu-Proprietary` (an SPDX reference
  to the proprietary notice in `LICENSE`).
- `.codex-plugin/plugin.json`: Codex manifest, pointing to
  `./skills/` and `./.mcp.json` under the same proprietary licence.
- `.antigravity-plugin/plugin.json`: Google Antigravity manifest,
  paired with `mcp_config.json`.
- `.mcp.json` and `mcp_config.json`: remote Streamable HTTP MCP connection at
  `https://tehtu.app/mcp` (for Claude/Codex and Antigravity respectively).
- `SETUP.md`: setup walkthrough, single-connection guidance, available `/`
  commands, and live/snapshot Artifact notes.
- `evals/`: prompt-and-grader cases covering contact filters, bounded invoice summaries,
  KMD review, onboarding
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
| `skills/configure/SKILL.md` | Explicit selection only (`/tehtu-accounts:configure`) | Standard host finish-setup entry point; delegates immediately to `onboard`. |
| `skills/onboard/SKILL.md` (+ `references/vat-onboarding.md`) | Model or `/tehtu-accounts:onboard` | Guided company setup: `get_setup_status`, `create_company` (with `terms_accepted`), profile, VAT registration and grouped VAT onboarding, `sales_vat_default`, accounting defaults, ledger/bank/payment accounts, invoice settings and numbering, email hand-off, intake addresses and Gmail confirmation, opening balances, period lock and members hand-offs, employees, and one next-step suggestion. |
| `skills/switch-company/SKILL.md` | Explicit selection only (`/tehtu-accounts:switch-company`) | Explicit company selector that clears prior `tenant_id`, entity IDs, previews, and approvals on switch. |
| `skills/create-reports/SKILL.md` (+ `references/live-artifact.md`, `references/scheduled-updates.md`, `references/live-report-template.md`, `references/report-snapshot-template.md`) | Model or `/tehtu-accounts:create-reports` | Financial statements (`trial_balance`, `balance_sheet`, `income_statement`, `cash_flow`), account balances, overdue receivables, `report_trace` provenance drills, live and snapshot HTML Artifacts, chat tables, local files, and optional scheduled refreshes. |
| `skills/bank-matching/SKILL.md` | Model or `/tehtu-accounts:bank-matching` | Unmatched bank rows (`banking`), payment and journal-line matching (`bank_matching`), recording payments from EUR bank rows (`bank_payments`), reconciliation checks and separately approved completion. |
| `skills/kmd-filing/SKILL.md` | Model or `/tehtu-accounts:kmd-filing` | Estonian KMD readiness, preview, status, e-MTA access right guide, conditional 2FA assistant KMD send (`filing_send`), and TSD hand-off. |
| `skills/migrate/SKILL.md` | Model or `/tehtu-accounts:migrate` | Platform-independent bookkeeping migration: `migration_presets`, `migration_validate`, `migration_plan`, always-confirmed `migration_execute`, `resume_from_run_id` and `MIGRATION_STEP_FILE_CHANGED` recovery, post-run reconciliation checks, and `report_trace` verification. |
| `skills/tehtu-workflow/SKILL.md` (+ `references/invoice-email.md`, `references/extended-workflows.md`) | Model or `/tehtu-accounts:tehtu-workflow` | Core bookkeeping workflow: confirmation modes, company/ID resolution, draft invoices, Business Register lookup and contacts, completed payments, invoice/offer email sending, offers, expense document drafts, invoice actions, recurring templates, credit notes, document review, purchase orders, products/assets/expense reports, and uncertain-write recovery. |
| `skills/tehtu-invoice-vat-mismatch/SKILL.md` | Model or `/tehtu-accounts:tehtu-invoice-vat-mismatch` | Supplier invoice VAT rounding differences (up to 0.50 EUR) using server-derived rounding rows and owner disclosure (`expenses` group). |
| `skills/tehtu-feedback/SKILL.md` | Model or `/tehtu-accounts:tehtu-feedback` | PII-scrubbed, user-approved connector feedback submission via `feedback_send` (`feedback` group). |

There are no hooks, executables, embedded headers, tokens, client secrets or
gateway secrets. OAuth connection setup belongs to the client and service. Do
not add a second manual MCP connection alongside the plugin for the same
service.

## Local validation and testing

Check the installed version in your client against the [published manifest](./.claude-plugin/plugin.json).
Restart your session after updating. A successful package check verifies the
bundle. Use the read-only connection check above to verify access to Tehtu.

## Official references

- [Manifest schema and validation](https://code.claude.com/docs/en/plugins/manifest-reference)
- [Plugin components and MCP discovery](https://code.claude.com/docs/en/plugins/components#mcp-servers)
- [Release preparation and directory submission](https://code.claude.com/docs/en/plugins/publish)
- [MCP HTTP configuration and authentication](https://code.claude.com/docs/en/mcp)
- [Skill format](https://code.claude.com/docs/en/skills)
- [Directory pre-submission checklist](https://claude.com/docs/plugins/pre-submission-checklist)
