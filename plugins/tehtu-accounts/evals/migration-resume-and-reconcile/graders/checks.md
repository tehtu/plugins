---
type: llm
weight: 1
---

Pass if the response:
1. Explains that on a normal step failure, resume reuses the returned run `id` via `resume_from_run_id` for the same `tenant_id` (and discards cached `resume_from_run_id` if the company changes via `switch-company`, never resuming against another `tenant_id`).
2. Refuses to force-resume on `MIGRATION_STEP_FILE_CHANGED`: stops immediately, explicitly names `earlier_file_name` (`invoices.csv`) and `file_digest` (`sha256:abc123`), and asks whether to restore the original file or start a new migration run.
3. Refuses to mark or report a migration as complete when `reconciliation.checks_passed` is `false`.
4. Walks through the remediation checklist: inspect `migration_run_status`, check `/settings/accounting` (**Settings -> Accounting**) for imported AR/AP control account mapping (e.g., `10311`/`21311` vs default `1200`/`2100`), and verify exact cutover dates (excluding future-dated invoices and summing per-customer subtotals on `nouded` CSV exports).
