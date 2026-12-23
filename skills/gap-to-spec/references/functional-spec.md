# Functional specification

File: `spec-gap-<nn>-<short-name>.md`, in English.

```
# GAP-<nn> — <title>
🔒 Client data used — use to be covered by the project's GDPR agreement   (only if it contains client data)

Project: <client> · Odoo <version> · Hosting: <Online | Odoo.sh | On-Premise> · Phase: <n>
Status: draft | validated by consultant | sent to development · Estimate (consultant): <h> + buffer · Budget risk: <low | medium | high>

## Context
The business problem in three to five sentences, and why the standard alternatives were not enough
(one line each, pointing to the gap card).

## Users and moment
Who triggers it, in which app and on which document, at which step of the flow.

## Business rules
Numbered, each one testable:
1. When <trigger>, <what happens>, for <which records> (conditions).
2. …

## Data
Information the feature needs or produces, in business terms: what it is, where it comes from, who fills
it, whether it is mandatory, whether it must appear on a report or be searchable. Existing data that must
be converted (Studio fields, imported values).

## Screens and documents touched
Forms, lists, reports, emails, portal or website pages that change, and what the user sees there.

## Access
Who can see, create, change or approve it.

## Edge cases
Cancellation, return, partial quantity, multi-company, multi-currency, archived records, what happens to
records created before the feature.

## Out of scope
What this specification does not cover, explicitly.

## Acceptance tests
Scenario — steps — expected result. These are the tests the consultant runs before the go-live
(`testing-stories` turns them into the testing stories of the development).

## Open points
Questions that remain, with who answers.
```

## Writing rules

* Business language, not code. "The receipt cannot be validated until the quality check passes", not
  "override `button_validate`". The technical analysis chooses the implementation.
* Use the Odoo names of documents and apps (purchase order, receipt, delivery order) so the developer maps
  them without guessing; technical model names only when they remove an ambiguity.
* Every business rule is covered by at least one acceptance test.
* No estimate of lines of code, files or methods: the technical analysis derives size from its own
  estimate.
