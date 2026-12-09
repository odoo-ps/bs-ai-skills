# Templates

## Templates

* Build templates from the client's database when it is connected: export one record of the model with
  the fields needed (Odoo's export with "I want to update data (import-compatible export)"), so the
  column names are exactly what the import expects in that version.
* One file per model. Columns: `id` first, then mandatory fields, then optional fields used by the
  project. Leave out every field the project does not use.
* Add a second sheet or a short note with, per column: meaning, mandatory or not, format, allowed values
  (selection values, existing categories, units of measure, taxes), and an example row.
* Relations: give the client the list of allowed values (existing categories, taxes, units, countries)
  instead of asking them to type names that must match.
* Variants: one template for product templates with their attributes, one for variant-specific values
  (barcode, internal reference, extra price) when they differ per variant.
* Lots, serials and expiry dates are part of the opening stock file, not of the product file.
