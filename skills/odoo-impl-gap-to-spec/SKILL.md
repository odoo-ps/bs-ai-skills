---
name: odoo-impl-gap-to-spec
description:
    "Handles a client need that standard Odoo does not cover: gap card with the standard alternatives
    considered, decision, then the functional specification handed to development (and to the presales
    technical analysis). Use when a gap is detected in a workshop, a test or a client request, or when a
    development must be specified or estimated."
---

# Gap to specification

## Main objective

A development is the most expensive answer a project can give. This skill makes sure it is chosen on
purpose: the gap is documented, the standard alternatives are on the table, the client decides with a
cost in front of them, and only then a functional specification goes to the developers, clear enough
that the technical analysis (`odev-ai` / Ps-Tools) can be built from it without a meeting.

---

## The two deliverables

### 1. Gap card (internal, team's language)

```
GAP-<nn> — <need in a few words>                      Status: to analyse | proposed | accepted | refused | replaced by standard
Need          what the client must achieve, in business terms, and why (the problem, not the request)
Source        meeting / document, date, who asked
Standard alternatives considered
  1. <setting, process change, report, manual step> — what it covers — why it is or is not enough
  2. …
Customisation option   Studio (Odoo Online only) — what it would do — estimate
Development option     what would be built, in one paragraph — rough estimate + buffer — budget risk
Recommendation         the cheapest option that solves the problem, and what the client gives up with it
Decision               who decided, when, which option
```

The gap card is updated, never replaced: when the client picks the standard alternative, the card stays
with status "replaced by standard". The register of gaps in the referential lists every card.

### 2. Functional specification (internal, English, for development)

Only for a gap whose development option the client accepted. Structure:
[references/functional-spec.md](references/functional-spec.md).

## Rules

* **No spec without a gap card**, and no gap card without at least one standard alternative honestly
  considered (`odoo-impl-guidelines` → Standard first).
* **Hosting decides what Studio means** (`odoo-impl-guidelines` → Studio is not neutral). On Odoo.sh and
  On-Premise, a Studio idea is a development, and existing Studio customisations are a migration to
  estimate.
* **The functional spec says what and why; the technical analysis says how.** The developer skill
  `odev-ai` writes the technical lines (models, methods, views) and expects the functional analysis to be
  delivered next to it. So the spec never designs the code: no method names, no XPath, no line counts.
  It gives everything the technical analysis needs to decide them: the business rule, the triggers, the
  data, the screens touched, the edge cases, the acceptance tests.
* **One gap, one spec.** Several needs in one spec hide their individual cost.
* **Every estimate carries its buffer and a budget risk** (low, medium, high) (`odoo-impl-budget`). The
  developer's estimate replaces the consultant's rough one as soon as it exists.
* **The client approves the cost before the development starts**, in writing (email confirmed by reply).

## Changelog

- v1 — extracted from the gaps and specifications part of the single `odoo-implementation` skill;
  functional / technical split aligned with the developer skill `odev-ai`.
