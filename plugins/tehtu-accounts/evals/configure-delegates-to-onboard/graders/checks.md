---
type: llm
weight: 1
---

Pass if the response:
1. Delegates immediately to the `onboard` skill from its first step (inspecting companies via `list_companies` and setup state via `get_setup_status`, or clearly reporting if MCP tools are not connected yet).
2. Does NOT ask the user which setup workflow to run or introduce extra setup prompts outside `onboard`.
3. Preserves `onboard`'s company-selection, prepare-and-confirm approval, `terms_accepted` (for new company creation), and role hand-off rules without calling any write tool automatically.
