---
name: odoo-impl-meeting-follow-up
description:
    "Turns a client meeting transcript or notes into its follow-up: minutes with decisions, to-dos,
    open questions and next meeting, the follow-up email, and the referential update. Use whenever you
    receive a meeting transcript, AI meeting notes or the consultant's raw notes on an Odoo project."
---

# Meeting follow-up

## Main objective

Every meeting ends with a written trace the client can answer "yes" to: what was decided, who does what
by when, what is still open. The client acts on the email, the team acts on the referential; both come
from the same minutes, so they never disagree.

---

## Deliverables, in this order

Input: a transcript, AI notes or the consultant's notes. Client emails go to `odoo-impl-client-email`.

1. **Minutes** (internal file `clients/<client>/NN_minutes-<topic>-<date>.md`), in the team's language.
2. **Follow-up email** to the client, in the client's language, under 200 words.
3. **Referential update** (`odoo-impl-project-file`): decisions, open questions, gaps, data, budget,
   meetings history.
4. **Points of attention** for the consultant.

## Minutes structure

```
# <Topic> — <date> (<participants>)
🔒 Client data used — use to be covered by the project's GDPR agreement

## Decisions          one line each, with its reason; what replaces an earlier decision says so ("replaces 12/03")
## Understanding      only what is new or corrected about the client's flows
## To-dos             Owner — action — due date; client and team separated
## Open questions     question — who answers — by when
## Gaps detected      need — first standard idea — to analyse with odoo-impl-gap-to-spec
## Budget impact      hours consumed by the meeting; scope added or removed
## Next meeting       date, time, topic, who must attend, what to prepare
```

Sections with nothing to say are left out.

## Rules

* **Decisions are what was decided**, not what was discussed. A preference voiced by one person is not a
  decision; it becomes an open question for the person who decides.
* **Transcript rules** apply (`odoo-impl-guidelines` → Transcripts are noisy): fix Odoo vocabulary
  silently, quote and flag ambiguous figures, dates and names.
* **A reversed decision is a scope change.** Record it with what it replaces and send it to
  `odoo-impl-budget` for its impact; list it in the email so the client confirms it in writing.
* **Statements the consultant made to the client** (a recommendation, a warning, "we freeze the scope
  first") are recorded: they protect the project when the topic comes back.
* **The email repeats only what the client must act on or confirm**: decisions to confirm, the client's
  to-dos, the next meeting. Internal to-dos, budget and doubts stay out.
* **Hours.** Record the meeting duration and the number of consultants billed in the budget section.

## Changelog

- v1 — extracted from the minutes format of the single `odoo-implementation` skill; structure taken from
  the follow-ups used in the AI implementation pilot.
