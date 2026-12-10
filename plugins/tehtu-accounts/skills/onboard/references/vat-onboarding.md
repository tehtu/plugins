# VAT registration, grouped VAT onboarding, and VAT on sales

Read this reference before calling `prepare_vat_registration`,
`prepare_vat_setup_defaults`, or recording `sales_vat_default`.

## Individual VAT registration

Use `prepare_vat_registration`, then `set_vat_registration`.
`vat_status_confirmed` must be the user's own statement: never infer or pre-set
it, and ask for the VAT number, effective date, activity, and EMTAK code when
missing.

## One approval for VAT onboarding

When the user wants VAT onboarding, one explicit approval may cover the exact
registration, required ledger accounts, and posting mappings in one review. This
uses the existing prepare/commit tools sequentially; it is not an atomic batch.
It does not authorize bank accounts, invoices, payments, other settings, or an
inferred VAT-on-sales declaration. The usual individual review remains valid.

1. Select the company by returned name and `tenant_id`; read `get_setup_status`,
   `get_company_settings`, and `get_chart_of_accounts`. Use
   `prepare_vat_setup_defaults` when listed to review existing mapping choices
   and missing VAT accounts. For a pending registration, supply the owner-stated
   prospective `vat_registered` to the planner. Preserve configured accounts,
   including custom ones; any replacement needs an explicit before/after
   proposal and approval. Use registration facts the user already stated without
   asking again; ask only for missing facts and unresolved accounting decisions.
   `vat_status_confirmed=true` must reflect the user's own statement, never an
   inference or a pre-ticked answer. Never infer registration, date, VAT number,
   activity, or EMTAK code. Show template account proposals from
   `prepare_vat_setup_defaults` explicitly for approval; ask the user or
   accountant about unresolved codes or ambiguous choices. The default chart can
   lack an input VAT account; input VAT needs an active ASSET account, not a
   guessed or unsuitable account.
2. Call `prepare_vat_registration` with the user's facts and
   `prepare_ledger_account` for every proposed new account. Prepare existing
   account mappings with `prepare_accounting_defaults` wherever their target
   accounts already exist. A mapping to a proposed account cannot yet have
   commit arguments: show it as a pending mapping identified by that proposal's
   exact code, name, `account_type`, and parent (code/name/type or explicitly no
   parent), with its real current value from company settings and the chart.
   Never fabricate an account UUID or a prepared mapping preview.
3. Present **one human-readable review**: selected company name and ID;
   registration before/after and prepare consequences; every existing account
   reused or replaced; every new account's exact code/name/type/parent and any
   supplied description; and every posting mapping's before/after, including an
   absent input VAT mapping. Include all prepare warnings. Clearly identify
   already configured values as unchanged, and the mappings that await account
   creation. Ask once for explicit approval of this whole displayed proposal and
   wait. That approval also confirms the user's displayed registration
   statement; do not ask for a duplicate attestation. A request to "finish
   setup" alone is not approval of these values.
4. Commit only the approved scope. Use `set_vat_registration`, `create_account`,
   and `update_accounting_defaults` through their existing prepare/commit pairs,
   in dependency order. **Before every grouped write**, rerun
   `prepare_vat_setup_defaults` for the same company and prospective
   registration. Compare the entire live company and chart review with the
   approved values, including existing account identities and parents. Allow
   only verified results of completed steps. Then refresh the individual prepare
   and compare it too. The individual mapping preview alone omits company name
   and account parents. After creating an account, verify the result and current
   chart against its exact approved code/name/type/parent, and use only that
   verified assigned ID in the mapping prepare. If the result is ambiguous, stop
   and reconcile.
5. Compare **every fresh preview** with the saved approved review: exact
   company; registration before/after for that step; mapping before/after;
   existing account identity; new account code/name/type/parent and description;
   and consequences. Previous writes changing their own already approved fields
   are expected, but must be verified as completed. A refreshed
   `expected_updated_at`, `review_digest`, or ID assigned to the exact approved
   new account is technical bookkeeping and needs no additional approval. Never
   ignore a changed existing mapping, renamed/retyped/reparented account, new
   warning, or any other business-value difference. When business values still
   match, send that fresh `commit_arguments` **unchanged** plus `confirmed=true`,
   using the one explicit grouped approval.
6. Stop remaining writes on material drift, conflict, refusal, or an uncertain
   result. Report the exact completed steps, failed or uncertain step, and
   pending steps; some changes may already be saved. Do not roll them back,
   overwrite a changed choice, retry stale arguments, or claim atomic success.
   Reconcile uncertainty with read tools before proceeding. Show any changed
   business details and obtain new approval before further writes. Finish by
   reading the settings/chart and setup status to verify the approved outcome.

## VAT on sales (`sales_vat_default`)

`get_setup_status` shows the step `sales-vat-default` as `needs_decision` while
the owner has recorded nothing (or a "not registered" statement is for an
earlier year). The declaration `sales_vat_default` is **the company owner's own
statement about their own tax position**. Never choose or infer an answer, never
record one to make an invoice go through, and never answer for the user: ask
each question in the user's words and record only what the user said.

Five answers and nothing else are sent:
- `treatment`: `standard`, `not_registered`, or `ask`;
- `cash_accounting`: "Do you use cash-based VAT accounting, where you pay VAT
  when your customer pays?";
- `sales_profile`: "What do you sell?" (`standard_only`,
  `standard_and_reduced_products`, or `special`);
- `invoices_after_supply`: the statement that invoices follow the supply within
  the days the law sets and that customers' advance payments are recorded in
  Tehtu;
- `not_obliged_year`: the current year's statement that the company is not
  registered for VAT and does not have to be, and that all of the year's sales
  are in Tehtu or in the adjustment figure.

Call `prepare_invoice_settings` with `sales_vat_default`, show `show_to_user`
(each answer exactly as it will be stored, what Tehtu will then fill in, and
what it will still ask), ask for approval, then call `update_invoice_settings`
with `commit_arguments` unchanged plus `confirmed=true`. It is never callable in
one step. Tehtu records who approved it and when. Only an owner or admin can
record it. If Tehtu refuses the answers (`TENANT_VAT_DEFAULT_*`), nothing was
saved: report it plainly and ask whether Tehtu should ask for the VAT of every
line instead (`treatment: "ask"`); never change an answer yourself.
`get_company_settings` shows the recorded answers, who confirmed them and when,
and whether Tehtu's VAT rule uses them (unknown for a viewer's connection).
