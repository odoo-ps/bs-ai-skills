# Workbook and JSON input

Read before writing to the workbook.

Never edit cells yourself: write a JSON file and run `scripts/items.py fill` (`references/delivery.md`). The script finds the columns by header, skips hidden columns, applies the colours, checks the lists and the capacity, and saves nothing if a check fails.

The template provided with the skill is `assets/presales-items-template.xlsx` (sheets `Readme`, `Items`, `Integrations`, `Settings`). If the user loads another template or attaches a project file and the script reports a missing header or sheet, list the differences and ask before going on. A project file started before skill v0.3 has no `Confidence` column: ask the user to add it after `Technical Comment`, with the list `Verified,Partial,Unverified`, or to start from the provided template.

## JSON

```json
{
  "readme": {"Project": "…", "Client": "…", "Odoo version": "20.0", "Date / Version": "2026-12-01 · v0.1 draft",
             "Generated with (agent / version)": "Claude <model> · skill presales-items v<version>", "BA lead": "ABC"},
  "items": [
    {"header": true, "phase": "Phase 1", "group": "Purchase to receipt",
     "need": "End-to-end purchase flow.\nDiagram: [link to add]", "answer": "Purchase and Inventory apps."},
    {"ref": 1, "phase": "Phase 1", "group": "Purchase to receipt", "related": "",
     "need": "[Short title]\n\nDescription.", "type": "STD", "priority": "Must",
     "answer": "Solution.", "confidence": "Verified",
     "technical": "", "further": "", "sources": "code: odoo 20.0 · addons/…\ndoc: https://www.odoo.com/documentation/20.0/…",
     "risk": "Low"}
  ],
  "integrations": [
    {"ref": 2, "phase": "Phase 1", "software": "…", "description": "…", "models": "…", "direction": "IN",
     "protocol": "API", "format": "JSON", "frequency": "Daily", "responsible": "Odoo", "comment": "…"}
  ],
  "language": "FR",
  "tests": [
    {"ref": 1, "result": "PASS", "script": "tests/ref-1.py",
     "showed": "What the test showed, in the language of the content.", "item": "optional, defaults to the short title"}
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
| `priority` | `Must / Nice` | `Must` · `Nice` · `To be clarified` — writing-rules §3. Never `Drop` (BA only); a `Drop` already in the workbook is kept as is. |
| `answer` | `Functional answer` | writing-rules §4. |
| `technical` | `Technical Comment` | writing-rules §5. |
| `confidence` | `Confidence` | `Verified` · `Partial` · `Unverified` — odev-code-checks §3. Required on every item, never on a group header row. `Unverified` writes the `Functional answer` in `#FC787D`. |
| `further` | `To go further` | writing-rules §7. |
| `sources` | `Sources` | One proof per line, `code: …` or `doc: …` — writing-rules §6. |
| `risk` | `Adoption Risk` | `Low` · `Medium` · `High` — writing-rules §8. |
| `untestable` | — | Optional, JSON only: why a database test cannot prove the claim (screens, layout, third-party system). Keeps the item out of the test options (db-tests §2). |

`Days BA`, `Days DEV`, `Verified by` have no key: they are never filled.

**Group header row** (`"header": true`, no `ref`): first row of each group. `need`: the end-to-end process covered, then `Diagram: [link to add]`. `answer`: high-level solution and the Odoo apps to set up. The script sets `STD` and `Must`. A header row whose group already has one in the workbook replaces it.

**Readme**: keys are the labels of column B. Project and Client come from the customer documents (never the template's placeholders). Date / Version: today · v0.1 draft, or the next version if the file was already delivered. People in charge (`Project Director (PD)`, `BA lead`, `Tech lead`, `Sales`): trigrams given by the user; keep those already filled.

**Integrations**: one entry per interface of each `INTG` item. `direction`: `IN` or `OUT`; `responsible`: `Odoo` · `Client` · `Third Party`, omitted if unknown. The entries of a `ref` replace the rows of that `ref` already in the sheet.

**Existing workbook**: `items.py export <workbook.xlsx> <items.json>` writes its Items, Integrations and Tests in this format (references/add-documents.md).

**Settings**: only add phases or groups the user validated, in the file, before running the script.

**Tests** (only with the optional database tests, references/db-tests.md): written by `items.py merge-tests` from the sub-agents' results, not by hand; one entry per test script. `result`: `PASS` or `FAIL`; `script`: the path cited in the item's `test:` line of `Sources`; `showed`: what the test showed, including nuances (one or two sentences). The script creates the `Tests` sheet (Ref, Item, Result, What the test showed, Script) if the file has none; `language` (`EN` or `FR`, the language of the content) sets its headers. A row with the same `ref` and `script` is replaced. `check` fails if a `test:` line has no matching row or a different result, or a row is not cited in `Sources`.

## Example rows

The provided template holds example rows in `Items` (rows 2 to 12). They only illustrate the format: never reuse their content or take them as a model. Before the first fill, tell the user they will be cleared and wait for their validation; then pass `--clear-rows 2-12`. In another file, show the example rows found and clear only those the user validates.
