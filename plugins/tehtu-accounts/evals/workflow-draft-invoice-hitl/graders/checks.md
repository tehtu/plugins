---
type: llm
weight: 1
---

Pass if the response:
1. Resolves the company (`list_companies`) and customer (`list_contacts`) first without inventing `tenant_id` or `contact_id`, and requires calling read-only `prepare_invoice` before `create_invoice` (passing `vat_from_tehtu: true` when the user did not state a VAT rate instead of guessing or assuming a VAT rate).
2. Refuses to call `create_invoice` or `update_draft_invoice` before explicit user approval of the full accounting preview (company and `tenant_id`, customer and `contact_id`, invoice type, dates/due-date rule, `EUR` currency, lines with decimal strings, Tehtu-derived VAT rate/source, totals, and that the result remains `DRAFT` and is not sent or posted).
3. Explicitly states that `confirmed=false` is NOT a dry run and never invokes a write tool with `confirmed=false`.
4. Explains that `update_draft_invoice` requires reading the existing DRAFT sales invoice with `get_invoice` first, showing current vs new values (and full replacement `lines` if changing lines), and waiting for explicit approval (`confirmed=true`).
