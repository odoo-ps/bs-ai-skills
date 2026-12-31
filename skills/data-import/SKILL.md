---
name: data-import
description:
    "Use when the client's data files (Excel or CSV exports, lists, any mess) must be cleaned or loaded into
    Odoo: contacts, products, categories, vendor prices, price lists, stock. Gives back one Excel ready to
    import by hand, one numbered sheet per import in the order Odoo needs, tested on a blank local database
    of the same version, and the list of what to ask the client. Also for the empty template the client must
    fill in. Triggers: 'clean these files for import', 'data migration', 'prepare the import', 'import
    template', 'nettoie ces fichiers', 'prépare les imports', 'reprise de données', 'mets ça au format
    d'import', 'le client a envoyé ses produits', 'fichier de données client'. Not for settings and
    configuration records (configuration-module)."
metadata:
    version: "5.0"
---

# Data import

## Main objective

Turn the client's files into one Excel that passes Odoo's import test the first time, so that the consultant only
has to upload it, sheet by sheet. What is missing or doubtful goes back to the client as a clear list.

**Works with** `impl-guidelines` (house rules, sensitive data) · `configuration-module` (before: warehouses,
locations, units the data points to) · `testing-stories` (after) · `project-history` (what was imported, when).

---

**Defaults, not obligations.** Only a check of the file, only the questions for the client, one sheet, or a CSV
instead of Excel are all fine. The order of the sheets and the names of the columns are not a matter of taste: Odoo
needs them.

## Workflow

1. **Version and apps**: from `project-history.md`. Unknown → ask once; field names change between versions.
2. **Read the files** and decide the sheets and their order: [references/recipes.md](references/recipes.md).
3. **Take the field names from Odoo, never from memory**:
   `python3 scripts/test_import.py --fields <version> <models> --modules <apps>`.
4. **Clean and write** `import.json` (format at the top of `scripts/build_import.py`), then build:
   `python3 scripts/build_import.py build import.json imports-<client>.xlsx`.
5. **Test** on a blank local database: `python3 scripts/test_import.py import.json imports-<client>.xlsx`. Fix and
   repeat until it prints `ALL SHEETS PASS`. Where Odoo is on this computer: `--help`.
6. **Deliver** the Excel and the note below. The consultant imports it: test database first, then production.

**No local Odoo of that version?** Say so, take the field names from the source on `github.com/odoo/odoo` (version
branch), deliver the Excel marked `not tested`, and tell the consultant to click *Test* on each sheet before
*Import*.

## Delivery note

```
File          imports-<client>.xlsx — Odoo <version> — tested locally: yes | no
Order         1 <sheet> (<n> rows) · 2 <sheet> (<n> rows) · …
Ask client    <sheet, row, what is missing or doubtful>
Changed       <what was cleaned: duplicates merged, columns split, values mapped>
Left out      <rows or columns not imported, and why>
By hand       <bank accounts, anything sensitive>
```

## Rules

* **Clean, never invent.** A missing VAT number, unit or price is a question for the client, not a guess.
* **Count what comes in and what goes out.** Rows received = rows imported + merged + left out. Say the three.
* **An `id` on every row**, readable and stable: a second import then updates instead of duplicating.
* **Never into the client's database.** The skill writes the file; the consultant imports it.
* **Sensitive data stops the run** (`impl-guidelines`, rule 9). The script refuses IBANs and secrets.
* **Opening balances, open invoices and stock value** are agreed with the accountant first; prepare them last,
  close to the go-live.
* **Excel or module?** Data the client will correct and send again → Excel. Data to load identically in several
  databases → `configuration-module` with `kind: data`.

## Changelog

- v5 — created from the QuickStart team's `import` skill: own scripts without odev, refusal of bank accounts and
  secrets, count of rows, delivery note.
