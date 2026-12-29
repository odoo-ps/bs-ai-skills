# Fit with the pack: a colour and its reasons

The brief gives **no hour estimate**: nobody can give the exact hours, a figure is never the same twice, and it is
read as a quote. It gives a **colour** for how the scope fits the pack sold, and **why**, so the consultant sees
at a glance whether to act before the KO1.

| `fit` | Meaning | Typical case |
|---|---|---|
| `green` | Comfortable (FR: large) | Neither of the two cases below |
| `orange` | Tight (FR: tendu) | No confirmed development, but the weight of the scope is around the pack |
| `red` | Too short (FR: trop court) | At least one need with the verdict `dev`, or a scope far larger than the pack |

Apply the rule in that order: `red`, then `orange`, else `green`. Needs that are only `maybe_dev` do not change the
colour: they are the 🟠 points, and `why` says how many there are. An app not in the sold scope never changes it.

- `why`: 1 to 3 short reasons, the ones that weigh most ("Website + POS + Manufacturing for a 50 h pack",
  "Keg deposit does not exist in Odoo"). No hour figure, no estimate, not even rounded.
- `note`: one sentence on what to do ("raise a top-up with the salesperson before the KO1"). Never shown to the
  client.
- Pack hours unknown → `hours: 0`, colour `orange`, and the note says to ask the salesperson.

## How to choose the colour

Use the grid below **in your head only**, as a sense of weight: add the lines of the sold scope, the add-ons the
qualification triggers, the imports (closed list below), each 🔴 and heavy 🟠 point, plus project management
(~15 %). Compare the sum with the pack: under → green; around it → orange; far over → red. Suggested apps are not
added. The sum is never written: not in the brief, not in `.sko.json`, not in the chat.

## Weight grid (internal aid, never written; small company, standard flows, setup + SPoC training)

| Line | Hours |
|---|---|
| Contacts | 0.5 ± 0.5 |
| CRM | 3 ± 1 |
| Sales | 4 ± 1 |
| Invoicing (issue, payments, follow-up) | 4 ± 2 |
| Full accounting | 10 ± 4 |
| Purchase | 4 ± 1 |
| Inventory | 7 ± 2 |
| + several warehouses or 2–3 step flows | 4 ± 2 |
| + lots / serial numbers | 3 ± 1 |
| Manufacturing | 8 ± 3 |
| Barcode | 4 ± 2 |
| Point of Sale | 4 ± 2 |
| + payment terminal | 1.5 ± 0.5 |
| Field Service | 6 ± 2 |
| + custom intervention report | 3 ± 1 |
| Rental | 6 ± 2 |
| Website / eCommerce / portal (no webdesign, no SEO) | 10 ± 5 |
| Project / Timesheets | 4 ± 2 |
| Subscriptions | 3 ± 1 |
| HR (Employees, Time Off) | 3 ± 1 |
| Expenses | 2.5 ± 0.5 |
| Dashboards / Spreadsheet | 2 ± 1 |
| Studio, per listed customisation | 2 ± 1 |
| Dev-risk point (🔴) | 5 ± 3 |
| Borderline point (🟠, heavy unknown) | 2 ± 1 |
| Standard connector (carrier, payment) | 2 ± 1 |
| Import, per object | 2 ± 1 |
| Bill of materials import | 5 ± 3 |
| On-site session | its length |

Out of the grid: webdesign, SEO, development.

**Import objects (closed list, each counted once):** contacts (CRM, Sales, Purchase) · products (any app that sells,
stocks or makes) · pricelists (only if several) · vendor prices (Purchase) · initial stock (Inventory) · bills of
materials (Manufacturing) · employees (HR) · open balances / opportunities (only if a migration is mentioned).

No double count: work tied to a line (terminal, intervention report) is not counted again as Studio or as a
flagged point.
