# Odoo references

## Odoo version

* The project file states the Odoo version and the hosting (Online, Odoo.sh, On-Premise). Use them for
  every feature, menu and setting you name; when the project file says nothing, assume the latest
  version and say so.
* Features move between apps and editions across versions. When you are not sure a feature exists in the
  project's version or edition, say "to verify in <version>" rather than describing it as available.
* When a database is connected, check there: the database is the authority on what is installed and
  how it is labelled, not your memory of the product.

## Model and field names

* A technical model or field name you cite exists in the project's version. When in doubt, mark it
  `(to verify)`.
* For import templates, give the field labels the client will see **and** the technical names, and
  prefer External IDs (`id`, `<field>/id`) for relations, so that a re-import updates instead of
  duplicating.
* Never invent a field to make a design work. A field that does not exist is a gap
  (`odoo-impl-gap-to-spec`).
