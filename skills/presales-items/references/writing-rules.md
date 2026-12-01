# Writing rules — one Items row

Read before writing the first item.

## 1. Business need
Format: `[Short title]` on the first line, an empty line, then the description in **2 lines at most**. One need per row: split compound needs.

```
[Heavy file storage]

All files generated during the sales project must be reachable from Odoo but stored on an external server, with versioning.
```

## 2. Type of work
- `STD`: covered by Odoo standard (configuration, settings, Studio without code).
- `DEV`: development required (specific module, whatever its size).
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

## 5. Colour codes (mandatory, identical to the template)

Apply the template formatting to every row written. Font: Inter 10, black `#000000` by default, top alignment, wrap text enabled.

| Element | Formatting |
|---|---|
| Group header row (columns A to O) | Fill `#DEF5FF`, all bold |
| Item rows (columns A to O) | Fill alternating by Excel row number: odd row `#F3F3F3`, even row `#FFFFFF` |
| `Type of work`, `Must / Nice`, `Adoption Risk` | Bold |
| `Business need` | `[Short title]` in bold, description in regular |
| `[ASSUMPTION]` tag and its paragraph | `#0069B4` (tag in bold) |
| `[OPEN POINT]` tag and its paragraph | `#FBB130` (tag in bold) |
| `[RECOMMENDATION]` tag and its paragraph | `#875A7B` (tag in bold) |
| `[RISK]` tag and its paragraph | `#F15E22` (tag in bold) |
| Unverified `Functional answer` (§5) | Text outside tags in `#0069B4`; tags keep their own colour |
| Row 1 (column headers) | Do not modify (fill `#1BB6F9`, white bold text) |
| `Phase` conditional formatting (`#F4C7C3`) | Do not modify |

Tag colours are rich text within a single cell: in .xlsx, write `Business need` and `Functional answer` as rich text (openpyxl: `CellRichText` / `TextBlock` / `InlineFont`). A tag's colour applies until the next tag or the end of the cell.

```
Native double validation on purchase orders, with one approval threshold per company.

[RECOMMENDATION]
Keep one threshold per company rather than per department: avoids a customisation and keeps maintenance simple.
```

## 5. Technical Comment
For the technical consultant, only for `DEV`, `INTG` and `DATA`: models and fields involved, extension points, suggested approach, dependencies, constraints. No estimate in days. Empty for `STD`.

## 6. Sources
Where the solution was checked: source file as `<repo> <version> · <path>` (odev-code-checks §4) and, when one exists, the documentation page or release note. At least one source per item that is not `To be clarified`; at least one source file for every `STD` answer that relies on an Enterprise app.

## 7. To go further
Deeper look at the need and the solution:
- questions to ask the customer to refine;
- variants considered and why they were rejected;
- impacts on other groups or items (reference the `#`).

## 8. Adoption Risk
Proposal for the BA to validate:
- `Low`: process unchanged or simplified for the user.
- `Medium`: new way of working for one team.
- `High`: cross-team change, strong break with the current situation, or dependence on user discipline.
