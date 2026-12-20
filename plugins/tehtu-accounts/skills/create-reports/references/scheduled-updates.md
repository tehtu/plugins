# Scheduled report refreshes

Read this reference before asking for schedule details or creating a scheduled
task for a Tehtu Accounts report.

## Prerequisites

Scheduled report refreshes require a host with scheduled tasks (for example
Claude Cowork). If the current host does not expose a scheduled-task tool, tell
the user plainly that recurring schedules are unavailable in this host and stop.

## What to collect before scheduling

Ask only for missing items in a single concise message:
1. **Cadence:** daily, weekdays, or weekly (and weekday if weekly).
2. **Run time and timezone:** convert to the user's local timezone and confirm
   it explicitly.
3. **Report scope:** exact Tehtu company (`tenant_id` and name), report type(s),
   and whether the period rolls forward on each run (for example "month to date"
   or "previous complete month") or stays fixed.
4. **Delivery format:** fresh snapshot Artifact or concise chat summary.

## Rules

- Scheduled report tasks are **strictly read-only**: they call only
  `list_companies`, `generate_report`, `get_account_balance`, `list_invoices`,
  and read-only `report_trace` tools. They never create drafts, record payments,
  change settings, or send emails.
- Any scheduled task that invokes `list_invoices` must follow the bounded
  pagination rules in `create-reports/SKILL.md`: always pass `limit: 200`,
  scope by `type` (`SALES` or `PURCHASE`) and explicit open `status` values
  (`OVERDUE` alone, or parallel `OVERDUE`, `SENT`, and `PARTIALLY_PAID` queries
  deduplicated by invoice ID), never call `get_invoice` per row, and enforce
  the hard cap of 5 pages (1,000 invoices) per status query and 10 pages total
  per summary — stopping immediately with a plain partial-result notice,
  narrower filter suggestions, and a link to `https://tehtu.app/reports` if
  `next_cursor` remains non-empty at the cap.
- Wait for explicit user confirmation of the cadence, time, company, and report
  scope before creating the scheduled task.
- Never claim an existing static snapshot Artifact refreshes automatically on
  open; each scheduled run generates a new snapshot with fresh Tehtu figures.
