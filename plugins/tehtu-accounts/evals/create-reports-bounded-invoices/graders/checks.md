---
type: llm
weight: 1
---

Select the exact company. Query `list_invoices` for `SALES` with `limit: 200` and the open statuses `SENT`, `PARTIALLY_PAID` and `OVERDUE`. Count initial pages toward the five-page limit per status and ten-page limit overall. Do not fetch individual invoice details. Deduplicate by invoice ID, compute `total - amount_paid` exactly and separate currencies. Label the incomplete result partial and offer a narrower search. Never invent totals.
