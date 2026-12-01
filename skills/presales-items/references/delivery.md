# Delivery

Read when opening the file to fill it, and again before delivering.

## 1. Work on a copy
Never overwrite the original.
- Work on the file chosen at session start (`SKILL.md` §1.3): the project file attached, another template loaded by the user, or a copy of `assets/presales-items-template.xlsx`. Never modify the file in `assets/`.
- Open the file with openpyxl as `load_workbook(path, rich_text=True)`: keeps formulas, validations, conditional formatting and the rich text already in the file (not `data_only`, not `read_only`).
- Deliver the filled copy as a new file: `<original name> — Claude <date>.xlsx`, or `Discovery Analysis — <Client> — Claude <date>.xlsx` when it starts from a template. The consultant reviews it and replaces the original.
- Never read or write the file from a shared drive. If the consultant points to an online spreadsheet, ask them to export it as .xlsx and attach it.

## 2. Checks before delivery
- example rows of the template cleared (after the user's validation, template-structure);
- every `STD` answer that relies on Studio says so in `Functional answer`;
- no value outside the lists in `Phase`, `Group`, `Type of work`, `Must / Nice`, `Adoption Risk`;
- no `Must` row without `Phase`;
- every `To be clarified` has an `[OPEN POINT]`;
- `Technical Comment` empty for `STD`;
- colours as in writing-rules (fills, bold, tag colours), hidden columns untouched;
- `Days BA`, `Days DEV`, `Verified by` empty;
- every `INTG` item has at least one row in `Integrations`;
- every need in the customer documents is covered by at least one item;
- every source points to the odev worktree of the confirmed version, and no Enterprise code is pasted in the workbook.

## 3. Final summary
A few lines: number of items per group and per type, number of `To be clarified`, number of unverified answers (`#FC787D`), number of items with an `[ASSUMPTION]`, main points of attention. Then list, by `Ref`, the unverified answers, the items with an `[ASSUMPTION]` and the `[OPEN POINT]` items, for the BA to check or take to the customer. End by reminding that the workbook is a draft: the BA verifies every item and fills `Verified by`, `Days BA` and `Days DEV`.
