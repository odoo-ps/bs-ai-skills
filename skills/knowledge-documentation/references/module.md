# The Knowledge module

## Build it

```bash
python3 scripts/build_knowledge_module.py sop.json <output-folder> --zip
```

`sop.json`:

```json
{
  "module": "acme_sop_knowledge",
  "title": "ACME — Standard Operating Procedures",
  "version": "1.0.0",
  "author": "Odoo",
  "root": {
    "id": "sop_root",
    "name": "Standard Operating Procedures",
    "icon": "📘",
    "permission": "write",
    "body": "<p>How these procedures are organised and who owns them.</p>"
  },
  "sections": [
    {
      "id": "sop_otc",
      "name": "Order to cash",
      "icon": "🛒",
      "body": "<p>Purpose of the flow, roles, list of SOPs.</p>",
      "articles": [
        {"id": "sop_otc_01", "name": "OTC-01 Create a quotation", "icon": "📝", "body": "<table>…</table>"}
      ]
    }
  ]
}
```

* `module`: technical name, lowercase letters, digits and underscores, starting with a letter; the
  client's short name + `_sop_knowledge`.
* `id`: XML ID of each article, unique in the module, lowercase with underscores, starting with `sop_`.
  Keep the IDs stable: they are what lets a later version of the module add articles without duplicating
  the existing ones.
* `permission` of the root: `write` (internal users can edit, the default), `read` (they can only read)
  or `none` (only members). Ask the consultant when the client did not say.
* `body`: the SOP in XHTML ([sop-template.md](sop-template.md)).

## What the script produces and checks

```
acme_sop_knowledge/
  __init__.py
  __manifest__.py        depends on 'knowledge' only; data module, no Python code
  data/knowledge_articles.xml
  data/keep_records.xml          keeps the articles if the module is uninstalled
```

* All records are `knowledge.article`, inside `<data noupdate="1">`: once imported, a later upgrade of
  the module never overwrites an article, so the client's edits are kept (unless **Force init** is ticked
  at import: never tick it).
* The root has no parent and an internal permission (Knowledge requires it for root articles); sections
  and SOPs are children and inherit the root's access rights.
* `parent_id` only refers to articles of the module itself. The script refuses: duplicate IDs, unknown
  parents, bodies that are not well-formed XHTML, scripts or event attributes in bodies, and anything
  that is not a `knowledge.article` record.

## Adding SOPs later

Add the new articles to the same JSON with new IDs, raise `version` (1.0.0 → 1.1.0) and rebuild. On
upgrade, the new articles are created and the existing ones are left as they are. To change an SOP
already imported, edit it in Knowledge: the module does not overwrite it.

## Delivery note for the consultant

* The list of articles created (tree with titles).
* Import: **Apps ‣ Import Module** (developer mode), on the local database first, then the client's test
  database, then production. Leave **Force init** unticked. Check the tree and a few articles each time.
* The Knowledge app must be installed before the import.
* **Uninstalling**: the articles stay, with the client's edits, because each one also has an external ID that no
  module owns (`__import__.…`). Only for modules built with skill version 5.1 or later: an older one deletes its
  articles. Try it on the test database first. Do not import the module again afterwards: the articles would be
  created a second time.
