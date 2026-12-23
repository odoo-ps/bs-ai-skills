# Development

## 1. Impact note (default)
When the standard, Studio and light code do not cover the need, or cover it only partly, the answer shows the
standard flow first, then a short note, never a full design:

> **With a development:** <what it would add, one sentence>. Impact: <what changes for the users>, <what it
> touches (sales, invoicing, portal…)>, <what to keep in mind: upgrade, Custom plan, Odoo.sh or Online>.

No hours, no lines of code, no technical detail. If sales then asks for an estimate, write the full spec (§ 2).

## 2. Full spec for the developer (when sales asks for an estimate)
The developer is not an Odoo functional expert: explain the business first, then point at the code.
The page has no "Copy answer" for this part; it is the PDF sent to the developer. The ticket answer stays short
(HOW / AS IS / TO BE) and ends with "Technical analysis: see attached PDF".

Sections, in this order:
1. **The need, and why** — who does what today, what goes wrong, what they want instead. Plain words, 5 lines max.
2. **What the users will see** — annotated screenshots of the test database: the standard screen today, boxed
   where the change goes (`warn` boxes, label "new field: …", "new button: …"). A mock-up of the new element is
   drawn as a box with a label, never as a fake screen.
3. **Technical scope** — a table: model (`sale.order.line`), field or method, type, what to add or change, read
   in the code of the version (`file:line` of the definition). Relations (`many2one` to …), stored or computed,
   views to inherit (by XML id), reports and portal templates that show the data.
4. **Impacts** — what else reads or writes those fields (invoice creation, portal, reports, other apps), access
   rights, multi-company, data migration of existing records, upgrade risk.
5. **Open points** — what the developer must decide or ask.

Still no estimate. A range is given only if sales explicitly asks, as "about X to Y days, to be confirmed by the
developer", and never in lines of code.
