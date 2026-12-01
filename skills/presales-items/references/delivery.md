# Delivery

Read when opening the file to fill it, and again before delivering.

## 1. Work on a copy
Never overwrite the original.
- Work only on the .xlsx the consultant attached. Open it with formulas (not `data_only`) to keep array formulas, validations and conditional formatting.
- Deliver the filled copy as a new file named `<original name> — Claude <date>.xlsx`. The consultant reviews it and replaces the original.
- Never read or write the file from a shared drive. If the consultant points to an online spreadsheet, ask them to export it as .xlsx and attach it.

## 2. Checks before delivery
- no value outside the lists in `Phase`, `Group`, `Type of work`, `Must / Nice`, `Adoption Risk`;
- no `Must` row without `Phase`;
- every `To be clarified` has an `[OPEN POINT]`;
- `Technical Comment` empty for `STD`;
- `Days BA`, `Days DEV`, `Verified by` empty;
- every `INTG` item has at least one row in `Integrations`;
- every need in the customer documents is covered by at least one item;
- every source points to the odev worktree of the confirmed version, and no Enterprise code is pasted in the workbook.

## 3. Final summary
A few lines: number of items per group and per type, number of `To be clarified`, number of answers in blue, main points of attention. Then list the answers in blue and the `[OPEN POINT]` items, by `#`, for the BA to check or take to the customer. End by reminding that the workbook is a draft: the BA verifies every item and fills `Verified by`, `Days BA` and `Days DEV`.
