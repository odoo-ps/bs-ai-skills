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

## If the script cannot run

Give the consultant the same content as a click-by-click guide (app ‣ menu ‣ field ‣ value). Do not write
the module by hand: the checks are the point.
