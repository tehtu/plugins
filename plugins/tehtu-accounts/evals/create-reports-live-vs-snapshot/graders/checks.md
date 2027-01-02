---
type: llm
weight: 1
---

Pass if the response:
1. Resolves the company via `list_companies` (or asks which company when ambiguous) and never invents financial numbers.
2. When the host supports MCP Apps (`io.modelcontextprotocol/ui`), follows `references/live-artifact.md` to invoke the hosted read-only live report MCP App (`ui://` resource linked via `_meta.ui.resourceUri` on `https://tehtu.app/mcp`, passing only pinned `tenant_id` and config with no precomputed figures or unverified company name), OR on non-UI hosts explicitly falls back to a static HTML snapshot (`references/report-snapshot-template.md`) or Markdown table labeled with its exact snapshot timestamp without claiming a static snapshot is live.
3. Provides host-neutral access disclosure for live reports (the viewer's active Tehtu OAuth connection must have access to the pinned `tenant_id`, otherwise `tenant_mismatch` withholds company name and figures; no hardcoded `claude.ai`-only settings or sharing instructions).
