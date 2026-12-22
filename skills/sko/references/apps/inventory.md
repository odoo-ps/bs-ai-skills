# Inventory

**Modules** (hints only, confirm with `odoo_source.py where/find`): `stock`, `stock_account`, `stock_barcode` (Enterprise), `stock_dropshipping`; several features are Settings options of `stock` (`odoo_source.py setting`).

## Watch for (can tip into dev or blow the hours)
- Returnable, lent or deposit containers: rarely native, always check
- Hundreds or thousands of references, nothing labelled today: data cleaning on the client's side
- Traceability "maybe later": costlier to add after go-live
- No consumption history: computed min/max has nothing to rely on

## Decide early (hard to change later) → `Check:` points
- Warehouses and locations, transfers between them
- Receipt / delivery in 1, 2 or 3 steps
- Which products are tracked by lot or serial (before the first moves)
- Stock valuation method, with the accountant (very hard to change later)
- Units of measure and packagings
