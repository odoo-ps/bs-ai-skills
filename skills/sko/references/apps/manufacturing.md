# Manufacturing

**Modules** (hints only, confirm with `odoo_source.py where/find`): `mrp`, `mrp_workorder` (Enterprise), `mrp_plm` (Enterprise), `mrp_subcontracting`, `quality_control` (Enterprise).

## Watch for (can tip into dev or blow the hours)
- Bills of materials with hundreds of components: import and upkeep to size
- Mostly made-to-measure products: risk of one bill of materials per order
- Capacity planning expected in phase 1
- Traceability end to end breaks for any component not tracked by lot

## Decide early (hard to change later) → `Check:` points
- Manufacturing BoM or kit
- Multi-level BoMs
- Work orders and work centres in phase 1 or later
- Make to order or to stock
