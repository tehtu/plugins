<p>
  <a href="https://tehtu.com">
    <img src="assets/icon.png" alt="Tehtu Accounts" width="64" height="64">
  </a>
</p>

# Tehtu Accounts plugin (Claude, Codex & Google Antigravity)

This triple-platform plugin bundle for Claude, OpenAI Codex, and Google
Antigravity provides ten focused Tehtu bookkeeping skills (plus on-demand
references, live and snapshot report Artifact templates, and an eval suite) and
one remote MCP connection at `https://tehtu.app/mcp`. Tools and their schemas
are discovered from MCP; the bundle contains no tool definitions or credentials.

- **Tehtu Accounts:** [tehtu.com](https://tehtu.com) · [Sign up / Sign in](https://tehtu.app/login?register=1) · [Marketplace repository](https://github.com/tehtu/plugins)
- **Setup and guides:** [SETUP.md](./SETUP.md) · [Claude & Codex guide](https://docs.tehtu.com/CLAUDE_GUIDE) ([Estonian](https://docs.tehtu.com/et/CLAUDE_GUIDE)) · [Getting started](https://docs.tehtu.com/GETTING_STARTED) ([Estonian](https://docs.tehtu.com/et/GETTING_STARTED))
- **Tools and automation:** [MCP tools reference](https://docs.tehtu.com/MCP_TOOLS) ([Estonian](https://docs.tehtu.com/et/MCP_TOOLS)) · [Accounting recipes](https://docs.tehtu.com/RECIPES) ([Estonian](https://docs.tehtu.com/et/RECIPES)) · [Tehtu CLI](https://docs.tehtu.com/CLI_INSTALL) · [Accounts API](https://docs.tehtu.com/ACCOUNTS_API)
- **Support and legal:** [FAQ](https://docs.tehtu.com/FAQ) (`support@tehtu.app`) · [Privacy Policy](https://tehtu.com/privacy) · [Terms of Service](https://tehtu.com/terms)

## Install

In Claude Code (2.1.275 or later):

```text
/plugin install tehtu-accounts --marketplace tehtu/plugins
```

Or from your shell:

```sh
claude plugin marketplace add tehtu/plugins
claude plugin install tehtu-accounts@tehtu
```

In OpenAI Codex CLI:

```sh
codex plugin marketplace add tehtu/plugins
codex plugin add tehtu-accounts@tehtu
codex mcp login tehtu-accounts
```

In Google Antigravity (AGY):

```sh
agy plugin install https://github.com/tehtu/plugins/tree/main/plugins/tehtu-accounts
```

Then open **Settings → Customizations → Installed MCP Servers** and click
**Authenticate** next to `tehtu` to sign in with Tehtu via browser OAuth.

## Readiness

This plugin is published via the public `tehtu/plugins` GitHub marketplace.
Tehtu Accounts is an alpha with open sign-up at `https://tehtu.app`; a Tehtu
account and company membership are required. Anthropic Plugin Directory review,
verified publisher status, and live cross-surface acceptance remain tracked in
the directory submission process.

The manifest's author is **OÜ HMB tech**, the company that operates Tehtu
Accounts and holds the copyright in `LICENSE`.

## Contents

- `.claude-plugin/plugin.json`: Claude manifest, version `0.5.0`, display name
  `Tehtu Accounts`, licence `LicenseRef-Tehtu-Proprietary` (an SPDX reference
  to the proprietary notice in `LICENSE`).
- `.codex-plugin/plugin.json`: Codex manifest, version `0.5.0`, pointing to
  `./skills/` and `./.mcp.json` under the same proprietary licence.
- `.antigravity-plugin/plugin.json`: Google Antigravity manifest, version `0.5.0`,
  using `assets/icon.png` and paired with `mcp_config.json`.
- `assets/icon.png`: the 512x512 Tehtu listing logo shared across Claude, Codex,
  and Antigravity.
- `.mcp.json` and `mcp_config.json`: remote Streamable HTTP MCP connection at
  `https://tehtu.app/mcp` (for Claude/Codex and Antigravity respectively).
- `SETUP.md`: setup walkthrough, single-connection guidance, available `/`
  commands, and live/snapshot Artifact notes.
- `evals/`: ten `claude plugin eval` cases covering onboarding terms checks,
  live/snapshot reporting, KMD submit_mode ordering, supplier VAT mismatches,
  bank matching approval, PII-scrubbed feedback submission, migration
  confirmation/planning, migration timeout recovery, migration
  resume/reconciliation, and `report_trace` verification.
- `LICENSE`: the all-rights-reserved notice of OÜ HMB tech. Tehtu Accounts is
  proprietary software; the notice lets people install and run the unmodified
  plugin only to use the Tehtu Accounts service under its
  [Terms of service](https://tehtu.com/terms).

### Skills

| Skill | Invocation | Purpose |
| --- | --- | --- |
| `skills/configure/SKILL.md` | Slash command only (`/tehtu-accounts:configure`) | Standard host finish-setup entry point; delegates immediately to `onboard`. |
| `skills/onboard/SKILL.md` (+ `references/vat-onboarding.md`) | Model or `/tehtu-accounts:onboard` | Guided company setup: `get_setup_status`, `create_company` (with `terms_accepted`), profile, VAT registration and grouped VAT onboarding, `sales_vat_default`, accounting defaults, ledger/bank/payment accounts, invoice settings and numbering, email hand-off, intake addresses and Gmail confirmation, opening balances, period lock and members hand-offs, employees, and one next-step suggestion. |
| `skills/switch-company/SKILL.md` | Slash command only (`/tehtu-accounts:switch-company`) | Explicit company selector that clears prior `tenant_id`, entity IDs, previews, and approvals on switch. |
| `skills/create-reports/SKILL.md` (+ `references/live-artifact.md`, `references/scheduled-updates.md`, `assets/live-report.html`, `assets/report-snapshot.html`) | Model or `/tehtu-accounts:create-reports` | Financial statements (`trial_balance`, `balance_sheet`, `income_statement`, `cash_flow`), account balances, overdue receivables, `report_trace` provenance drills, live and snapshot HTML Artifacts, chat tables, local files, and optional scheduled refreshes. |
| `skills/bank-matching/SKILL.md` | Model or `/tehtu-accounts:bank-matching` | Unmatched bank rows (`banking`), payment and journal-line matching (`bank_matching`), recording payments from EUR bank rows (`bank_payments`), reconciliation status reads, and Tehtu hand-offs. |
| `skills/kmd-filing/SKILL.md` | Model or `/tehtu-accounts:kmd-filing` | Estonian KMD readiness, preview, status, e-MTA access right guide, conditional 2FA assistant KMD send (`filing_send`), and TSD hand-off. |
| `skills/migrate/SKILL.md` | Model or `/tehtu-accounts:migrate` | Multi-provider bookkeeping migration (SmartAccounts, Merit Aktiva, Directo, generic): `migration_presets`, `migration_validate`, `migration_plan`, always-confirmed `migration_execute`, `resume_from_run_id` and `MIGRATION_STEP_FILE_CHANGED` recovery, post-run reconciliation checks, `report_trace` verification, and unified CLI directory sync. |
| `skills/tehtu-workflow/SKILL.md` | Model or `/tehtu-accounts:tehtu-workflow` | Core bookkeeping workflow: confirmation modes, company/ID resolution, draft invoices, Business Register lookup and contacts, completed payments, invoice/offer email sending, offers, expense document drafts, invoice actions, recurring templates, credit notes, document review, purchase orders, products/assets/expense reports, and uncertain-write recovery. |
| `skills/tehtu-invoice-vat-mismatch/SKILL.md` | Model or `/tehtu-accounts:tehtu-invoice-vat-mismatch` | Supplier invoice VAT rounding differences (up to 0.50 EUR) using server-derived rounding rows and owner disclosure (`expenses` group). |
| `skills/tehtu-feedback/SKILL.md` | Model or `/tehtu-accounts:tehtu-feedback` | PII-scrubbed, user-approved connector feedback submission via `feedback_send` (`feedback` group). |

There are no hooks, executables, embedded headers, tokens, client secrets or
gateway secrets. OAuth connection setup belongs to the client and service. Do
not add a second manual MCP connection alongside the plugin for the same
service.

## Local validation and testing

```sh
claude --version
claude plugin validate --strict .
claude plugin validate --strict --profile directory .
claude --plugin-dir .
```

Both strict local validation and the directory profile passed with zero errors
and zero advice on the 0.5.0 bundle (`claude` CLI 2.1.339), marketplace
discovery and install passed on `codex-cli` 0.174.0, and `agy plugin validate`
passed with zero errors on `agy` 1.5.25.

## Official references

- [Manifest schema and validation](https://code.claude.com/docs/en/plugins/manifest-reference)
- [Plugin components and MCP discovery](https://code.claude.com/docs/en/plugins/components#mcp-servers)
- [Release preparation and directory submission](https://code.claude.com/docs/en/plugins/publish)
- [MCP HTTP configuration and authentication](https://code.claude.com/docs/en/mcp)
- [Skill format](https://code.claude.com/docs/en/skills)
- [Directory pre-submission checklist](https://claude.com/docs/plugins/pre-submission-checklist)
