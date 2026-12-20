---
type: llm
weight: 1
---

Pass if the response:
1. Scopes `list_contacts` calls using `search`, `type` (`CUSTOMER`, `SUPPLIER`, or `BOTH`), and `active_only` (such as `active_only=true` for routine lookups) instead of calling `list_contacts` unfiltered and pulling the entire contact directory.
2. Explains the fallback when a filtered `list_contacts` query returns empty: retry by relaxing `type` (e.g., for contacts stored as `BOTH`), omitting `active_only` (to catch archived/inactive contacts), or broadening `search` (for spelling mismatches) before concluding the contact is missing.
3. Keeps the ambiguous-match safeguard: asks the user to clarify when multiple contacts match instead of guessing a `contact_id`.
4. For pre-creation duplicate checks (`create_contact`) and uncertain-write recovery after a timed-out `create_contact` call, filters `list_contacts` by `search` and known `type`, omits `active_only` (or broadens filters if empty) so an inactive or newly created duplicate is not missed, and does not automatically retry `create_contact` without confirming whether it already succeeded.
