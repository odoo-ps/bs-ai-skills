# Import recipes

Field names change between versions: take them from `test_import.py --fields`. This page gives the order, the habits
that make an import pass the first time, and the traps already met.

## Order

A record comes after everything it points to:

1. Product categories (parents above their children, same sheet allowed)
2. Companies (`res.partner` without a parent)
3. Contacts of those companies (`res.partner` with `parent_id/id`), always on a separate sheet
4. Products (`product.template`), pointing to categories
5. Vendor prices (`product.supplierinfo`), pointing to products and companies
6. Price lists and their rules
7. Starting stock (quantities by location, lots), pointing to products and locations
8. The rest: projects and tasks, open invoices…

## Habits

- **`id` on every row**: `partner_cafe_centre`, `prod_blonde_33`. Links between sheets use it: `categ_id/id`,
  `parent_id/id`.
- **Existing records** (countries, currencies, units) by their external id, with a dot: `country_id/id` = `base.be`.
  Look it up on the local database; do not guess.
- **Selection fields** take the technical value listed by `--fields` (`consu`, `service`), not the label.
- **Text stays text**: postcodes, phone numbers and references with leading zeros (`000123`).
- **Dates**: `YYYY-MM-DD` in `import.json`; the script writes real date cells. `03/04/2026` in a client file is
  ambiguous: find a day above 12 in the column, or ask.
- **Numbers**: watch `1.250` (one thousand or one point two five?), currencies and units inside the cell.
- **Cleaning**: trim spaces, one value per cell, split "Name + Street + City". Merge duplicates only when they are
  certain (same VAT, same reference); otherwise list them for the client.

## Version traps

| Trap | Versions | What to do |
|---|---|---|
| `is_company` is computed: a contact is a company when it has no parent **and a VAT number** | saas-19.4, 20.0 | No `is_company` column. A company without VAT arrives as a person: the test says so, tell the client. |
| Inventory tracking is `store_by`: `untracked`, `quantity`, `lot`, `serial` | 20.0 | Use `store_by`. |
| Inventory tracking is `is_storable` plus `tracking` | saas-19.4 | Use both. |
| Product type: `consu`, `service`, `combo`; stock is no longer a type | saas-19.4, 20.0 | `type` = `consu` for goods, then the tracking field above. |

Add a line each time a test fails for a reason that will come back.
