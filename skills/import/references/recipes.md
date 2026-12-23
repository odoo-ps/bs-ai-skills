# Import recipes

Field names change between versions: always take them from `test_import.py --fields`. This page gives the order,
the habits that make an import pass the first time, and the traps already met.

## Order

A record comes after everything it points to. Usual order:

1. Product categories (a parent above its children, same sheet allowed)
2. Companies (`res.partner` without parent)
3. Contacts of those companies (`res.partner` with `parent_id/id`): **always a separate sheet after the companies**
4. Products (`product.template`), pointing to categories
5. Vendor prices (`product.supplierinfo`), pointing to products and companies
6. Price lists and their rules
7. Starting stock (quantities by location, lots), pointing to products
8. Anything else that points to the above (open invoices, projects and tasks…)

Same model, two roles (companies then contacts, categories then sub-categories when the parent is on another
sheet): two sheets, in that order.

## Habits

- **`id` on every row**, readable and stable: `partner_cafe_centre`, `prod_blonde_33`. A second import updates
  instead of duplicating, and links between sheets are exact (`categ_id/id`, `parent_id/id`).
- **Existing records** (countries, currencies, units) by their external id with a dot: `country_id/id` = `base.be`.
  When the external id is unknown, look it up on the test database rather than guess.
- **Selection fields:** the technical value listed by `--fields` (`consu`, `service`).
- **Text stays text:** postcodes, phone numbers and references with leading zeros (`000123`) are written as text.
- **Dates:** `YYYY-MM-DD` in import.json, written as real date cells.
- **Cleaning:** trim spaces, one value per cell, remove duplicates (same name and same VAT, same reference), split
  a "Name + Street + City" cell into its fields. Never invent a missing value: list the row for the client.

## Version traps (checked in the Odoo code; saas-19.4 also replayed on a test database)

| Trap | Versions | What to do |
|---|---|---|
| `is_company` is computed, not importable: a contact is a company when it has no parent **and a VAT number** | saas-19.4, 20.0 | No `is_company` column. A company without VAT is imported as a person: the test warns, list it for the client. |
| Inventory tracking: `store_by` (`untracked`, `quantity`, `lot`, `serial`) | 20.0 | Use `store_by`. |
| Inventory tracking: `is_storable` (true/false) and `tracking` | saas-19.4 | Use `is_storable` (+ `tracking` for lots). |
| Product type values: `consu`, `service`, `combo` (stock is no longer a type) | saas-19.4, 20.0 | `type` = `consu` for goods, then the tracking field above. |

Add a line here each time a test fails for a reason that will come back.
