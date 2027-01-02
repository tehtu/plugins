# Live reports via hosted MCP Apps (`io.modelcontextprotocol/ui`)

Read this reference before invoking the hosted live report MCP App, when the
user chooses a live view over a static snapshot, or when diagnosing why a live
report failed to load.

Live financial reports are served as a standard MCP Apps (`io.modelcontextprotocol/ui`)
`ui://` HTML resource from `https://tehtu.app/mcp`, linked to a read-only report
presentation tool via `_meta.ui.resourceUri`. The canonical UI implementation is
documented in `references/live-report-template.md`. On open and whenever the
user clicks **Refresh**, the view communicates with the host over standard
JSON-RPC 2.0 `postMessage` (`ui/initialize`, `ui/notifications/initialized`, and
`tools/call` for `list_companies` and `generate_report`). It embeds **no
precomputed figures** and preserves exact decimal text when parsing report JSON.
To switch between live and snapshot, generate a fresh static snapshot rather
than labeling a snapshot as live.

## Prerequisites and host fallback

Live reports work on any MCP host that implements the MCP Apps standard
(`io.modelcontextprotocol/ui`, such as Claude, ChatGPT, VS Code Copilot, or
Cursor) when:
- the Tehtu Accounts MCP server (`https://tehtu.app/mcp`) is connected and
  authenticated via OAuth; and
- the host advertises MCP Apps UI support and renders `_meta.ui.resourceUri`
  (`ui://`) views inline.

If the current host does not support inline MCP Apps UI rendering (for example
Codex CLI, Claude Code in a terminal, or Antigravity without MCP Apps UI), fall
back cleanly to a static HTML snapshot (`references/report-snapshot-template.md`)
or a Markdown table in chat labeled with its exact snapshot timestamp, and
explain plainly why it is a static snapshot rather than a live view.

## Verify the report first

Before invoking the live MCP App report tool, run `list_companies` and
`generate_report` once in this conversation with the exact `tenant_id`,
`report_type`, and date arguments to confirm company access and verify the
report succeeds and has data.

## Live report configuration schema (`#live-report-config` / `tool-input`)

Pass only configuration parameters (never rows, balances, totals, or company
names meant to stay hidden before access confirmation) to the hosted MCP App
tool (delivered to the `ui://` view via `ui/notifications/tool-input`) or, when
rendering from `references/live-report-template.md`, inside
`<script id="live-report-config" type="application/json">` using script-safe
JSON escapes (`<` as `\u003c`, `>` as `\u003e`, `&` as `\u0026`, U+2028 as
`\u2028`, U+2029 as `\u2029`):

```json
{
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

- Do not include a `"company"` field in the initial parameters: the `ui://` view
  calls `list_companies` first and displays the company name only after
  confirming that the active Tehtu OAuth session has access to the pinned
  `tenant_id`.
- Allow only read-only tools (`list_companies` and `generate_report`) from the
  live report UI.
- Never embed `rows`, `totals`, `kpis`, `accounts`, `assets`, `revenue`, or
  `expenses` in the configuration: the view rejects configs containing
  precomputed figures (`config_invalid`).

### Supported section date modes

- **Relative presets (`period_preset`):** resolved in UTC on open and
  re-resolved whenever the user clicks **Refresh**:
  - For `trial_balance` or `balance_sheet` (`as_of_date`): `"today"`,
    `"last_month_end"`.
  - For `income_statement` or `cash_flow` (`start_date` and `end_date`):
    `"this_month"`, `"last_month"`, `"this_quarter"`, `"year_to_date"`.
- **Fixed dates:** omit `period_preset` and set `"as_of_date": "YYYY-MM-DD"`
  (for `trial_balance` / `balance_sheet`) or `"start_date": "YYYY-MM-DD"` and
  `"end_date": "YYYY-MM-DD"` (for `income_statement` / `cash_flow`).

## Error codes shown by the live report view

| Code | Meaning and next action |
| --- | --- |
| `mcp_unavailable`, `not_granted`, `capability_disabled`, `capability_removed` | Open the report in an MCP host that supports MCP Apps (`io.modelcontextprotocol/ui`) with Tehtu Accounts connected, or ask for a static HTML snapshot or Markdown table. |
| `server_not_connected`, `needs_reauth`, `unauthorized` | Connect or re-authenticate your Tehtu Accounts MCP connection in your host's MCP settings, then click Refresh. |
| `tenant_mismatch` | The active Tehtu OAuth session does not include the pinned `tenant_id`. The company name and all financial tables are withheld. |
| `blocked_by_policy`, `approval_required`, `not_in_manifest`, `tool_not_allowed` | Host or workspace policy blocked the read-only Tehtu MCP tool call. Approve read-only access or use a static snapshot. |
| `config_invalid`, `config_unreadable`, `unexpected_result`, `request_timeout`, `page_error` | Configuration or response-shape issue: verify parameters against `references/live-report-template.md` or retry. |

## Disclosures in chat

When delivering a live MCP App report, state plainly in chat:
- **Access and privacy:** Live reports query `list_companies` and
  `generate_report` through the viewer's active Tehtu Accounts OAuth connection
  and display data only when that session has access to the pinned `tenant_id`.
  If a viewer lacks access, the view withholds the company name and figures and
  shows `tenant_mismatch`. Use a static snapshot when sharing point-in-time
  figures with recipients who should not rely on live Tehtu OAuth access.
- Include a concise 3 to 5 line summary of the headline figures from this
  conversation's run with its date basis.
