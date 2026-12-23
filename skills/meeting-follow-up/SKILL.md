---
name: meeting-follow-up
description:
    "Turns a client meeting transcript or notes into its follow-up: minutes with decisions, to-dos, open
    questions and next meeting, and the follow-up email to the client. Use whenever a meeting transcript,
    AI meeting notes or the consultant's raw notes are given on an Odoo project."
---

# Meeting follow-up

## Main objective

Every meeting ends with a written trace the client can answer "yes" to: what was decided, who does what
by when, what is still open. The email and the project history come from the same minutes, so they never
disagree.

**Works with** `impl-guidelines` (house rules) · `project-history` (past decisions, new entries) ·
`functional-technical-challenge` (needs that came up).

---

## Deliverables, in this order

1. **Minutes**: `minutes-<topic>-<YYYY-MM-DD>.md`, internal, in the team's language.
2. **Follow-up email** to the client, in the client's language, under 200 words. A draft the consultant
   copies.
3. **Points of attention** for the consultant.
4. **History entries**, suggested by `project-history` in its block at the end of the answer.

## Minutes structure

```
# <Topic> — <date> (<participants>)
🔒 Client data used — use to be covered by the project's GDPR agreement

## Decisions          one line each, with its reason; "replaces D-nn" when it changes an earlier one
## Understanding      only what is new or corrected about the client's flows
## To-dos             owner — action — due date; client and team separated
## Open questions     question — who answers — by when
## Needs to challenge need or requested solution — for functional-technical-challenge
## Budget impact      hours consumed by the meeting; scope added or removed
## Next meeting       date, time, topic, who must attend, what to prepare
```

Sections with nothing to say are left out.

## Rules

* **What counts as a decision** is set by the decision test of `project-history`. What fails it is an open
  question or a change request.
* **A reversed decision** is shown with the original one and its reason, as `project-history` does, and
  listed in the email so the client confirms it in writing.
* **Transcripts are noisy**: fix Odoo vocabulary silently; quote and flag ambiguous figures, dates and
  names instead of guessing.
* **What the consultant told the client** (a recommendation, a warning) is in the minutes: it protects the
  project when the topic comes back.
* **The email holds only what the client must confirm or do**: decisions, their to-dos, the next meeting.
  Internal to-dos, budget and doubts stay out.

## Changelog

- v3 — renamed from `odoo-impl-meeting-follow-up`; decision test and history entries left to
  `project-history`; needs routed to `functional-technical-challenge`.
- v2 — standalone, minutes saved with the project.
- v1 — created.
