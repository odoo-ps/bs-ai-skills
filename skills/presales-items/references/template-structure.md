# Workbook and JSON input

Read before writing to the workbook.

Never edit cells yourself: write a JSON file and run `scripts/items.py fill` (`references/delivery.md`). The script finds the columns by header, skips hidden columns, applies the colours, checks the lists and the capacity, and saves nothing if a check fails.

The template provided with the skill is `assets/presales-items-template.xlsx` (sheets `Readme`, `Items`, `Integrations`, `Settings`). If the user loads another template or attaches a project file and the script reports a missing header or sheet, list the differences and ask before going on.

## JSON

```json
{
  "readme": {"Project": "…", "Client": "…", "Odoo version": "19.0", "Date / Version": "2026-12-01 · v0.1 draft",
             "Generated with (agent / version)": "Claude <model> · skill presales-items v<version>", "BA lead": "ABC"},
  "items": [
    {"header": true, "phase": "Phase 1", "group": "Purchase to receipt",
     "need": "End-to-end purchase flow.\nDiagram: [link to add]", "answer": "Purchase and Inventory apps."},
    {"ref": 1, "phase": "Phase 1", "group": "Purchase to receipt", "related": "",
     "need": "[Short title]\n\nDescription.", "type": "STD", "priority": "Must",
     "answer": "Solution.\n\n[ASSUMPTION]\nText.", "unverified": false,
     "technical": "", "further": "", "sources": "odoo 19.0 · addons/…", "risk": "Low"}
  ],
  "integrations": [
    {"ref": 2, "phase": "Phase 1", "software": "…", "description": "…", "models": "…", "direction": "IN",
     "protocol": "API", "format": "JSON", "frequency": "Daily", "responsible": "Odoo", "comment": "…"}
  ]
}
```

| Key | Column | Rule |
| --- | --- | --- |
| `ref` | `Ref` | Sequential (1, 2, 3…); consultant sub-rows: 12.1. Never renumber. Stable id for every later step. An existing `ref` overwrites its row; a new one is added after the last row. |
| `phase` | `Phase` | From `Settings` > Phasing. Required for `Must`. |
| `group` | `Group` | From `Settings` > Groups, same spelling and case. |
| `related` | `R.I.` | `ref` of the items this one depends on (`3, 12`). |
| `need` | `Business need` | writing-rules §1. |
| `type` | `Type of work` | `STD` · `DEV` · `INTG` · `DATA` — writing-rules §2. |
| `priority` | `Must / Nice` | `Must` · `Nice` · `To be clarified` — writing-rules §3. Never `Drop` (BA only). |
| `answer` | `Functional answer` | writing-rules §4. |
| `unverified` | — | `true` when the answer could not be checked (odev-code-checks §3). |
| `technical` | `Technical Comment` | writing-rules §5. |
| `further` | `To go further` | writing-rules §7. |
| `sources` | `Sources` | writing-rules §6. |
| `risk` | `Adoption Risk` | `Low` · `Medium` · `High` — writing-rules §8. |

`Days BA`, `Days DEV`, `Verified by` have no key: they are never filled.

**Group header row** (`"header": true`, no `ref`): first row of each group. `need`: the end-to-end process covered, then `Diagram: [link to add]`. `answer`: high-level solution and the Odoo apps to set up. The script sets `STD` and `Must`.

**Readme**: keys are the labels of column B. Project and Client come from the customer documents (never the template's placeholders). Date / Version: today · v0.1 draft, or the next version if the file was already delivered. People in charge (`Project Director (PD)`, `BA lead`, `Tech lead`, `Sales`): trigrams given by the user; keep those already filled.

**Integrations**: one entry per interface of each `INTG` item. `direction`: `IN` or `OUT`; `responsible`: `Odoo` · `Client` · `Third Party`, omitted if unknown.

**Settings**: only add phases or groups the user validated, in the file, before running the script.

## Example rows

The provided template holds example rows in `Items` (rows 2 to 12). They only illustrate the format: never reuse their content or take them as a model. Before the first fill, tell the user they will be cleared and wait for their validation; then pass `--clear-rows 2-12`. In another file, show the example rows found and clear only those the user validates.
