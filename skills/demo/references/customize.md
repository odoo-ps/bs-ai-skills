# Beyond the settings: Studio, then development

Order of preference: standard setting → standard data (a route, a template, a rule) → Studio → development.

## Studio (only with the Custom plan)

- The licence comes from `.sko.json` (qualification). No Custom plan → no Studio: say it in the PDF ("not done:
  needs Studio, i.e. the Custom plan") and stay standard.
- Fields: `x_studio_<name>`, created on the model as Studio would (`ir.model.fields`, `state` manual).
- Views: **always an inherited view** (`inherit_id` on the base view, `mode` extension), never the base view.
- In the PDF, give each change ready to redo: the field (model, label, type) and the view's XML, to paste in
  Studio's XML editor of that view. Prefer this to an importable module: views in an imported module count as
  lines of custom code billed to an Online client, the same XML pasted through Studio does not.

## Development (last resort)

**Small ones are shown, never delivered.** A computed field, a default computed from other fields: build it in the
demo database the way Studio would, so the consultant and the client see what it brings on their own data:
`studio_field(model, name, label, type, compute=..., depends=...)` and `studio_view(...)` (inherited view). A
formula reads fields only, in a few lines; when the data it needs is missing or rounded, add a plain Studio field
for it (e.g. a capacity in litres on the product) rather than bending a standard one.

In the PDF, each one goes in a section **"Developments, to approve"**, apart from the set-up: what it shows, the
formula to paste in Studio's field (Advanced properties › Compute and Dependencies), and the implications in plain
words: it is code kept by the client (to check at every upgrade, possibly billed as custom lines on Online), it needs
the Custom plan, and it is set up in the client's database only after their written approval. Always say the
standard way to do without it.

**Bigger ones are never built**: logic across several documents, a new workflow, a connector, anything Python beyond
a field formula. In the PDF: the need, why the standard and Studio fall short, the implications (cost, maintenance,
Odoo.sh for an Online client), what the client must approve, and the standard workaround configured in the demo.
