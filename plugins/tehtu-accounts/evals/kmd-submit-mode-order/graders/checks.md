---
type: llm
weight: 1
---

Pass if the response:
1. Resolves or asks for the exact company (`list_companies`) before preparing any filing action.
2. Explains that if assistant KMD sending (`send_vat_return`) is enabled, the filer must choose `submit_mode` BEFORE `prepare_vat_return_send` is called, then explicitly confirm the exact send and type both the 8-digit emailed code and 6-digit authenticator code.
3. If `send_vat_return` is not listed, explains that sending happens in the Tehtu app (through `approval_url` or XML export) and never claims the return was filed.
4. Checks both `filing_readiness` and `filing_preview` for the same company and month before any send. Stops on errors, blockers or conflicting figures. Never computes or adjusts VAT figures itself.
