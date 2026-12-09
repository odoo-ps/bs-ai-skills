# Testing

## Test plan

* One scenario per business flow of the phase, end to end, plus the exceptions agreed in the fit-gap
  (return, partial delivery, failed check, cancellation) and the acceptance tests of every development
  (`odoo-impl-gap-to-spec`).
* Each scenario: ID · flow · tester (client side, by name) · preconditions and data · steps in the
  client's words · expected result · result · date.
* Written in the client's language, with the real products, partners and users of the client.
* Ordered so that one scenario's output is the next one's input (the purchase received feeds the sale
  delivered).

## Feedback log

| ID | Date | Scenario | Reported by | Description | Type | Owner | Status |
|---|---|---|---|---|---|---|---|

* Type: bug · configuration · training · new need. Status: open · fixing · to retest · closed · moved
  (to a later phase or a gap).
* Configuration fixes follow `odoo-impl-database-changes`, and are added to "to redo in production".
* A bug in standard Odoo goes to Odoo support with the steps to reproduce; the log keeps the ticket
  reference.
* Report the log status in the points of attention while tests run: open items by type, blocking items
  first.
