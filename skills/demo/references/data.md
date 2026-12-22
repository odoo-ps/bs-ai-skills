# Fictitious data shaped on the client

The "wow" comes from recognising one's own business at first glance. Everything comes from `.sko.json`, the KO1
notes and `.ko1.json`; nothing from the client's real records.

## What to create

- **The company**: name, country, currency, address in the client's region (fictitious street), the chart of
  accounts of the country.
- **People by role**: the decision maker and the key user of the phase, with the access their job needs
  (`user(name, login, groups)`; login = password, simple for testing).
- **Master data in the client's words**: their product families and formats, their units, their kind of suppliers
  and customers, with credible fictitious names in their region. A few of each is enough (3 products of a range,
  4 suppliers, 10–12 customers), not the full catalogue.
- **Transactions in every state**, so each screen has something to show: done, in progress, planned, waiting, draft.
  At least one complete chain the phase promises (e.g. supplier lot → production → customer delivered).
- **The decisions taken at the KO1** applied (two-step production, lots on these items, putaway to the cold room),
  and the ones still open set to the usual default and listed as "to confirm".

## History (phase 1)

3 to 4 weeks of past activity, oldest first, so lists are full, reports mean something and lots have circulated:
purchases received each week, the production rhythm of the client, deliveries every round, a few losses. Close
each record with the helpers, then move it to its week with `backdate(record, days(-n))`. Only sell what is in
stock (`qty_available`), as the client would. Then today: work in progress, orders to deliver on the next rounds,
quotations, purchases waiting.

## Later phases

Reuse the foundation (the helpers look records up by name) and add what the phase brings: its settings, its master
data (price lists, taxes, payment methods…) and transactions on the same customers and products, so the story goes
on.

## Rules

- **Light and fast**: a sample of the range (about 6 products of each kind), 10–15 customers, 4 weeks of history.
  Building and filling must take a few minutes; the full catalogue comes later with the client's own import.

- Quantities and prices of the client's order of magnitude (volumes from the qualification).
- Dates relative to today (`days(-25)`, `days(5)`): the database stays current whenever it is opened.
- No real person, customer or supplier name of the client; no personal data.
- Use the `seed.py` helpers: `company`, `user`, `settings`, `category`, `partner`, `product`, `bom`, `location`,
  `putaway`, `stock`, `purchase`, `manufacture`, `sale`, `lot`, `backdate`, `days`, and for customisations
  `studio_field`, `studio_view`. They look up by name, so a
  script can be run again after a fix.
