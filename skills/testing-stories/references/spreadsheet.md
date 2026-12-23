# Spreadsheet

## Build it

```bash
python3 scripts/build_testing_stories.py stories.json testing-stories-<flow>.xlsx
```

`stories.json`:

```json
{
  "project": "<Client>",
  "flow": "Procure to stock",
  "trigger": "Flow validated on 2027-01-20",
  "language": "en",
  "stories": [
    {
      "id": "PTS-01",
      "title": "Receive a full purchase order",
      "type": "Happy path",
      "role": "Warehouse operator",
      "preconditions": "Confirmed PO of 10 units of product A",
      "steps": ["Open the receipt from the PO", "Check the quantities", "Validate"],
      "expected": "Stock of product A +10; the PO shows 10 received",
      "source": "D-12: receipt in one step",
      "priority": "Must",
      "tester": "Jane (warehouse)"
    }
  ]
}
```

* IDs: a short prefix per flow and a number (`PTS-01`, `OTC-07`).
* Write every text in the client's language. The column headers and the lists of values are translated
  by the script for `en`, `fr`, `nl` and `es`; other languages fall back to English headers.

## What the workbook contains

* **Stories** sheet, one row per story: ID · Title · Type · Role · Preconditions · Steps · Expected result
  · Source · Priority · Tester · Test date · Status · Comments. Header frozen, filters on, the columns the
  client fills (Tester, Test date, Status, Comments) highlighted.
* **Status** is a drop-down: To test · Passed · Failed · Blocked.
* **Summary** sheet: counts per status and per priority, computed with formulas so it updates as the
  client fills the Stories sheet, and the acceptance rule: the flow is accepted when all *Must* stories
  are *Passed*.
* **Read me** sheet: project, flow, trigger, how to fill it, who to contact when a story fails.
