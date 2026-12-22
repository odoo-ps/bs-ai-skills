# Estimate: one global figure with its margin

> **Provisional grid, not validated by the team.** Replace it with figures from past timesheets.

Nobody can give the exact hours. The brief gives **one** line: `~estimate h ± spread` against the pack, so the
consultant sees at a glance whether it is largely OK or not. No hours per app in the brief.

## Method

1. Add one line per app of the sold scope ("second step" apps included: they are in the pack), plus the add-ons
   the qualif triggers, plus imports (closed list below, each object once).
2. Add each 🔴 point once (`Dev-risk point` line) and each heavy 🟠 unknown (`Borderline point`).
3. Project management: + 15 % of the subtotal.
4. `estimate` = sum of the centres, `spread` = sum of the margins. Round both to the nearest 5.
5. Verdict (computed by `build_brief.py`): **largely OK** if estimate + spread ≤ pack, **tight** if estimate ≤ pack,
   **too short** otherwise. The `note` says in one sentence what to do (e.g. "raise a top-up with the
   salesperson before the KO1") — never shown to the client.

No hours known → ask the salesperson; write `hours: 0` and say so in the note.

## Grid (small company, standard flows, setup + SPoC training)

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
