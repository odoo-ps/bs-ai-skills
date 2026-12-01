# Delivery

Read before the first fill.

## 1. Files
- Source: the file chosen at session start (`SKILL.md` §1.3): the project file attached, another template loaded by the user, or `assets/presales-items-template.xlsx`. The script only reads it.
- Output: a new file, `<original name> — Claude <date>.xlsx`, or `Discovery Analysis — <Client> — Claude <date>.xlsx` from a template. The consultant reviews it and replaces the original.
- Never read or write the file from a shared drive. If the consultant points to an online spreadsheet, ask them to export it as .xlsx and attach it.
- Keep the JSON next to the output while working; to correct, edit the JSON and run `fill` again from the same source with `--overwrite`.

## 2. Run the script
`scripts/items.py` is in this skill's folder; it needs `openpyxl` (if missing: `python3 -m pip install openpyxl`).

```bash
python3 <skill>/scripts/items.py fill <source.xlsx> <items.json> <output.xlsx> [--clear-rows 2-12] [--overwrite]
python3 <skill>/scripts/items.py check <output.xlsx>
```

- `fill` writes the JSON with the skill's formatting, then runs `check`; if `check` fails, nothing is saved. Exit code 0 OK, 1 check errors, 2 input error.
- `check` verifies: example rows cleared, values within the lists, `Must` with a `Phase`, `[OPEN POINT]` on every `To be clarified`, `Technical Comment` empty for `STD`, `Days BA` / `Days DEV` / `Verified by` empty, every `INTG` item in `Integrations`, unique `Ref`, capacity. It prints the counts used in §4.

## 3. Checks the script cannot make
- every need in the customer documents is covered by at least one item;
- every `STD` answer that relies on Studio says so;
- every source points to the odev worktree of the confirmed version; no Enterprise code in the workbook.

## 4. Final summary
Start from the `check` output: items per type and per group, `To be clarified`, unverified answers (`#FC787D`) and items with an `[ASSUMPTION]`, with their `Ref`; add the main points of attention. Do not repeat these lists in the hand-off block. End by reminding that the workbook is a draft: the BA verifies every item and fills `Verified by`, `Days BA` and `Days DEV`.
