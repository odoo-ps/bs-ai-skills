# Hand-off block

Read before delivering. Add this block at the end of the answer (not in the workbook), so a later step (customer offer, functional specification) can take the items over. Keep it machine-readable. The workbook is the source of truth: list only the items a later step must act on, not every item.

```
HAND-OFF
from: presales-items@<version>
to: <next step: BA review, customer offer, functional specification>
context: Odoo <version> <edition> · <language>
workbook: <output file name>
items:
  - id: <Ref of the item in Items, e.g. 14 or 12.1>
    title: <short title from Business need>
    status: <gap | to verify>
    confidence: <Verified | Partial | Unverified>
    notes: <one line>
open_questions:
  - <question for the customer or the team>
```

- `<version>`: the skill version shown at the top of `SKILL.md`.
- `items`: only `gap` items (`DEV`, `INTG`, `DATA`) and `to verify` items (`To be clarified`, `Partial` or `Unverified` confidence). `STD` items in `Verified` stay in the workbook only; they are still reviewed by the BA there.
- Ids are stable: a later step keeps the `Ref` of the item it refines, so the chain from the customer documents to the last deliverable stays traceable.
