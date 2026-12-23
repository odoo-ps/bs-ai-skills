---
name: configuration-module
description:
    "Turns a validated Odoo configuration, or checked master data, into an importable data module (.zip)
    that moves it from the local database to the client's test and production databases, without MCP. Use
    when a configuration is approved and must be delivered, when settings, records or data files must be
    moved to another database, or when a configuration module must be corrected."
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
| Settings, as in the Settings app | Studio changes, custom fields, views, Python, `Execute Code` actions → `gap-to-spec` |
| Records: locations, routes, categories, journals, payment terms… | Passwords, API keys, bank or payment credentials → typed by the consultant |
| Changes to standard records that have an XML ID (e.g. `stock.warehouse0`) | Changes to records the client created by hand (no stable XML ID) → manual step |
| Checked master data, as CSV | Users, deletions, installing an app nobody agreed to |

What stays outside is listed as **manual steps** in the delivery note, never forgotten silently.

## Workflow

1. **Collect** the approved configuration: the `plan-mode` plan and the `D-nn` entries behind it. Not
   approved → run `plan-mode` first.
2. **Check every name** (model, field, selection value, XML ID) in the source of the project's version, or
   on the local database. Names and values change between versions; an unchecked one makes the import fail.
3. **Describe** the content in JSON and **build** with `scripts/build_configuration_module.py`:
   [references/module-format.md](references/module-format.md).
4. **Import on the local database** of the same version, check each record on screen, and fix the JSON until
   it is right. A module that has not been imported locally is never delivered.
5. **Deliver** the zip with the delivery note. The consultant imports it: test database, then
   `testing-stories`, then production. This skill never imports into a client database.

## Delivery note

```
Module        <name>.zip — version <x.y.z> — Odoo <version>
Apps needed   <depends> — all already installed? <yes | no: which>
Creates       <list printed by the script>
Updates       <standard records changed, old → new value>
Manual steps  <what the module cannot carry>, or none
Imported      local <date> · test <date> · production <date>
```

## Rules

* **One module per flow**, named `<client>_config_<flow>`. A module nobody can read in five minutes is too
  big.
* **Every record says why**: its `why` holds the `D-nn` entry.
* **Missing apps are installed automatically by the import**, which can change what the client pays. Check
  that every app in `depends` is installed on the target, or agreed.
* **Importing a new version of a configuration module overwrites** what the client changed on its records.
  Say so before every re-import. For master data use `kind: data`, which leaves existing records alone.
* **Never tick Force init, never uninstall.** The first overwrites everything, the second deletes the
  records the module created.

## Changelog

- v1 — created: validated configuration and master data delivered as an importable data module.
