---
name: odoo-impl-project-handover
description:
    "Closes an Odoo project's brain for sharing: writes the client-safe decision record (every final
    implementation decision and why it was taken) into the project storage, and the handover note for
    support or the next consultant. Use when the project or a phase goes live and passes to support, or
    when the brain is about to be shared with the client, support or another consultant."
---

# Project handover

## Main objective

The project brain (the project's storage space: `clients/<client>/` with the referential, minutes,
specs, client documents) holds everything, including what only the team should read. Before it is
shared, add one text file that anyone can read, the client included: the **final** implementation
decisions and the logical reason behind each. Whoever takes over (support, another consultant, the
client's new employee) understands why the system works as it does without digging through the history.

---

## Deliverables

1. **Decision record**: `clients/<client>/99_decision-record.md`, in the client's language.
   Client-safe by construction. Structure below.
2. **Handover note** (only when handing over to support or another consultant):
   `clients/<client>/98_internal-handover-note.md`, in the team's language. Internal; see below.
3. **Sharing check**: the list of files in the brain that must not be shared as they are, for the
   consultant to decide (see "Before sharing the brain").

## Decision record

```
# <Client> — Implementation decisions
Odoo <version> · <hosting> · Live since <date> · Last updated <date>

## Scope
What is in production, per phase; what was deliberately left out and the reason, stated neutrally.

## Decisions by business flow
### <Flow, e.g. Purchase to receipt>
- **<Decision>.** <Why: the business need, the rule or constraint, and the advantage of this choice.>
  Configuration: <where it lives in Odoo>. Since <date>.

## Customisations and developments
<Name> — what it does — why the standard was not enough — where it is documented.

## Data
What was imported, from which source, as of which cut-off date.

## Where to find more
Knowledge articles per flow, user guides.
```

### Rules for every line

* **Only the final decision.** Not the decisions it replaced, not the options considered, not proposals
  that were accepted then dropped, not how long it took to decide. If the history matters to understand
  the system (data created under the old rule still exists), state the fact, not the story: "Products
  created before <date> use … ."
* **"It was decided to … because …"** Every decision is written in the impersonal form with its business
  reason. Never "the consultant decided", "the client refused", "after long discussions", "as agreed
  despite…": no person is the subject of a decision, nobody is credited or blamed.
* **The reason is logical and self-sufficient.** A reader who was not in any meeting understands it.
  "Because it was asked" is not a reason; find the need behind it in the sources. When the sources give
  no reason, write the decision and ask the consultant for the reason instead of inventing one.
* **Nothing internal.** Leave out: budget, hours, overruns, commercial discussions, delays and their
  causes, disagreements, the team's opinions of the client, test failures, re-work, AI usage incidents,
  open internal doubts.
* **Nothing that would surprise the client unpleasantly.** Read each line as the client's director
  would. If a line could start an argument, it does not belong in this file; if the fact still matters,
  phrase it neutrally or move it to the handover note.
* **Sourced but not quoted.** Every decision comes from the referential or the minutes; meeting names
  and dates may appear as "since <date>", never as excerpts of a discussion.

## Handover note (internal)

For support or the next consultant only, never placed where the client can read it: open items and
known issues, workarounds in place, pending gaps with their status, the "to redo in production" items
left, the people and how to work with them, budget status, the things that went wrong and should not be
repeated.

## Before sharing the brain

* List every file of `clients/<client>/` and mark each: shareable as is · internal (budget, handover
  note, internal minutes, gap cards with estimates, scope warnings) · contains other parties' data.
* When the brain goes to the **client**, propose to share only the shareable files plus the decision
  record; the consultant decides.
* Sharing is done by the consultant; this skill never shares or moves anything
  (`odoo-impl-guidelines` → Consultant control).

## Changelog

- v1 — created with the library: client-safe decision record at the end of a project, requested by the
  implementation team.
