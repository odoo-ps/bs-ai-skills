---
name: gap-to-spec
description:
    "Documents a need that standard Odoo does not cover and turns it into a specification: gap card with
    the options and their cost, client decision, then the functional specification handed to development.
    Use when functional-technical-challenge concludes 'Not standard', or when a development must be
    specified or estimated."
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

`functional-technical-challenge` has run and its verdict is `Not standard`. If not, run it first: this
skill does not look for standard options again, it reuses the ones found.

## 1. Gap card (internal, team's language)

File: `gap-<nn>-<short-name>.md`

```
GAP-<nn> — <need in a few words>     Status: to analyse | proposed | accepted | refused | replaced by standard
Need             from the challenge: what the client must achieve, and why
Source           meeting / document, date, who asked
Standard options from the challenge: each option, and what it does not cover
Studio option    Odoo Online only — what it would do — estimate + buffer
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

* **Studio depends on the hosting.** On Odoo Online it is an option, with its estimate. On Odoo.sh and
  On-Premise it is a development, and existing Studio changes are a migration to estimate.
* **The spec says what and why; the technical analysis says how.** No method names, no XPath, no line
  counts.
* **One gap, one spec.** Several needs in one spec hide their individual cost.
* **The buffer is shown separately.** The developer's estimate replaces the consultant's as soon as it
  exists.
* **The client approves the cost in writing before the development starts**; `project-history` logs it.

## Changelog

- v3 — renamed from `odoo-impl-gap-to-spec`; the search for standard options moved to
  `functional-technical-challenge`; decision logged by `project-history`.
- v2 — standalone, acceptance tests feed `testing-stories`.
- v1 — created; functional / technical split aligned with `odev-ai`.
