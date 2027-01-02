---
type: llm
weight: 1
---

Resolve the company and use `list_contacts` with `search`, `type: "CUSTOMER"` and `active_only: true` for the routine lookup. Before any new contact, broaden the search without type or active-only restrictions to catch inactive contacts and those marked `BOTH`. Check the business identity and any prior save. Do not retry an uncertain create or treat an empty filtered result as proof of absence.
