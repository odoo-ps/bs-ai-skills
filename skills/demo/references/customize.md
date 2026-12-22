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

## Development (last resort, never built)

Never write Python, server actions with code or computed fields in code. In the PDF, a short block per need:
the need, why the standard and Studio fall short, the implications (cost, maintenance at every upgrade, Odoo.sh or
not), and what the client must approve in writing. Then go on with the standard workaround if there is one.
