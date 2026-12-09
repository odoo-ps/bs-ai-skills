---
name: odoo-impl-budget
description:
    "Tracks the hours of an Odoo implementation pack: estimates per app and per phase with a visible
    buffer, consumed vs remaining, status and alerts, impact of every scope change and development. Use
    when estimating a phase or a gap, when consumed hours are updated, when the client adds or reverses a
    need, or when the budget looks tight."
---

# Budget

## Main objective

Most packs run out of hours silently: a little scope added at every meeting, re-work after a reversed
decision, a development under-estimated. This skill makes the remaining hours visible at every step, so
the consultant raises the problem while there is still room to choose (cut scope, move to a later phase,
sell a complementary pack) instead of discovering it at go-live.

---

## Rules

* **Every estimate shows its buffer separately**: `32 h + 5 h buffer`. Default buffer 15 %, more for a
  phase with heavy data, integrations or an undecided client. Never fold the buffer into the figure.
* **Estimate in two passes.** Per app at the handover (to check the pack holds), then per phase and per
  flow after the kick-off (to build the phasing). Re-estimate a phase before it starts, using the
  review of the previous one.
* **Ask for consumed hours** when they have not been updated since the last meeting. Record the date
  and how many consultants are billed per meeting; a meeting with two consultants costs twice.
* **Status** in the referential, recomputed at every update:
  * **OK**: remaining estimate + buffer fits in the remaining hours;
  * **TIGHT**: it fits only by using the buffer;
  * **OVER**: it does not fit;
  * **DRIFTING**: consumed hours of the current phase exceed its estimate by more than its buffer, even
    if the total still fits.
* **TIGHT, OVER and DRIFTING are the first point of attention**, in every answer, until resolved. State
  the gap in hours and two or three options (cut or move scope, simplify a flow, complementary pack).
  The decision is the consultant's, with the client and the sales or business advisor.
* **Every scope change is priced.** A need added, a decision reversed after validation, a client document
  that goes beyond the validated scope: record `date — change — +/- h — approved by` in the referential.
  Reversals after validation are scope changes even when they look small.
* **Every development carries a budget risk** (low, medium, high), from the gap card
  (`odoo-impl-gap-to-spec`): high when the estimate is uncertain, the need is not stable, or it touches
  a core flow.
* **Budget stays internal.** It never appears in a client email unless the consultant decides to raise
  it; then it is a dedicated email (scope warning), not a line in a follow-up.

## Point budget format

```
Budget — <date>
Sold <h> · Consumed <h> (updated <date>) · Remaining <h>
Estimated remaining <h> + <h> buffer → Status: OK | TIGHT | OVER | DRIFTING
Per phase: Phase 1 <consumed>/<estimate> · Phase 2 …
Changes since last point: <date — change — +/- h>
Options (if not OK): 1. … (−h)  2. … (−h)  3. …
```

## Scope warning email

When the scope keeps moving after validation, draft for the consultant an email that lists the changes
since validation with their dates, their impact in hours, and proposes a freeze of the scope of the
current phase, a list of changes for after the go-live, and written confirmation of decisions from then
on. Factual and calm: the email protects the relationship as much as the budget.

## Changelog

- v1 — extracted from the budget rules (v3) of the single `odoo-implementation` skill; DRIFTING defined
  per phase and the scope warning email added from the AI implementation pilot.
