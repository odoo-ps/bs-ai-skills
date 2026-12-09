# Support and closure

## Post-go-live support

* A daily log for the first two weeks, in the feedback log format (`testing.md`), with the same types.
* Watch the first closings: first invoices posted, first payments reconciled, first stock moves valued,
  first fiscal report. Problems surface there, not on day one.
* Training issues are answered with the user guide, and the guide is improved when it was unclear.

## Phase review (1–2 weeks after go-live)

* What went live versus what was planned; what moved to a later phase and why.
* Hours: estimated versus consumed per step, and why they differ (`odoo-impl-budget`). This is the most
  valuable input for estimating the next phase.
* Open items carried over, with owners.
* What to change in the way of working for the next phase (client availability, data quality, meeting
  rhythm).

## Handing over

When the project (or the last phase) passes to support, or the brain is shared with the client or
another consultant, run `odoo-impl-project-handover`.

## Opening the next phase

* Update the phasing table (phase N "closed", phase N+1 "in progress") and the current step in the
  referential.
* Re-estimate phase N+1 with what was learned, before its first workshop.
* Start `odoo-impl-workshop` for phase N+1.
