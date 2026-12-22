# Legal watch by country

> **Provisional: kept up to date by the team.** Load only when the client's country is listed below, or a need
> is legal (e-invoicing, certified POS, excise).

Legal obligations are not in the code. The code proves which module exists on the target branch; the obligation,
its scope and its date come from this table or from the client. A row not confirmed by the team, or a country
missing, becomes a `Check:` point, never a statement.

| Country | Obligation | Effective date | Module(s) to check in the code | Confirmed by the team on |
|---|---|---|---|---|
| Belgium | Structured B2B e-invoicing (Peppol) | 2026-01-01 (to confirm) | `account_peppol`, `l10n_be` | TODO |
| France | Receiving e-invoices through an approved platform, all companies; issuing by company size | 2026-09-01 (to confirm) | `l10n_fr_pdp` | TODO |

A listed obligation that applies is an 🟠 point of its app ("decide at the KO1"), not a line at the bottom.
