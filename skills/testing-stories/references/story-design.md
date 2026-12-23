# Story design

## Anatomy of a story

| Field | Content | Example |
|---|---|---|
| Title | What is tested, in a few words | Receive a partial delivery with lots |
| Type | Happy path · Variant · Exception · Industry · Regression · Access · Acceptance | Variant |
| Role | Who performs it on the client side | Warehouse operator |
| Preconditions | What must exist before, with the data to use | PO of 100 units of product A (tracked by lot), confirmed |
| Steps | Numbered, one action each, with the Odoo names of documents and buttons | 1. Open the receipt of the PO. 2. Set 60 units, lot L-001. 3. Validate. 4. Create a back-order. |
| Expected result | What the tester must see, observable | Stock +60 under lot L-001; a back-order of 40 units is waiting |
| Source | The decision, spec rule or industry constraint it proves | D-12: partial receipts allowed |
| Priority | Must · Should | Must |

## Coverage checklist per flow

* Happy path, with the most frequent product and partner.
* Each decision of the flow (one story at least).
* Quantities: partial, over, zero, back-order.
* Undo: cancel, return, refund, credit note.
* Money: other currency, discount, tax case of the client (intra-community, export, reverse charge).
* Data: missing or wrong master data (product without cost, partner without VAT number).
* People: the approval steps, and a user who must **not** be able to do the step.
* Documents: printed and emailed documents of the flow (delivery slip, invoice), their content.
* End of chain: the accounting entries and the stock valuation the flow produces, checked by the
  accountant when the flow posts.

## Industry stories

Use the client's sector to decide which cases deserve a story, for example:

* **Food, pharma, cosmetics, medical devices**: lot traceability (upstream and downstream), expiry and
  removal dates, FEFO picking, quarantine and quality release, recall of a lot.
* **Equipment, electronics**: serial numbers, warranty, repairs and returns, spare parts.
* **Wholesale and distribution**: price lists per customer, minimum quantities, drop-shipping,
  back-orders, carrier labels.
* **Manufacturing**: bill of materials versions, components shortage, by-products and scrap, subcontracting.
* **E-commerce**: payment failures, stock shown online, returns from the web.

Write an industry story only when it applies to a decision or a constraint of this client; otherwise
list it as a question for the consultant ("Do you need to test a lot recall?").

## Regression

For each change, name the flows that share its records (same operation type, same product category,
same journal, same report) and add one happy-path story per neighbouring flow. Mark them `Regression`.
