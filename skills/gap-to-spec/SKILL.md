---
name: gap-to-spec
description:
    "Use when a development, or a Studio change with formulas, must be described, estimated or approved: the need is
    known and the standard does not cover it, or the user asks for a spec, a gap card or a brief for the
    developers. Writes the gap card (options, cost, risk) and, once accepted, the functional
    specification. Triggers: 'write the spec', 'spec this development', 'estimate this dev', 'gap
    analysis', 'écris la spec', 'fais une fiche d'écart', 'analyse fonctionnelle', 'brief pour les
    devs', 'chiffre ce développement'. If nobody has looked for a standard answer yet, use functional-
    technical-challenge first."
metadata:
    version: "5.0"
---

# Gap to specification

## Main objective

A development is the most expensive answer a project can give. This skill makes sure it is chosen on
purpose, with its cost visible, then described clearly enough that the technical analysis
(`odev-ai` / Ps-Tools) can be built from it without a meeting.

**Works with** `impl-guidelines` (house rules) · `functional-technical-challenge` (before: need and
standard options) · `project-history` (the decision) · `testing-stories` and `odev-ai` (after).

---

## Entry condition

The need is known and a standard answer has been looked for: usually `functional-technical-challenge` has run
and option C (development) was chosen on its decision card. If not, run it first. If the consultant has already made that analysis, take
theirs and go on: do not make them start over.

**Defaults, not obligations.** The card and the spec structure can be adapted to the size of the need or to the
team's own template. Asked for the spec only → write the spec.

## 1. Gap card (internal, team's language)

File: `gap-<nn>-<short-name>.md`

```
GAP-<nn> — <need in a few words>     Status: to analyse | proposed | accepted | refused | replaced by standard
Need             from the challenge: what the client must achieve, and why
Source           meeting / document, date, who asked
Standard options from the challenge: each option, and what it does not cover
Studio option    Custom plan only — what it would do — estimate + buffer
Dev option       what would be built, in one paragraph — estimate + buffer — budget risk (low | medium | high)
Recommendation   the cheapest option that solves the problem, and what the client gives up with it
Decision         D-nn in project-history.md
```

The card is updated, never replaced: when the client takes the standard option after all, it stays with
status "replaced by standard".

## 2. Functional specification (internal, English)

Only when the client accepted the development. File: `spec-gap-<nn>-<short-name>.md`. Structure:
[references/functional-spec.md](references/functional-spec.md).

## Rules

* **Studio depends on the plan, then on the hosting.** Standard plan: no Studio. Custom plan on Odoo Online: a normal
  option, with its estimate. Custom plan on Odoo.sh or On-Premise: ask the development team first; they may want it as
  code, and existing Studio changes are then a migration to estimate.
* **No Python module on Odoo Online.** A need that requires one also requires a move to Odoo.sh or On-Premise: say it
  in the recommendation.
* **The spec says what and why; the technical analysis says how.** No method names, no XPath, no line
  counts.
* **One gap, one spec.** Several needs in one spec hide their individual cost.
* **The buffer is shown separately.** The developer's estimate replaces the consultant's as soon as it
  exists.
* **The client approves the cost in writing before the development starts**; `project-history` logs it.

## Changelog

- v5 — Studio rule by plan; starts from option C of the decision card.
- v4 — accepts the consultant's own analysis; structures are defaults; description with trigger phrases.
- v3 — renamed from `odoo-impl-gap-to-spec`; the search for standard options moved to
  `functional-technical-challenge`; decision logged by `project-history`.
- v2 — standalone, acceptance tests feed `testing-stories`.
- v1 — created; functional / technical split aligned with `odev-ai`.
