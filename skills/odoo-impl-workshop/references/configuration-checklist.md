# Configuration checklist

## Content

* Ordered list of what to configure for the phase, grouped by app and in dependency order: company and
  localisation, then settings, then master records (warehouses, operation types, journals, taxes), then
  the flow-specific records (routes, approval rules, quality points, email templates).
* Each line: what · where (app and setting or menu) · value · the need it answers (fit-gap #).
* Manual prerequisites (things that cannot or should not be done through MCP: installing an app,
  payment provider credentials, a bank connection) are listed separately with their owner.

## Execution

* **Propose to configure the test database directly through MCP** ("I can set this up in the test
  database"); if there is no connection, ask for the MCP connection to the test database
  (`odoo-impl-database-changes`). Production is never configured through MCP.
* Every line done in test goes to the "to redo in production" list of the referential, written as a
  guide for the consultant, unless production is a copy of test made later.
* Any write through MCP follows `odoo-impl-database-changes`: the checklist is the plan the consultant
  approves, it is not an approval by itself.
* Every flow that the configuration changes gets its Knowledge article updated
  (`odoo-impl-database-changes` → Knowledge).
* Tick each line in the referential when it is done and checked, not when it is planned.
