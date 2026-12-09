# Import order

## Import order

Import parents before children, so that every relation points to a record that already exists:

1. Configuration records the data refers to: units of measure and their categories, product categories,
   taxes and fiscal positions, payment terms, price lists (header), warehouses and locations.
2. Contacts: companies first, then their contacts and addresses (`parent_id/id`).
3. Product attributes and values, then product templates, then variant-specific values.
4. Supplier prices and packaging, price list rules.
5. Bills of materials, reordering rules, routes on products.
6. Opening data at cut-off (`opening-data.md`).

* Import a small sample of each file first and check the records in the interface before the full file.
* Keep the External ID prefix consistent per project (e.g. `<client>_product_<ref>`), so later files can
  refer to earlier ones.
* After each file, record the count imported and the errors in the referential.
