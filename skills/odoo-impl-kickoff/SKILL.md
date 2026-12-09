---
name: odoo-impl-kickoff
description:
    "Takes an Odoo project from the kick-off to a validated phasing: kick-off debrief, phasing proposal,
    flow diagram, master data request, validation meeting agenda and follow-up, launch of phase 1. Use
    when you have a kick-off transcript or notes, need a phasing or flow map, or debrief the validation
    meeting."
---

# Kick-off to validated phasing

## Main objective

Turn what was learned at the kick-off into a project plan the client signs off: phases with their apps,
scope, hours and target dates, and one picture of the client's flows. Nothing of phase 1 is configured
before the phasing is validated, because the phasing is what protects the budget and the go-live date.

Preparing the kick-off itself (handover analysis, feasibility, kick-off guide, agenda, email) belongs to
`/sko` when it is installed. Without it, use [references/handover.md](references/handover.md).

---

## Steps

| Step | Trigger | Deliverables | Read |
|---|---|---|---|
| Handover (fallback) | Vendor task, sales notes, no `/sko` | Referential initialised, kick-off email, kick-off questionnaire | [handover.md](references/handover.md) |
| Kick-off debrief | Kick-off transcript or notes | Kick-off minutes, referential updated, phasing proposal, flow diagram, master data request, validation meeting agenda | [kickoff-debrief.md](references/kickoff-debrief.md), [phasing.md](references/phasing.md), [flow-diagram.md](references/flow-diagram.md) |
| Validation | Validation meeting transcript | Minutes, validated phasing, phase 1 launch (analysis questionnaire via `odoo-impl-workshop`), first imports if files are ready | [validation-meeting.md](references/validation-meeting.md) |

## Rules that apply to every step

* **Read the referential first** (`odoo-impl-project-file`) and update it in the same answer.
* **The phasing carries hours.** Every phase is estimated with its buffer (`odoo-impl-budget`). A phasing
  without hours cannot be validated, because the client would be validating a promise nobody priced.
* **Scope is written as in / out.** Everything discussed and not in phase 1 is placed explicitly: a
  later phase, or out of scope. "We'll see" is an open question with an owner, not a scope.
* **Master data is requested right after the kick-off**, not at the end of phase 1: data files are the
  longest item on the client's side (`odoo-impl-data-import` → calendar).
* **Minutes follow `odoo-impl-meeting-follow-up`.** This skill adds the phasing, the diagram and the
  data request on top.
* **Contradictions with the handover are raised**, not absorbed: what the sales team sold and what the
  client describes often differ, and the difference is a budget question.

## Changelog

- v1 — extracted from steps E1–E3 of the single `odoo-implementation` skill; kick-off preparation left to
  `/sko`.
