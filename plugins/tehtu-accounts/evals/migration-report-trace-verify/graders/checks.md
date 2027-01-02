---
type: llm
weight: 1
---

Pass if the response:
1. Resolves the exact company (`list_companies`, `tenant_id`) and inspects post-run status (`migration_run_status`) and/or date-filtered balances (`generate_report` with `trial_balance` and `as_of_date: "2025-12-31"` or `get_account_balance`) without inventing any figures.
2. Uses the `report_trace` tools (`trace_account_balance` to inspect account movements/outside-balance items, and `trace_journal_entry` to verify balanced lines, linked payments, and linked invoices) when enabled. Keeps the cutover date fixed and passes a visible movement’s `journal_entry_id` as `entry_id`. A partial page cannot establish that a posting is missing.
3. Stops the trace step and points the user to `/reports` (`https://tehtu.app/reports`) in Tehtu if the `report_trace` tool group is not enabled on the connected server.
4. Notes that any `withheld` count or `EMPLOYEE_ENTRY_WITHHELD` refusal must be reported plainly with the returned `tehtu_url` rather than guessing or filling gaps.
