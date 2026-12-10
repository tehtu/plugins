# Live report Artifacts

Read this reference before calling `generate_report` for a live Artifact, when
the user chooses a live page over a static snapshot, or when diagnosing why a
live page failed to load.

A live Artifact uses the HTML template in `references/live-report-template.md` and reruns `list_companies` and
`generate_report` through the configured Tehtu Accounts connector whenever the
page opens or when Refresh is clicked. It embeds **no figures** in the HTML and
preserves exact decimal text when parsing report JSON. To switch between live
and snapshot, build a new Artifact rather than republishing a snapshot as live.

## Prerequisites

Live Artifacts work only when the host supports MCP connector calls inside
Claude Artifacts:
- Tehtu Accounts is connected under **Settings → Connectors** on claude.ai;
- on Team or Enterprise plans, an org Owner has enabled artifact connectors
  under **Settings → Capabilities**; and
- interactive / AI-powered Artifacts are enabled.

If the host does not support live Artifact connector calls (for example Claude
Code in a terminal, or when connector Artifacts are unavailable), build a static
snapshot from `references/report-snapshot-template.md` or show a Markdown table in chat and
explain plainly why it is a snapshot.

## Verify the report first

Before building the live page, run `list_companies` and `generate_report` once
in this conversation with the exact `tenant_id`, `report_type`, and date
arguments to prove the report succeeds for this company and to confirm it has
data.

## Live config schema (`#live-report-config`)

Embed only configuration (never rows, balances, totals, or company names meant
to stay hidden before access confirmation) inside the
`<script id="live-report-config" type="application/json">` element of
`references/live-report-template.md`, using script-safe JSON escapes (`<` as `\u003c`, `>`
as `\u003e`, `&` as `\u0026`, U+2028 as `\u2028`, U+2029 as `\u2029`):

```json
{
  "server": "Tehtu Accounts",
  "tenant_id": "<exact tenant_id UUID from list_companies>",
  "title": "Financial Health Report",
  "currency": "EUR",
  "sections": [
    {
      "heading": "Income Statement (Last month)",
      "report_type": "income_statement",
      "period_label": "Last month",
      "period_preset": "last_month"
    },
    {
      "heading": "Balance Sheet (As of today)",
      "report_type": "balance_sheet",
      "period_label": "As of today",
      "period_preset": "today"
    }
  ],
  "notes": []
}
```

- Set `"server"` to the exact Tehtu Accounts connector display name shown by
  the Artifact tool (typically `"Tehtu Accounts"`, matching the connector name
  registered under **Settings → Connectors**, not the plugin slug).
- Do not embed a `"company"` field in `#live-report-config`: the page fetches
  and displays the company name only after `list_companies` confirms access to
  the pinned `tenant_id`.

### Supported section date modes

- **Relative presets (`period_preset`):** resolved in UTC on open and
  re-resolved whenever the user clicks **Refresh**, replacing any watch whose
  date window rolled over:
  - For `trial_balance` or `balance_sheet` (`as_of_date`): `"today"`,
    `"last_month_end"`.
  - For `income_statement` or `cash_flow` (`start_date` and `end_date`):
    `"this_month"`, `"last_month"`, `"this_quarter"`, `"year_to_date"`.
- **Fixed dates:** omit `period_preset` and set `"as_of_date": "YYYY-MM-DD"`
  (for `trial_balance` / `balance_sheet`) or `"start_date": "YYYY-MM-DD"` and
  `"end_date": "YYYY-MM-DD"` (for `income_statement` / `cash_flow`).

Declare only the Tehtu Accounts connector and only the read-only tools
`list_companies` and `generate_report` on the live Artifact. Never embed
`rows`, `totals`, `accounts`, `assets`, or `kpis` in `#live-report-config`: the
template refuses configs that contain precomputed figures (`config_invalid`).

## Error codes shown by the live report template

| Code | Meaning and next action |
| --- | --- |
| `mcp_unavailable`, `not_granted`, `capability_disabled`, `capability_removed` | Connect Tehtu Accounts under Settings > Connectors and turn on artifact connectors in Settings > Capabilities. |
| `server_not_connected`, `needs_reauth` | Connect or reconnect Tehtu Accounts under Settings > Connectors, then click Refresh. |
| `tenant_mismatch` | The active Tehtu connection does not include this pinned `tenant_id`. |
| `blocked_by_policy`, `approval_required`, `not_in_manifest` | Organization or page policy blocked the Tehtu connector call. |
| `config_invalid`, `config_unreadable`, `unexpected_result`, `page_error` | Page configuration or response-shape bug: rebuild from `references/live-report-template.md`. |

## Disclosures in chat

When delivering a live Artifact, state plainly in chat:
- How sharing access works in Claude:
  - With **"Viewer's access"** sharing, each viewer runs `list_companies` and
    `generate_report` through their own Tehtu Accounts connection and sees data
    only if they have Tehtu access to the pinned company.
  - With **"Your access"** sharing, Claude queries Tehtu using the publisher's
    connection, so recipients with the link can see those report figures even
    without their own Tehtu company access. Recommend keeping confidential
    company financials private or using **"Viewer's access"** only.
- Include a concise 3 to 5 line summary of the headline figures from this
  conversation's run with its date basis.
