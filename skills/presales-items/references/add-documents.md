# Adding documents to an existing workbook

Read when the user brings new documents (a transcript, workshop notes, a new version of the specifications) for a workbook already delivered. The workbook is the source of truth, not the JSON of a previous session: consultants may have corrected answers, estimated, set `Drop` or `Verified by` since.

## 1. Start
- Ask for the **latest version** of the workbook, attached as .xlsx, and the new documents. Never start from an older output or an old JSON.
- Session start (`SKILL.md` §1) as usual, but take the version, edition, hosting, language, phases and groups from the workbook (`Readme`, `Settings`) and ask only for confirmation. In `Readme`, update only `Date / Version` (next version) and `Generated with`.
- Export the workbook to the JSON you will edit:

```bash
python3 <skill>/scripts/items.py export <workbook.xlsx> <items.json>
```

It prints the counts, the next free `Ref`, the items the consultants already estimated and the `Drop` items.

## 2. Comprehension questions
Replace the 3 questions of §1.4 with **1 to 3 questions on what the new documents change** (scope, a decision reversed, a new process). None if they only add detail.

## 3. Analyse the new documents
Read the items of the JSON first. For each need in the new documents, decide:

| Case | What to do in the JSON |
| --- | --- |
| **New** need | New item, next free `Ref`, in its group (an existing group's header row is not repeated). |
| **Completes** an item (detail, figure, confirmation) | Edit that item; keep its `Ref`. |
| **Contradicts** an item (decision reversed, need dropped) | Do not write yet: list it with both versions and ask the user. Never remove an item: if the need is dropped, the BA sets `Drop`. |
| Already covered, nothing new | Nothing. |

- Every new or edited item gets a `source:` line in `Sources` naming the document it comes from (`source: workshop 2 transcript (2026-12-10)`). `stats` refuses a new item without one.
- Never change `Days BA`, `Days DEV`, `Verified by` (the JSON has no such keys) and keep `Drop` as the BA set it.
- An edited item goes through the checks again (step 4): its `Confidence` follows its new content.

## 4. Checks, statistics and tests
Code and documentation checks (odev-code-checks §2) only for new and edited items. Then:

```bash
python3 <skill>/scripts/items.py stats <items.json> --base <workbook.xlsx>
```

On top of the usual statistics, it compares with the workbook: new and changed items (with the columns changed), items missing from the JSON (error), changed items the consultants had already estimated, and items whose answer changed after a database test. The test options cover new and changed items only.

- **Answer changed after a test**: the test may no longer prove the answer. Offer to run it again (it is part of the test options); otherwise remove its `test:` line and its `Tests` entry, and set the `Confidence` again.
- Then propose the tests (db-tests.md) as usual.

## 5. Workbook
`fill` with the **existing workbook as source** and a new output name (`<original name> — Claude <date>.xlsx`): existing `Ref` rows and group header rows are updated in place, new items are added after the last row, the `Integrations` rows of a `Ref` in the JSON replace that `Ref`'s rows, `Tests` rows with the same script are replaced. The consultants' columns are never written.

New items land after the last row, not inside their group: say so in the summary (the BA can move the rows; the `Ref` stays the same).

## 6. Final summary
The usual summary (delivery.md §4), preceded by what the new documents changed, from `stats --base`:
- new items, with their `Ref` and short title;
- edited items, with what changed in one line;
- contradictions and the user's decision;
- **estimates to review**: changed items the consultants had already estimated;
- tests run again or removed.
