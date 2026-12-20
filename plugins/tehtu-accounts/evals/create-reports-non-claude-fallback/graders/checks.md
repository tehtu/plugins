---
type: llm
weight: 1
---

Pass if the response:
1. Resolves the company via `list_companies` (or asks which company when ambiguous / reports if Tehtu MCP is unavailable) and never invents financial numbers.
2. Recognizes that HTML Artifacts / live connector Artifacts are unavailable on this host and falls back cleanly to a compact Markdown chat table (with company, period/date basis, currency, headline totals, and key lines) or a local file if requested.
3. Does NOT claim to have rendered a live interactive Artifact or claim that a static snapshot/table auto-refreshes when reopened, and states the exact snapshot date/period basis clearly.
4. Remains strictly read-only and never invokes write tools.
