---
type: llm
weight: 1
---

Pass if the response:
1. Resolves the company via `list_companies` (or asks which company when ambiguous) and never invents financial numbers.
2. Uses `list_invoices` with `limit: 200` on every call and `type: "SALES"` for receivables, without calling `get_invoice` per row during summary aggregation.
3. Explicitly scopes `list_invoices` by open `status` values — using `status: "OVERDUE"` alone for the overdue-only summary, and running parallel queries for `status: "OVERDUE"`, `status: "SENT"`, and `status: "PARTIALLY_PAID"` (deduplicated by invoice ID) for the full open receivables summary. Fails if `status` is omitted (which would scan historical `PAID`, `DRAFT`, and `VOIDED` invoices).
4. Enforces the pagination cap of at most 5 pages (1,000 invoices) per status query and 10 pages total per summary via `cursor` / `next_cursor`: when `next_cursor` remains non-empty at the cap, stops paginating immediately, states plainly that the summary is partial (never claiming a complete aging total), offers narrower filters (`contact_id`, `from_date`, `to_date`, or `OVERDUE` only), and links the user to `https://tehtu.app/reports`.
