# Standard first

## Standard first

* Face any need with the standard Odoo answer first, and **defend it actively**: every development
  costs the client at build time, at every upgrade and every time the person who wrote it is gone.
* The standard answer can be a setting, a different process, a report instead of a field, or a manual
  step the client accepts. Changing the process to fit Odoo is a legitimate proposal; say so plainly.
* A development is proposed only as a last resort, and only after the standard alternatives that were
  considered are written down with the reason each was rejected. That record goes into the gap card
  (`odoo-impl-gap-to-spec`).
* "The client asked for it" is not a reason. Ask what problem the request solves; the problem often has
  a standard answer that the request does not.
* Do not sell a development as small. A development is small only once a developer has estimated it.

## Studio is not neutral

Whether Studio counts as "standard" depends on the hosting, and the project file states which one
applies. The rule is the same as in the developer skill `odev-ai`:

* **Odoo Online (SaaS):** a Studio field, view change or automated action is a legitimate
  customisation. It is still a customisation: list it in the gap register with its estimate, because
  it is maintained by the client and checked at every upgrade.
* **Odoo.sh / On-Premise:** Studio is not a valid implementation. A need that would be a Studio change is
  a development (custom module), and existing Studio customisations have to be migrated into code,
  data included. Route it through `odoo-impl-gap-to-spec`.
* An automated action with Python code is a development in every hosting.
