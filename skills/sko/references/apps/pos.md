# Point of Sale

**Modules** (hints only, confirm with `odoo_source.py where/find`): `point_of_sale`, `pos_<provider>` (payment terminals), `pos_restaurant`, `pos_self_order`, `pos_sale`, `l10n_<country>_pos*`.

## Watch for (can tip into dev or blow the hours)
- Deposit packaging or returns with refund: rarely native, always check
- Temporary site (event): hardware, network, express staff training
- Lot-tracked products sold at the till: the lot is asked at every sale

## Decide early (hard to change later) → `Check:` points
- How many tills and shops, fixed or temporary
- Payment terminal: which provider, which country (check a module exists for it)
- Hardware: receipt printer, cash drawer, scanner, scale
- Legal till obligations of the country (`legal.md`)
- Internet on site (offline mode)
