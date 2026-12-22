# Field Service

**Modules** (hints only, confirm with `odoo_source.py where/find`): **changes between versions, always check**: `odoo_source.py find --branch <b> "field service|fsm"`. Depending on the version it relies on Project (tasks) or Planning (shifts): the demo may have used the other model. Reports: `worksheet` and its bridges.

## Watch for (can tip into dev or blow the hours)
- "Custom" intervention report: check the mechanism of the target version and whether it needs Studio
- Field data that must update stock or quotes automatically: automation, check
- Temporary field staff: accounts, licences, training, data quality
- Hundreds of short interventions a day: challenge Field Service against simpler transfers or routes

## Decide early (hard to change later) → `Check:` points
- Who plans, per technician or per team
- Report content: fields, photos, customer signature
- Invoicing: time spent, products used, fixed price
- Mobile use, connection on site
