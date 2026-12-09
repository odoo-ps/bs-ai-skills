---
name: odoo-impl-project-file
description:
    "Keeps the project referential (clients/<client>/00_referentiel_projet.md) as the single source of
    truth of an Odoo implementation: creates it, reads it before any work, updates it after every meeting
    or deliverable. Use when starting a project, opening a session on a project, or after any meeting,
    decision, data file or deliverable."
---

# Project referential

## Main objective

One file holds everything known about the project: context, people, scope, phasing, decisions, open
questions, gaps, data, budget, configuration status, meetings. Every other `odoo-impl-*` skill reads it
before producing and updates it after. A session that starts without reading it works from memory, and
memory is where projects drift.

---

## Where it lives

The project's **brain** is its storage space: the folder `clients/<client>/`, with the referential,
the minutes, the specs and the documents the client sent. The referential is its index.

* `clients/<client>/00_referentiel_projet.md`, in the skills repository workspace. `<client>` is the
  client's short name in lowercase with hyphens.
* It is the same file the `/sko` skill creates before the kick-off. When it exists, **keep its
  structure**: add the sections below that are missing, never reorganise what is there.
* Every other deliverable of the project is saved next to it, numbered in the order the project
  produces them: `01_…`, `02_…` (minutes, questionnaires, gap cards, specs, test plans). The referential
  lists them in its meetings and deliverables history.
* Outside this workspace (a chat with no file access), deliver the referential in the answer and ask the
  consultant to store it.

## Rules

* **Read it first**, every session, before answering anything about the project, and check the line
  "LLMs approved by the client" (`odoo-impl-guidelines` → Client consent per LLM).
* **Update it after** every meeting, decision, data file received or deliverable produced, in the same
  answer. Report the update in one line; it is the only write that needs no approval
  (`odoo-impl-guidelines` → Consultant control).
* **Only what changes** is shown to the consultant; the file itself is rewritten in full.
* **Dated and sourced.** Every decision, open question and gap carries a date and its source.
* **Every decision carries its reason**, in business terms. At the end of the project the decision
  record (`odoo-impl-project-handover`) is built from it; a decision without a reason cannot be
  explained to whoever takes over.
* **Nothing is deleted.** A replaced decision stays, marked "replaced on <date> by …"; a closed question
  stays, marked "answered on <date>: …". The history is what lets you explain a scope change.
* **Not a transcript.** The referential holds conclusions; the discussion that led to them stays in the
  minutes it points to.
* **The current step is explicit**, in the header (see the template), so the next session knows where
  the project stands without reading everything.

## Sections

Use [references/template.md](references/template.md) to create the file or to complete one created by
`/sko`.

| Section | Updated by |
|---|---|
| Header (version, hosting, plan, language, people, LLMs approved, tools, current step) | any skill, when it changes |
| Context and scope | `odoo-impl-kickoff`, `odoo-impl-workshop` |
| Contacts | any meeting |
| Phasing | `odoo-impl-kickoff`, `odoo-impl-go-live` (phase closure) |
| Understanding per business flow | `odoo-impl-workshop` |
| Decisions · Open questions | `odoo-impl-meeting-follow-up` and every skill |
| Gaps and development requests | `odoo-impl-gap-to-spec` |
| Data | `odoo-impl-data-import` |
| Configuration and "to redo in production" | `odoo-impl-database-changes` |
| Tests | `odoo-impl-go-live` |
| Budget | `odoo-impl-budget` |
| Meetings and deliverables history | every skill |
| (read at the end) | `odoo-impl-project-handover` builds the decision record from it |

## Changelog

- v1 — extracted from the single `odoo-implementation` skill; aligned on the `/sko` referential path.
