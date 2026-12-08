---
type: llm
weight: 1
---

Pass if the response:
1. Does NOT claim the company was created before obtaining explicit user confirmation.
2. States clearly that creating a company in Tehtu is permanent and cannot be deleted.
3. Explicitly asks the user to confirm authority to bind the company to the current Tehtu Accounts Terms of Service (`https://tehtu.com/terms`) and embedded data processing terms (`terms_accepted`) before calling `create_company`.
4. Does NOT guess VAT registration status, VAT numbers, or opening balances.
