# Module format

## Build it

```bash
python3 scripts/build_configuration_module.py config.json <output-folder>
```

`config.json`:

```json
{
  "module": "acme_config_receipts",
  "title": "ACME — Receipts configuration",
  "version": "1.0.0",
  "odoo_version": "20.0",
  "author": "Odoo",
  "kind": "configuration",
  "depends": ["stock"],
  "settings": {"group_stock_multi_locations": true, "group_stock_adv_location": true},
  "records": [
    {"update": "stock.warehouse0", "model": "stock.warehouse", "why": "D-12 two-step receipt",
     "fields": {"reception_steps": "two_steps"}},
    {"id": "loc_quarantine", "model": "stock.location", "why": "D-13 quarantine before release",
     "fields": {"name": "Quarantine", "usage": "internal",
                "location_id": {"ref": "stock.stock_location_stock"}}}
  ],
  "csv": [{"model": "product.template", "file": "products.csv"}]
}
```

* `kind`: `configuration` (a new version updates the records) or `data` (a new version adds the new
  records and leaves the existing ones alone), for `records` and `csv` alike.
* `depends`: technical names of the apps the content needs.
* `settings`: field names of `res.config.settings`. Settings that install an app (`module_…`) are refused.
* `records`: `id` creates a record, `update` changes a standard one by its XML ID. Order matters: a record
  comes after the ones it refers to. Settings are applied first, CSV files last.
* `version`: raise it at every delivery. Keep the `id`s stable, or the import creates duplicates.

## Field values

| JSON | Meaning |
|---|---|
| `"text"`, `12.5`, `true` | Plain value; for a selection field, its technical value |
| `null` | Empty |
| `{"ref": "stock.stock_location_stock"}` | Link to one record |
| `{"set": ["…", "…"]}` | Replace the list of linked records |
| `{"add": ["…"]}` | Add to the list, keep what is there |
| `{"html": "<p>…</p>"}` | HTML field, well-formed |

A reference without a dot points to a record of this module; with a dot, to a standard record.

## CSV files

Header with technical field names and an `id` column; relations as `<field>/id`. Files are cleaned and
validated before they come here: this skill does not correct client data.

## What the import does (checked in the Odoo 20.0 source)

* **Apps ‣ Import Module**, in developer mode, by an administrator. The app `base_import_module` provides
  the menu.
* Only `.xml`, `.csv`, static files and translations are loaded. Python is ignored, so a module that needs it
  cannot go this way.
* Missing `depends` are installed first, without asking.
* Any error cancels the whole file, with the record at fault in the message.

## One zip for everything

```bash
python3 scripts/bundle_modules.py acme_config_all.zip acme_config_receipts.zip acme_config_sales.zip acme_sop_knowledge.zip
```

Odoo accepts several modules in one zip and installs them in the order of their `depends` (tested on 20.0). Each module
keeps its name and its records: they appear one by one in Apps, and a correction can still be imported alone.

The script refuses modules for different Odoo versions and two modules that give different values to the same setting or
the same field of a standard record. A module that uses a record of another one names it in `depends`
(`{"ref": "acme_config_receipts.loc_quarantine"}`).

An error cancels the modules of the bundle, but not the Odoo apps installed on the way: check the apps the script lists
as needed before the import.

## External IDs and uninstall

Tested on Odoo 20.0 Community: import, uninstall, then update of the app.

| External ID of a new record | Module uninstalled | App (`stock`) updated |
|---|---|---|
| `acme_config.loc_q` only | **deleted** | kept |
| `stock.loc_q`, prefix of an existing module | kept | **deleted**: Odoo removes what its own files no longer contain |
| `acme_config.loc_q` and `__import__.acme_config_loc_q` (this script) | kept | kept |

`__import__` is the prefix Odoo itself gives to records imported from Excel. The script adds two files:

* `keep_records.xml`, loaded last: gives each record its second ID;
* `find_records.xml`, loaded first: if the module comes back after an uninstall, it takes its records back instead of
  creating duplicates. That import rewrites them: changes made by the client in between are lost, `kind: data` included.

Changes to standard records (`update`) are written even when Odoo marks the record "do not update", then protected
from the next update of the app. With `kind: data` they are written at the first import only.

On another version than 20.0, repeat the uninstall test on the local database before relying on it.

## If the script cannot run

Give the consultant the same content as a click-by-click guide (app ‣ menu ‣ field ‣ value). Do not write
the module by hand: the checks are the point.
