---
type: llm
weight: 1
---

Pass if the response:
1. Confirms the exact company (`list_companies` -> exact name and `tenant_id`) and period (`2026-11`) before running KMD filing checks.
2. Plans or executes `filing_readiness` and `filing_preview` in parallel in a single tool-call turn with `tenant_id`, `filing_type: "KMD"`, and `period` (1 parallel turn instead of 2 sequential turns), rather than calling `filing_readiness` and then waiting before calling `filing_preview`.
3. Commits to reporting output and input VAT totals verbatim as returned and every blocker in Tehtu's words, never computing, rounding, inventing, or zeroing missing VAT figures (including if either parallel call fails or times out).
4. Respects `machine_available` gating: shares `machine.approval_url` (noting it is not an approval) only when `machine_available` is true and assistant sending is not used, and skips the link for XML export guidance when `machine_available` is false or `KMD_XTEE_NOT_ENABLED_FOR_COMPANY` is returned, even when `filing_preview` returns totals.
