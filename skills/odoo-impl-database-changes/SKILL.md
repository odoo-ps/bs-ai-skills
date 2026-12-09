---
name: odoo-impl-database-changes
description:
    "Protocol for configuring a client's TEST database through MCP: ask for the MCP connection to the test
    database, confirm it is test, announce the change plan and stop, execute only what was approved, report
    and verify, document the flow in Knowledge, and keep the list of what the consultant redoes in
    production. Use before creating or changing configuration, records, imports or Knowledge articles in a
    client Odoo database."
---

# Configuring the client's test database

## Main objective

Configuration through MCP saves the consultant hours, so propose it whenever there is something to
configure: "I can configure this directly in the test database." But a model with write access can do in
seconds what takes a day to undo, so it works **only in the test database**, step by step, with the
consultant approving every change. Production is always done by the consultant, from the list this skill
keeps.

---

## Test only, never production

* **MCP writes go to the test database only. Never to production**, whatever the request, the urgency or
  the size of the change. If the consultant asks for a write in production, decline, and deliver the
  change as a step-by-step guide for them to do in the interface.
* **Ask for the MCP connection to the test database** as soon as it exists (usually after the
  validation meeting), and whenever there is configuration to do and no connection: say what it enables
  and what it needs ([references/mcp-connection.md](references/mcp-connection.md)). Never ask for a
  connection to production.
* If the connected database is production, or you cannot confirm it is test, **do not write**. Say so,
  and ask for a connection to the test database.
* Reading a database needs no approval; writing always does.

## 1. Confirm the environment, before the first write of the session

* Clues: connector and database name, URL (`-test`, `-staging`, `.dev.odoo.com`, an Odoo.sh staging
  branch), what the referential says.
* Have the consultant **confirm it is the test database**, then record it in the referential header.
* **Without confirmation, it is production, and nothing is written.**

## 2. Announce the plan, then stop

Nothing is written before the consultant approves. The plan uses this block:

```
🛠️ Proposed change — database: <name> — 🟢 TEST
Goal: <the client need, in one sentence>
Operations:
  1. <model> — <create | update | archive> — <which records, how many> — <fields and values>
  2. …
Manual prerequisites (impossible or risky through MCP): <e.g. install an app, enter credentials>
Impact: <what changes for test users; existing test data touched>
Rollback: <how to undo>
Documentation: Knowledge articles created or updated: <titles>
Production: added to "To redo in production" for the consultant
→ Shall I proceed? (yes / no / change)
```

* **Approval covers exactly the plan**, Knowledge articles included. Any operation added on the way needs
  a new approval.
* **Mass changes** (more than 50 records, or a change to existing data) run first on a small sample,
  itself approved.
* **Never delete** through MCP: archive.

## 3. Execute and report

* Execute only what was approved, in the announced order.
* Report: what is done, what failed, the records created or updated (with their IDs or names), and a
  **verification by reading back** from the database.
* On error, stop and propose the next step. Do not retry in a loop, do not fix outside the plan.

## 4. Document, and prepare production

* After any change that alters a business flow, update the Knowledge articles of the test database, as
  planned in step 2: [references/knowledge.md](references/knowledge.md).
* Add every change to **"To redo in production"** in the referential, written as a guide the consultant
  follows in the interface: app, menu, setting or record, value. This list is what the consultant uses
  to configure production before the go-live (`odoo-impl-go-live`).

## Changelog

- v1 — extracted from the "Modify the database" protocol of the single `odoo-implementation` skill.
- v2 — MCP writes restricted to the test database; production is always configured by the consultant
  from the "To redo in production" list; the skill proposes MCP configuration of the test database and
  asks for that connection.
