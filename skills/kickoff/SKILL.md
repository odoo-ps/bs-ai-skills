---
name: kickoff
description:
    "Prepares and debriefs the kick-off of an Odoo project. Before: from the sales task, its comments and
    the sales meeting transcript, plus web research on the company, writes the consultant's kick-off
    questionnaire. After: from the kick-off transcript, draws the flow whiteboard (decisions in green, open
    points in red) and proposes the phasing, budget and timeline as a roadmap slide. Use when a sales task
    is received, when a kick-off transcript is available, or when a phasing or roadmap is asked for."
---

# Kick-off

## Main objective

Arrive at the kick-off knowing the client, ask the questions that matter, and leave with one picture
everybody agrees on: how the flows will run in Odoo, what is decided, what is still open, and how the
project is cut into phases, hours and dates.

**Works with** `impl-guidelines` (house rules) · `project-history` (creates the history, new entries) ·
`meeting-follow-up` (the minutes) · `functional-technical-challenge` (needs to dig into).

---

## Step 1 — Before the kick-off: the questionnaire

**Input**: the sales task, its comments, the sales meeting transcript if there is one.

1. Extract what was sold and said: apps, hours, users, entities and sites, deadlines and what drives them,
   integrations, promises made by sales.
2. Research the company on the web: [references/company-research.md](references/company-research.md).
3. Write the questionnaire: [references/questionnaire.md](references/questionnaire.md).
4. Tell the consultant, separately, what looks under-sold or risky (a flow needs an app that was not sold,
   a deadline does not fit the hours). Never in a client document.
5. No `project-history.md` yet → `project-history` creates it, with the Odoo version, the hosting and the
   LLM providers the client approved. Unknown → they become questions for the kick-off.

## Step 2 — After the kick-off: whiteboard and roadmap

**Input**: the kick-off transcript or notes.

1. Write the minutes with `meeting-follow-up`.
2. Draw the flow whiteboard: [references/flow-whiteboard.md](references/flow-whiteboard.md).
3. Propose the phasing, budget and timeline, and build the slide:
   [references/roadmap.md](references/roadmap.md).
4. List the open points (red on the board) with who answers and by when: they are the next meeting's
   agenda.

## Rules

* **Facts come from a source.** Anything else is an assumption, written as such, or a question.
* **Each flow is drawn with the standard Odoo answer.** A solution the client brings without its reason,
  or a need the standard may not cover, is red and goes to `functional-technical-challenge`.
* **Sold vs described**: every difference with what was sold is listed for the consultant, never for the
  client.
* **A proposal is not a decision.** Phasing, hours and dates enter `project-history.md` as `Scope`,
  `Estimate` and `Deadline` only once the client has validated them.
* **Language**: whiteboard and slide in the client's language, questionnaire in the language of the
  meeting, notes to the consultant in the team's language.

## Changelog

- v3 — renamed from `odoo-impl-kickoff`; aligned on `project-history` and
  `functional-technical-challenge`.
- v2 — two steps: questionnaire (with web research), then whiteboard and roadmap slide.
- v1 — created.
