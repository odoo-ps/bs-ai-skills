---
name: testing-stories
description:
    "Use when something must be tested by the consultant or the client: a flow is configured or
    validated, a module is ready, a development spec is finished, or the user asks what to test. Writes
    the test cases (normal case, exceptions, the client's industry, regression), by default as a
    spreadsheet the client fills in. Triggers: 'write the test cases', 'what should the client test',
    'test plan', 'UAT', 'écris les tests', 'plan de test', 'scénarios de test', 'que doit tester le
    client', 'le flux est validé'. Not for automated tests of code."
metadata:
    version: "4.0"
---

# Testing stories

## Main objective

A flow is not done when it is configured; it is done when the client has run it on their own cases and
signed it off. This skill writes those cases: every way the flow will really be used, including the
variants and exceptions the client's industry brings, and everything around it that the change could
have broken. The client tests, the spreadsheet records who tested what and with which result.

**Works with** `impl-guidelines` (house rules) · `configuration-module` and `gap-to-spec` (before) ·
`project-history` (decisions to prove, result) · `knowledge-documentation` (after).

---

**Defaults, not obligations.** The spreadsheet, its columns and the number of stories can change: a short list in the chat is
fine for a small flow. What the consultant asks for, or usually does, wins over them.

## When it runs

| Trigger | Scope of the stories |
|---|---|
| A flow is validated and its `configuration-module` is built | The flow end to end, its variants and exceptions, the flows it touches |
| A development specification is finished (`gap-to-spec`) | The acceptance tests of the spec, the flow around the development, regression on what it changes |

## Inputs

* `project-history.md`: decisions and their reasons, open points, `Config` entries.
* The validated flow (whiteboard, minutes) or the finished specification.
* What changed: the content list of the configuration module, or the development.
* The client's industry and constraints (from the kick-off and `project-history.md`).

## How to build the stories

Follow [references/story-design.md](references/story-design.md). In short:

1. **Happy path first**: the flow as the client runs it most days, with their real products, partners
   and roles.
2. **One story per decision**: every decision recorded for the flow is proven by at least one story
   (decided "deliveries in two steps" → a story that goes through both steps).
3. **Variants and exceptions**: partial quantities, returns, cancellations, back-orders, other currency,
   other company, missing data, a user without the right access.
4. **Industry stories**: the cases the client's sector makes critical (lot recall in food or pharma,
   expiry dates, serial number warranty, excise, B2B price lists, drop-shipping…). Only the ones that
   apply to a decision or a constraint of this client.
5. **Regression**: the neighbouring flows the change could affect (a new route → check the purchase
   receipt still works; a new field on the invoice → check the invoice report and the e-invoicing).
6. **Acceptance tests of the spec**, unchanged, when the trigger is a development.

## Output

A spreadsheet (.xlsx) built with `scripts/build_testing_stories.py` from a JSON list of stories, in the
**client's language**. Columns, sheets and statuses: [references/spreadsheet.md](references/spreadsheet.md).
If the script cannot run, deliver the same columns as a CSV.

## Rules

* **Written for the person who tests**: business words, the client's names for things, the exact Odoo
  document and button names; no technical model or field names.
* **Each story is testable alone**: its preconditions say what must exist before (a product with lots,
  a customer with a price list), and its expected result is observable on screen or on a document.
* **No invented requirement.** A story tests what was decided or what the standard does; an industry case
  that was never discussed becomes a question for the consultant, not a story the client fails.
* **Priority**: *Must* for what blocks the go-live of the flow, *Should* for the rest. The flow is
  accepted when every *Must* story has passed.
* **Source per story**: the `D-nn` entry, spec rule or constraint it proves.
* **Tester per story**: a role from the client's organisation, and a name when known.
* **After the tests**: an accepted flow is a `Config` entry in the history; a failed story that reveals a
  new need is a change request, not a silent fix.

## Changelog

- v4 — format and depth are defaults; description with trigger phrases.
- v2 — renamed from `odoo-impl-testing-stories`; stories point to `D-nn` entries of `project-history.md`.
- v1 — created: testing stories when a flow is validated or a spec is finished; spreadsheet output.
