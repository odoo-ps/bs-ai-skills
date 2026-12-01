# Hand-off block

When a skill's output feeds another skill, add this block at the end of the answer. The next skill reads it as its input; keep it machine-readable.

```
HAND-OFF
from: <skill>@<version>
to: <next skill>
context: Odoo <version> <edition> · <language>
items:
  - id: <stable id of the item in the source deliverable, e.g. the `#` of a requirements list: 14 or 12.1>
    title: <short title>
    status: <fit | gap | to verify>
    notes: <one line>
open_questions:
  - <question for the customer or the team>
```

Ids are stable: a later skill keeps the id of the item it refines, so the chain from the first input (RFP, workshop notes) to the last deliverable (analysis, offer, spec) stays traceable.
