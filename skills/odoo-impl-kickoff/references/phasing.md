# Phasing

## Cut by business value and dependency

* A phase goes live on its own: it delivers a flow the client uses for real, end to end. A phase that
  only "configures an app" without a usable flow is not a phase.
* Order phases by dependency first (accounting before invoicing flows that post in it; products and
  stock before sales from stock), then by what the client needs first (legal deadlines, first goods,
  first sales).
* Phase 1 is the smallest set that meets the first hard deadline. Everything else waits.

## The phasing table

| Phase | Apps | Scope (flows) | Hours + buffer | Status | Target go-live |
|---|---|---|---|---|---|

* Status: proposed, validated, in progress, live, closed.
* Hours come from `odoo-impl-budget`, buffer shown separately. When the total exceeds the hours sold,
  say it in the first point of attention and propose what moves to a later phase or to a complementary
  pack. Never compress estimates to make the table fit.
* Out-of-scope items are listed under the table, with the date they were excluded.

## What the client validates

* The phases, their scope and their target dates.
* The out-of-scope list.
* The client's commitments the dates rely on (data files, availability for workshops and tests).
