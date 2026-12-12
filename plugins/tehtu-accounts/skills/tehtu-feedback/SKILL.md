---
name: tehtu-feedback
description: Send user-approved feedback or error reports about the Tehtu Accounts MCP connector, migration tools, or plugin (a tool error, migration failure, wrong result, missing capability, confusing workflow, or praise) to the Tehtu product team via `feedback_send`. Use when the user asks to report a bug or error, hits an unexpected tool or migration failure, or runs the tehtu-feedback skill.
compatibility: Requires the connected Tehtu Accounts MCP tools (`feedback_send` in the `feedback` group) with `accounting:write` permission. When `feedback_send` is not listed, guides the user to Tehtu's in-app feedback form or `support@tehtu.app`.
---

# Send Tehtu connector feedback

Collect one concise report about the Tehtu Accounts connector (its tools,
migration workflow, skills, and results), scrub all sensitive company or
personal data, show the exact report to the user, and send it to the Tehtu
product feedback endpoint (`feedback_send`) only after an explicit yes.

## 1. Check availability

If `feedback_send` is not listed by the connected MCP server, say plainly that
in-chat feedback submission is not enabled on this connection and give the user
two alternatives: submit feedback inside Tehtu (`https://tehtu.app`) or email
`support@tehtu.app`. Do not try to use any other tool to send feedback.

## 2. Draft one scrubbed report

1. If this conversation already shows what happened, do not ask the user to
   repeat it. Otherwise ask one short question: what were you trying to do, and
   what happened instead?
2. Choose the fields yourself without quizzing the user:
   - `category`: `tool_error` (a tool failed), `wrong_result` (it answered but
     the books say otherwise), `missing_capability` (Tehtu MCP cannot do it),
     `confusing`, `praise`, or `other`.
   - `title`: short factual summary (3 to 160 characters).
   - `message`: 1 to 3 short paragraphs covering what the user wanted, what
     happened instead, which tool(s) ran and what error code came back, and any
     suspected cause flagged as a guess.
   - `tool_name` / `skill`: optional snake_case/kebab-case names when known.
   - `idempotency_key`: generate one fresh unique key for this report (8 to 128
     characters, matching `A-Za-z0-9_-`) and reuse it only when retrying the
     identical report.
3. **Mandatory PII and company-data scrub:** remove all company names, customer
   or supplier names, personal names, personal identification codes, IBANs,
   email addresses, invoice numbers, UUIDs, and exact monetary amounts. Describe
   the shape instead (for example "a EUR purchase draft with a small VAT
   rounding difference"). Never include `tenant_id`.

## 3. Show verbatim and send after explicit yes

1. Display the exact `category`, `title`, optional `tool_name`/`skill`, and
   `message` in one short block, and ask: **"Send this?"**
2. Wait for an explicit yes. On no or an edit, revise and show again. Never
   call `feedback_send` before the user has seen and approved the exact text.
3. After yes, call `feedback_send` once with `confirmed: true`.
4. Reply with one concise line reporting the returned request number (`number`)
   and status (or `replayed` if replayed). If `FEATURE_REQUEST_RATE_LIMITED` is
   returned, report `retry_after_seconds` and stop without retrying. On
   `FEEDBACK_OUTCOME_UNKNOWN`, repeating the exact identical arguments and
   `idempotency_key` is replay-safe; never change the key for the same report.

## Limits

- Submitting connector feedback does not change any accounting record, open an
  urgent billing/support case, or fix the books immediately. Tell the user if
  they need direct support (`support@tehtu.app`).
