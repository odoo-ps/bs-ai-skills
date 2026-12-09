---
name: odoo-impl-go-live
description:
    "Takes a configured phase to production and closes it: test plan and feedback tracking, training
    material, go/no-go checklist, cutover plan, go-live announcement, post-go-live support, phase review
    and opening of the next phase. Use when a phase is configured and must be tested, when test feedback
    comes in, or when a go-live or phase closure approaches."
---

# Testing, training, go-live and closure

## Main objective

A phase goes live when the client has tested it on their own data, the users know what to do on day
one, the opening data reconciles, and everybody agreed on the go. This skill produces each of those
proofs, then closes the phase with what was learned and opens the next one.

---

| Step | Trigger | Deliverables | Read |
|---|---|---|---|
| Test | Configuration of the phase done in test | Test plan, feedback log, fixes routed | [testing.md](references/testing.md) |
| Train | Tests mostly passed | Training plan, user guides per role, session agenda | [training.md](references/training.md) |
| Go / no-go | 1–2 weeks before the target date | Go/no-go checklist, decision recorded | [go-no-go.md](references/go-no-go.md) |
| Cutover | Go decided | Cutover plan, go-live announcement email | [cutover.md](references/cutover.md) |
| Support and closure | Go-live day to 2 weeks after | Daily support log, phase review, next phase opened | [support-and-closure.md](references/support-and-closure.md) |

## Rules that apply to every step

* **The client tests, not the consultant.** The consultant prepares the scenarios and checks them once;
  the acceptance is the client's, on their own data, recorded by name and date.
* **Every feedback item is classified** before anything is changed: bug, configuration, training, new
  need. A new need is not fixed during tests: it is a scope question (`odoo-impl-budget`) or a gap
  (`odoo-impl-gap-to-spec`).
* **No go without reconciled opening data** (`odoo-impl-data-import` → Opening data) and without the
  production configuration completed from the "to redo in production" list.
* **The go is a decision with a name.** The client's decision maker says go, in writing.
* **Production is configured by the consultant**, never through MCP: the cutover plan turns the "to redo
  in production" list and the checked data files into steps the consultant runs in the interface.

## Changelog

- v1 — extracted from steps E4 (tests, training) and E5–E6 of the single `odoo-implementation` skill.
