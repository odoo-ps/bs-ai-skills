# Writing rules — one Items row

Read before writing the first item.

## 1. Business need
Format: `[Short title]` on the first line, an empty line, then the description in **2 lines at most**. One need per row: split compound needs.

```
[Heavy file storage]

All files generated during the sales project must be reachable from Odoo but stored on an external server, with versioning.
```

## 2. Type of work
- `STD`: covered by Odoo standard: configuration, settings, or a small customisation done with Studio (e.g. adding a field, adapting a view). When the answer relies on Studio, `Functional answer` says so explicitly (e.g. "Studio customisation: add a field …").
- `DEV`: development in code (specific module, new or modified logic), anything Studio cannot do.
- `INTG`: exchange with a third-party system (also fill `Integrations`).
- `DATA`: data migration or transformation.

## 3. Must / Nice
- `Must`: explicit requirement, or essential to the process.
- `Nice`: worded as desirable, optional or "later".
- `To be clarified`: need too vague to propose a reliable solution. Always add an `[OPEN POINT]` in `Functional answer`.

## 4. Functional answer
For the functional consultant. **10 lines at most.** Factual tone: the content can be reused in the customer version.
- Start with the solution: apps, features, settings.
- Add these tags where needed, each on its own line, with the text on the next line:
  - `[ASSUMPTION]` assumption on the need or the solution (e.g. usual practice in the sector).
  - `[OPEN POINT]` item to clarify with the customer.
  - `[RECOMMENDATION]` simpler or more standard alternative.
  - `[RISK]` functional, technical or adoption risk.

Write plain text: `scripts/items.py` applies the colours (each tag and its paragraph in the tag's colour; for `"unverified": true`, the text outside tags in `#FC787D`).

```
Native double validation on purchase orders, with one approval threshold per company.

[RECOMMENDATION]
Keep one threshold per company rather than per department: avoids a customisation and keeps maintenance simple.
```

## 5. Technical Comment
For the technical consultant, only for `DEV`, `INTG` and `DATA`: models, fields and methods involved, extension points, connectors, volumes, suggested approach, dependencies, constraints. No estimate in days. Empty for `STD`.

## 6. Sources
Where the solution was checked: source file as `<repo> <version> · <path>` (odev-code-checks §4) and, when one exists, the documentation page or release note. At least one source per item that is not `To be clarified`; at least one source file for every `STD` answer that relies on an Enterprise app.

## 7. To go further
Deeper look at the need and the solution:
- questions to ask the customer to refine;
- variants considered and why they were rejected;
- edge cases to check;
- upsell opportunities (other Odoo apps that would serve the need);
- impacts on other groups or items (reference the `Ref`).

## 8. Adoption Risk
Proposal for the BA to validate:
- `Low`: process unchanged or simplified for the user.
- `Medium`: new way of working for one team.
- `High`: cross-team change, strong break with the current situation, or dependence on user discipline.
