# Template structure — Discovery Analysis internal workbook

Read before writing to the workbook.

The template provided with the skill is `assets/presales-items-template.xlsx`. It has four sheets: `Readme`, `Items`, `Integrations`, `Settings`. The user may load another template or attach an existing project file: check that its visible sheets and columns match this page; if they differ, list the differences and ask before writing.

**Hidden columns are out of scope.** Never read, fill, clear or describe them; leave them exactly as they are.

## Items sheet

Find columns **by their header (row 1)**, never by their letter. Compare headers after normalising them: ignore case, turn line breaks into spaces, collapse repeated spaces and trim (`Ref \n(from Items tab)` matches `Ref (from Items tab)`). The same applies to `Integrations` (row 4). Letters of the provided template, for information:

| Col. | Header | Filled by | Rule |
|---|---|---|---|
| A | `Ref` | Claude | Sequential numbering (1, 2, 3…). Sub-rows added by a consultant: dotted notation (12.1). Never renumber an existing row. The `Ref` is the item's stable id for every later skill. |
| B | `Phase` | Claude | Value from `Settings` > Phasing only. Mandatory for every `Must` row (the cell is highlighted while empty). |
| C | `Group` | Claude | Value from `Settings` > Groups, **same spelling and case**. A new group must first be added in `Settings` (column C, rows 5–21). |
| D | `R.I.` | Claude | *Related items*: `Ref` of the items this one depends on (e.g. `3, 12`). Empty if none. |
| E | `Business need` | Claude | writing-rules §1 — what and why, as expressed by the key user, independent of the Odoo solution. |
| F | `Type of work` | Claude | `STD` · `DEV` · `INTG` · `DATA` — writing-rules §2 |
| G | `Must / Nice` | Claude | `Must` · `Nice` · `To be clarified` — writing-rules §3. `Drop` is reserved for the BA. |
| H | `Functional answer` | Claude | writing-rules §4 |
| I | `Technical Comment` | Claude | writing-rules §5 |
| J | `To go further` | Claude | writing-rules §7 |
| K | `Sources` | Claude | writing-rules §6 |
| L | `Days BA` | BA | Never fill. |
| M | `Days DEV` | DEV | Never fill. |
| N | `Verified by` | BA | Never fill (trigram of the BA who validates). |
| O | `Adoption Risk` | Claude (proposal) | `Low` · `Medium` · `High` — writing-rules §8 |

Never change the data validations (lists in `Phase`, `Group`, `Type of work`, `Must / Nice`, `Adoption Risk`) or the conditional formatting.

### Example rows
The provided template holds example rows in `Items` (rows 2 to 12: generic purchase and inventory needs). They only illustrate the format: never reuse their content, and never take them as a model for classification or wording (the rules are in writing-rules). Before writing the first item, tell the user that these example rows will be cleared and wait for their validation; then clear their content in the visible columns (A to O). Cleared rows that are not reused take the item-row colours of writing-rules (no group-header fill left on an empty row). Never delete a row.

### Capacity
Lists and checks cover rows 2 to 225. Beyond 224 items, stop and ask the user to extend the range in the file.

### Header row per group
Each group starts with a header row:
- `Business need`: short description of the end-to-end process covered, followed by `Diagram: [link to add]`.
- `Type of work`: `STD` · `Must / Nice`: `Must`.
- `Functional answer`: high-level solution and the Odoo apps to set up.

## Other sheets

- `Readme`: labels in column B, values in column C. Rewrite the values with the real project data: Project and Client taken from the customer documents (never the template's placeholder values), Odoo version confirmed, Date / Version (today's date · v0.1 draft, or the next version if the file has already been delivered), Generated with (agent / version) as set in `SKILL.md` §1.3. People in charge (Project Director (PD), BA lead, Tech lead, Sales): trigrams given by the user; keep any trigram already filled in.
- `Integrations`: headers on row 4 (columns B to L); one row per interface, from row 5 to row 20 (16 interfaces at most — beyond, stop and ask the user to extend the range). One row per interface for each `INTG` item. Find columns by header:
  - `Ref (from Items tab)`: `Ref` of the item;
  - `Phase`: value from `Settings` > Phasing;
  - `Software`, `Description`, `Odoo Target model(s)`;
  - `Direction (IN/OUT Odoo)`: `IN` or `OUT` only;
  - `Interface protocol (Middleware, SFTP, API, ...)`, `Format (JSON, XML, ...)`, `Frequency`;
  - `Responsible (Who's in charge)`: `Odoo` · `Client` · `Third Party`; empty if unknown;
  - `Comment / Assumptions`.
  The provided template has no example row in `Integrations`; if the file has some, show them and, with the user's agreement, clear them as for `Items`.
- `Settings`: Phasing (column B, rows 5–21) and Groups (column C, rows 5–21). Only add phases or groups validated by the user.
