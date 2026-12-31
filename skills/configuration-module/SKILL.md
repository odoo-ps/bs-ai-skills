---
name: configuration-module
description:
    "Use when an Odoo configuration or data must reach another database: the user wants settings or
    records (warehouse, routes, locations, categories, journals...) delivered as an
    importable module (.zip), or asks how to move what was set up locally to the test or production
    database. Also when MCP or direct access to a client database would be the easy way: this is the
    allowed way. Triggers: 'make a module of this configuration', 'move the config to production', 'fais
    un module', 'génère le module de config', 'passe la config en prod', 'importe la configuration',
    'configure la base du client'. Not for
    client data files (data-import), custom fields, views or code (gap-to-spec), nor for articles
    (knowledge-documentation)."
metadata:
    version: "6.0"
---

# Configuration module

## Main objective

Configure once, on the local database, then deliver exactly the same thing everywhere. A module replaces
clicks nobody can retrace: its content is readable, reviewed before import, and identical in test and in
production.

**Works with** `impl-guidelines` (house rules, no MCP) · `plan-mode` (approval before building) ·
`functional-technical-challenge` (the standard option chosen) · `project-history` (decisions, `Config`
entries) · `testing-stories` (after the import).

---

## What goes in

| In the module | Not in the module |
|---|---|
| Settings, as in the Settings app | Studio changes (Custom plan) → made by hand, listed as manual steps; views, Python, `Execute Code` actions → `gap-to-spec` |
| Records: locations, routes, categories, journals, payment terms… | Passwords, API keys, bank or payment credentials → typed by the consultant |
| Changes to standard records that have an XML ID (e.g. `stock.warehouse0`) | Changes to records the client created by hand (no stable XML ID) → manual step |
| Checked master data, as CSV, when it must be identical in several databases (else `data-import`) | Users, deletions, installing an app nobody agreed to |

What stays outside is listed as **manual steps** in the delivery note, never forgotten silently.

## The client's plan

* **Custom plan**: use the module.
* **Standard plan** (Odoo Online only): import, check, then uninstall the module, so that no custom module stays in
  the database. Whether Odoo accepts the import on this plan, and without changing it, is to be confirmed internally
  the first time; record the answer in `project-history.md`. Refused → deliver a click-by-click list of the settings
  with the menu paths, and the records as an Excel (`data-import`).

## Uninstalling the module keeps the configuration

Odoo normally deletes the records of a module when it is uninstalled. The modules built here prevent it: each record
also gets an external ID that no module owns (`__import__.<module>_<id>`). Records, settings and changes to standard
records all stay. [How and why](references/module-format.md#external-ids-and-uninstall).

* Uninstall when the flow is accepted and no new version is expected. Until then keep it: it is how the next version
  finds its records.
* **Only for modules built by the script from skill version 5.1 on.** For an older one, import a 5.1 build of the same
  module (same name, same ids) first, then uninstall.
* Try the uninstall on the local or test database first, and check that the records are still there.

## Workflow

1. **Collect** the approved configuration: the `plan-mode` plan and the `D-nn` entries behind it. Not
   approved → run `plan-mode` first.
2. **Check every name** (model, field, selection value, XML ID) in the source of the project's version, or
   on the local database. Names and values change between versions; an unchecked one makes the import fail.
3. **Describe** the content in JSON and **build** with `scripts/build_configuration_module.py`:
   [references/module-format.md](references/module-format.md).
4. **Import on the local database** of the same version, check each record on screen, and fix the JSON until
   it is right. A module that has not been imported locally is never delivered.
5. **Several modules? Bundle them**: one zip to import, `<client>_config_all.zip`:
   `python3 scripts/bundle_modules.py <client>_config_all.zip <module>.zip <module>.zip …`. Do it whenever a session or
   a phase gives more than one module, the Knowledge module included, and rebuild it when one of them changes. Import
   the bundle locally too. [How it works](references/module-format.md#one-zip-for-everything)
6. **Deliver** the bundle with one delivery note, and the separate zips for a later correction of a single flow. The consultant imports it: test database, then
   `testing-stories`, then production. This skill never imports into a client database.

## Delivery note

```
Module        <name>.zip — version <x.y.z> — Odoo <version>
Apps needed   <depends> — all already installed? <yes | no: which>
Creates       <list printed by the script>
Updates       <standard records changed, old → new value>
Manual steps  <what the module cannot carry>, or none
Uninstall     <yes, after acceptance | no: kept for the next version>
Imported      local <date> · test <date> · production <date>
```

## Rules

* **One module per flow, one zip to import.** Modules are named `<client>_config_<flow>` and stay small enough to
  read in five minutes; the bundle spares the consultant the repeated imports.
* **Every record says why**: its `why` holds the `D-nn` entry.
* **Missing apps are installed automatically by the import**, which can change what the client pays. Check
  that every app in `depends` is installed on the target, or agreed.
* **Importing a new version of a configuration module overwrites** what the client changed on its records.
  Say so before every re-import. For master data use `kind: data`, which leaves existing records alone.
* **Never tick Force init**: it overwrites everything, the client's changes included.
* **Never give a record the prefix of an Odoo module** (`stock.my_location`): the next update of that app deletes it.

## Changelog

- v6 — `bundle_modules.py`: all the modules of a project in one zip, a single import.
- v5.1 — records survive the uninstall of the module (second external ID, tested on Odoo 20.0); a new version now
  really updates standard records, which Odoo used to skip without a message.
- v5 — check the plan before importing a module, with a fallback; client files go to `data-import`.
- v4 — description with trigger phrases; checked with Odoo 20.0's own counter: the modules of this skill add
  no line of custom code (settings, records and CSV are not counted).
- v1 — created: validated configuration and master data delivered as an importable data module.
