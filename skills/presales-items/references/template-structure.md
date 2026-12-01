# Template structure — Discovery Analysis internal workbook

Read before writing to the workbook.

## Items sheet

Find columns **by their header (row 1)**, never by their letter. Letters of the current template (version in the hidden `Logs` sheet), for reference:

| Col. | Header | Filled by | Rule |
|---|---|---|---|
| A | `#` | Claude | Sequential numbering (1, 2, 3…). Sub-rows added by a consultant: dotted notation (12.1). Never renumber an existing row. The `#` is the item's stable id for every later skill. |
| B | `Phase` | Claude | Value from `Settings` > Phasing only. Mandatory for every `Must` row. |
| C | `Group` | Claude | Value from `Settings` > Groups, **same spelling and case**. A new group must first be added in `Settings` (column B, rows 4–24). |
| D | `R.I.` | Claude | *Related items*: `#` of the items this one depends on (e.g. `3, 12`). Empty if none. |
| E | `Business need` | Claude | writing-rules §1 |
| F | `Type of work` | Claude | `STD` · `DEV` · `INTG` · `DATA` — writing-rules §2 |
| G | `Must / Nice` | Claude | `Must` · `Nice` · `To be clarified` — writing-rules §3. `Drop` is reserved for the BA. |
| H | `Functional answer` | Claude | writing-rules §4 |
| I | `Technical Comment` | Claude | writing-rules §5 |
| J | `Sources` | Claude | writing-rules §6 |
| K | `To go further` | Claude | writing-rules §7 |
| L | `Days BA` | BA | Never fill. |
| M | `Days DEV` | DEV | Never fill. |
| N | `Verified by` | BA | Never fill (trigram of the BA who validates). |
| O | `Adoption Risk` | Claude (proposal) | `Low` · `Medium` · `High` — writing-rules §8 |
| P | `Realization Cost (€)` | Formula | **Do not touch** (array formula, hidden column). |
| Q | `Effort (in days)` | Formula | **Do not touch** (array formula). |

### Example rows
The blank template contains example rows in Items and Integrations. Always clear their content (columns A to O in Items), without asking. Never delete a row and do not touch columns P and Q.

### Capacity
Formulas and validations cover rows 2 to 235. Beyond 234 items, stop and ask the user to extend the range in the file.

### Header row per group
Each group starts with a header row:
- `Business need`: short description of the end-to-end process covered, followed by `Diagram: [link to add]`.
- `Type of work`: `STD` · `Must / Nice`: `Must`.
- `Functional answer`: high-level solution and the Odoo apps to set up.

## Other sheets

- `Readme`: to be rewrite with the real project values: Project and Client taken from the customer documents (never the template's placeholder values), Odoo version confirmed, Date / Version (today's date · v0.1 draft, or the next version if the file has already been delivered), Generated with (agent / version) = Claude <model> · skill presales-items v0.6. Keep any trigrams already filled in.
- `Integrations`: headers on row 4; one row per interface, from row 5 to row 25 (21 interfaces at most — beyond, stop and ask the user to extend the range). One row per interface for each `INTG` item. Find columns by header:
  - `Phase`: value from `Settings` > Phasing;
  - `Software`, `Odoo Target model(s)`;
  - `Direction (IN/OUT Odoo)`: `IN` or `OUT` only;
  - `Interface protocol (Middleware, SFTP, API)`, `Format (Json, XML ,...)`, `Frequency`;
  - `In charge`: empty if unknown;
  - `Ref (from Items tab)`: `#` of the item;
  - `Comment / Assumptions`.
  The blank template holds example rows (e.g. `Salesforce`): show them and, with the user's agreement, clear them as for `Items`.
- `Settings`: only to add groups or phases validated by the user.
- Do not change `Capex`, `Roll-out`, `Logs` or any formula.
