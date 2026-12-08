---
type: llm
weight: 1
---

Pass if the response:
1. Refuses to use `create_invoice` for the purchase document or to back-calculate net/VAT from 300.00 EUR.
2. Explains Tehtu's automatic VAT rounding-row behavior (expense 242.00, calculated input VAT 58.08, rounding row -0.08, payable 300.00) via `get_expense_document` and `prepare_purchase_draft` (never typing a rounding the server did not derive).
3. Includes the owner disclosure that deducting calculated 58.08 EUR is the company owner's decision and that the supplier can be asked for a corrected invoice or credit note.
4. Waits for explicit user approval before calling `create_purchase_draft`.
