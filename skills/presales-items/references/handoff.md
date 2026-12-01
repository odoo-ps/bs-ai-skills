# Hand-off block

Read before delivering. Add this block at the end of the answer (not in the workbook), so a later step (customer offer, functional specification) can take the items over. Keep it machine-readable.

```
HAND-OFF
from: presales-items@<version>
to: <next step: BA review, customer offer, functional specification>
context: Odoo <version> <edition> · <language>
items:
  - id: <Ref of the item in Items, e.g. 14 or 12.1>
    title: <short title from Business need>
    status: <fit | gap | to verify>
    notes: <one line>
open_questions:
  - <question for the customer or the team>
```

- `<version>`: the skill version shown at the top of `SKILL.md`.
- `status`: `fit` for `STD` items, `gap` for `DEV`, `INTG` and `DATA` items, `to verify` for `To be clarified` items and unverified answers (`#FC787D`).
- Ids are stable: a later step keeps the `Ref` of the item it refines, so the chain from the customer documents to the last deliverable stays traceable.
