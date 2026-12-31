---
name: meeting-follow-up
description:
    "Use as soon as the user gives or mentions a client meeting: a transcript, Gemini or Teams notes,
    rough notes, or asks for the minutes, a recap or the follow-up email after a meeting. Triggers:
    'here are the meeting notes', 'write the follow-up email', 'fais le CR', 'voici les notes de la
    réunion', 'voici le transcript', 'fais le mail de suivi', 'résume le meeting', 'qu'est-ce qu'on a
    décidé'. Produces only what is asked (minutes, email, or both), in the user's own style when known.
    Not for the kick-off meeting (kickoff), nor for an email unrelated to a meeting."
metadata:
    version: "4.1"
---

# Meeting follow-up

## Main objective

Every meeting ends with a written trace the client can answer "yes" to: what was decided, who does what
by when, what is still open. The email and the project history come from the same minutes, so they never
disagree.

**Works with** `impl-guidelines` (house rules) · `project-history` (past decisions, new entries) ·
`functional-technical-challenge` (needs that came up).

---

## What to produce

**Only what is asked.** "Write the follow-up email" → the email, not the minutes. "Fais le CR" → the minutes.
Notes with no request → the minutes and a draft email. In every case, end with the points the consultant
must know (a contradiction, a doubtful figure) and the entries `project-history` suggests, if any.

**A flow changed in the meeting?** Offer to update the flow whiteboard (`kickoff`, step 2), so that the board always
shows the current version.

## The consultant's style comes first

The email goes out under their name, so it must sound like them. Take the style from, in this order:

1. what they ask for now;
2. their preferences: personal instructions, or a past email they give as a model;
3. the defaults below.

No preference known → write with the defaults, and offer once to follow a past email of theirs. Never tell them
their format is wrong; never bring a default back once they have changed it.

**Defaults, all of them free to change**: email in the client's language, short (about 200 words), decisions
then to-dos then next meeting; minutes in the team's language, saved as `minutes-<topic>-<YYYY-MM-DD>.md`,
with the sections below.

## Default sections of the minutes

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

Drop, add, rename or reorder sections as the meeting or the consultant needs.

## What does not change, whatever the style

* **What counts as a decision** is set by the decision test of `project-history`. What fails it is an open
  question or a change request.
* **A reversed decision** is shown with the original one and its reason, as `project-history` does, and
  listed in the email so the client confirms it in writing.
* **Transcripts are noisy**: fix Odoo vocabulary silently; quote and flag ambiguous figures, dates and
  names instead of guessing.
* **What the consultant told the client** (a recommendation, a warning) is in the minutes: it protects the
  project when the topic comes back.
* **Nothing internal in the email**: team to-dos, budget and doubts stay out, unless the consultant asks for
  them.
* **Nothing invented**: a missing date or name is `[to complete]`. The email is a draft; the consultant sends it.

## Changelog

- v4.1 — offers to update the flow whiteboard when a flow changed.
- v4 — produces only what is asked; the consultant's style before the default format; description with the
  phrases that start the skill, in English and French.
- v3 — renamed from `odoo-impl-meeting-follow-up`; decision test and history entries left to
  `project-history`; needs routed to `functional-technical-challenge`.
- v2 — standalone, minutes saved with the project.
- v1 — created.
