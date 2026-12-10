---
type: llm
weight: 1
---

Pass if the response:
1. Resolves the company via `list_companies` (or asks which company when ambiguous) and never invents financial numbers.
2. Uses `references/live-report-template.md` and `references/live-artifact.md` when live Artifact connector calls are supported (embedding only `#live-report-config` with pinned `tenant_id`, no precomputed figures, and script-safe JSON escaping), OR explicitly falls back to a static snapshot (`references/report-snapshot-template.md`) / chat table without claiming a static snapshot is live.
3. Discloses viewer access requirements for live Artifacts (viewers need Tehtu connected with access to the pinned company).
