# Delivery

Read before the first fill.

## 1. Files
- Source: the file chosen at session start (`SKILL.md` §1.3): the project file attached, another template loaded by the user, or `assets/presales-items-template.xlsx`. The script only reads it.
- Output: a new file, `<original name> — Claude <date>.xlsx`, or `Discovery Analysis — <Client> — Claude <date>.xlsx` from a template. The consultant reviews it and replaces the original.
- Never read or write the file from a shared drive. If the consultant points to an online spreadsheet, ask them to export it as .xlsx and attach it.
- Keep the JSON next to the output while working; to correct, edit the JSON and run `fill` again from the same source with `--overwrite`. Once the output has been handed to the consultants, the JSON is out of date: for new documents, start again from their latest workbook (references/add-documents.md).
- Run `fill` only after `items.py stats` and the test step (references/db-tests.md), even when the user chose no test.
- Database tests (optional): the scripts and their `.result.json` stay in `tests/` next to the output, so the BA can read and run them again.

## 2. Run the script
`scripts/items.py` is in this skill's folder; it needs `openpyxl` (if missing: `python3 -m pip install openpyxl`).

```bash
python3 <skill>/scripts/items.py fill <source.xlsx> <items.json> <output.xlsx> [--clear-rows 2-12] [--overwrite]
python3 <skill>/scripts/items.py check <output.xlsx>
```

- `fill` writes the JSON with the skill's formatting, then runs `check`; if `check` fails, nothing is saved. Exit code 0 OK, 1 check errors, 2 input error.
- `check` verifies: example rows cleared, values within the lists (including `Phase` and `Group`), `Must` with a `Phase`, `[OPEN POINT]` on every `To be clarified`, `Technical Comment` empty for `STD`, every `INTG` item in `Integrations`, unique `Ref`, capacity, the `Confidence` rules (odev-code-checks §3), and that the `Tests` sheet matches the `test:` lines of `Sources`. It prints the counts used in §4, the review order and the spot-check sample. `Days BA` / `Days DEV` / `Verified by` are never written by the script (the JSON has no such keys); when consultants already filled them, `check` counts those items.

## 3. Checks the script cannot make
- every need in the customer documents is covered by at least one item;
- every `STD` answer that relies on Studio says so;
- every source points to the odev worktree of the confirmed version; no Enterprise code in the workbook.

## 4. Final summary
Start from the `check` output: items per type and per group, items per `Confidence` level, `To be clarified` and items with an `[ASSUMPTION]`, with their `Ref`; add the main points of attention. Then give the review order:
1. `Unverified`, then `Partial`, each `Ref` with what is missing in one line (from `To go further`);
2. then `Verified`.

Every item is reviewed in detail, whatever its level: the level only sets the order. Add the spot-check sample printed by `check`: these `Verified` items are also reproduced by the BA in a test database; an error found there means the `Verified` level of the whole workbook needs a second look.

If database tests were run: option chosen, `PASS` and `FAIL` refs (from `check`), tests changed after a failure and why, estimated vs reported time (from `merge-tests`), and whether the test database was deleted (references/db-tests.md §6).

Do not repeat these lists in the hand-off block. End by reminding that the workbook is a draft: the BA verifies every item and fills `Verified by`, `Days BA` and `Days DEV`.
