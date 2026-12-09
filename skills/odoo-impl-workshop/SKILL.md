---
name: odoo-impl-workshop
description:
    "Prepares and exploits the business-analysis workshops of a phase: analysis questionnaire, user story
    mapping, fit-gap per need, and the configuration checklist that comes out of it. Use when a phase
    starts, before or after a workshop or demo, or when the client sends user stories or a requirements
    document."
---

# Business-analysis workshop

## Main objective

For the phase in progress, get from "how the client works" to "what we configure", with every need
placed in one of three boxes: **standard** (a setting or a process), **customisation** (Studio, where the
hosting allows it) or **gap** (a development, handed to `odoo-impl-gap-to-spec`). The configuration
checklist is the output; nothing is configured that is not on it.

---

## Steps

| Step | Trigger | Deliverables | Read |
|---|---|---|---|
| Prepare | Phase starts, workshop planned | Analysis questionnaire, workshop agenda, demo scenario | [analysis-questionnaire.md](references/analysis-questionnaire.md) |
| Exploit | Workshop transcript or notes, client requirements document, user stories | Minutes (`odoo-impl-meeting-follow-up`), fit-gap, user story status, referential updated | [fit-gap.md](references/fit-gap.md) |
| Plan the configuration | Fit-gap validated | Configuration checklist, ordered, in test first | [configuration-checklist.md](references/configuration-checklist.md) |

## Rules that apply to every step

* **Scope of the phase only.** A need outside the phase is recorded and placed (later phase, out of
  scope); it is not analysed now.
* **Standard first** (`odoo-impl-guidelines` → Standard first). Show the standard in a demo whenever
  possible: a client who sees the standard flow accepts it far more often than one who reads about it.
* **Flow order, not app order.** Analyse a flow end to end (purchase to stock to accounting), because
  the gaps live at the borders between apps.
* **A client document is a source, not a scope.** Requirements documents and user stories sent by the
  client are mapped one by one against what was agreed; what goes beyond the validated scope is a scope
  question for the consultant, flagged in the first points of attention.
* **Every need ends with a status**: standard V1, customisation V1, gap, later phase, out of scope,
  open question. No need stays unplaced.

## Changelog

- v1 — extracted from step E4 (analysis part) of the single `odoo-implementation` skill.
