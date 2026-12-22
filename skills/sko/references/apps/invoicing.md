# Invoicing / Accounting

**Modules** (hints only, confirm with `odoo_source.py where/find`): `account`, `account_accountant` (Enterprise), `l10n_<country>` and the country's e-invoicing modules, `account_online_synchronization` (Enterprise), `account_tax_python` (tax formulas).

## Watch for (can tip into dev or blow the hours)
- Special taxes (excise, eco-fees): fixed amount per unit is configuration; a formula (volume, alcohol %) is borderline; the legal rule always comes from the client or the accountant
- Bulk invoicing or refunds on a given date
- Accounting history to migrate
- Accountant not involved in the project
- Mandatory e-invoicing (`legal.md`)

## Decide early (hard to change later) → `Check:` points
- Invoicing only, or full accounting in Odoo; who keeps the books
- Fiscal localisation and special taxes (irreversible once entries exist)
- Numbering continuity with the current tool
