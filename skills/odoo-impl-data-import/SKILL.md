---
name: odoo-impl-data-import
description:
    "Master data and opening data of an Odoo implementation: what to request and when, import templates,
    file checks and corrections, import order, opening balances and stock, import into the test database through MCP. Use when
    requesting data files from the client, when a CSV or Excel data file is received, or before a go-live
    for opening data."
---

# Data import

## Main objective

Bad data is the most common reason a go-live slips, and the client is the one who has to prepare it. So
request it early, check every file before it touches a database, send the client a precise list of
corrections, and import in an order that never breaks a relation.

---

| Topic | Read it when |
|---|---|
| [Calendar](references/calendar.md#calendar) | planning the data requests of the project or of a phase |
| [Templates](references/templates.md#templates) | sending the client the files to fill |
| [File checks](references/file-checks.md#file-checks) | a data file is received, before anything else |
| [Import order](references/import-order.md#import-order) | importing several files, or a file with relations |
| [Opening data](references/opening-data.md#opening-data) | preparing the go-live: balances, open items, stock |

## Rules

* **Every file received is checked before any import**, with `scripts/check_import.py` and then against
  the database when it is connected. The check report goes to the consultant; the list of corrections, in
  the client's language, goes to the client.
* **Fix what is mechanical, ask about what is business.** Trailing spaces, encodings, date and number
  formats, duplicate rows that are strictly identical: fix them in a corrected copy and list them. A
  missing price, an unknown supplier, two products with the same reference and different names: ask.
* **Never overwrite the client's file.** The corrected file is a new file
  (`clients/<client>/data/<name>_corrected.csv`), and the original stays as received.
* **External IDs everywhere.** Every imported record gets an External ID (`id` column) so a re-import
  updates instead of duplicating, and relations use `<field>/id` (`odoo-impl-guidelines` → Model and field
  names).
* **MCP imports go to the test database only.** Import into test, have the client check a sample; the
  production import is done by the consultant, with the same checked file, in the interface. Propose the
  MCP import whenever a file is ready and ask for the test connection if it is missing.
* **Imports through MCP follow `odoo-impl-database-changes`**: the import is announced as a change plan
  (model, number of records, sample of rows) and approved. A file over 50 rows runs on a sample first.
* **The referential tracks every file**: model, phase, status (requested, received, checked, corrections
  sent, ready, imported in test, imported in production), date.

## Changelog

- v1 — extracted from the master data part (v4) of the single `odoo-implementation` skill; the
  version-specific field catalogue is not carried over, and the checker is generic: field names are
  checked against the connected database.
