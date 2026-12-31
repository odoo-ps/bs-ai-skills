---
name: kickoff
description:
    "Use at the start of an Odoo project, before or after the kick-off (KO, KO1), and at any moment of the project to draw or correct a flow, a process or the whiteboard. Before: the user gives
    a sales task, a qualification or sales notes, or asks for the kick-off questions; researches the
    company and writes the questionnaire. After: the user gives the kick-off transcript or notes, or
    asks what is still missing, for the flow whiteboard, a phasing, a planning, a roadmap or a budget split. Triggers: 'prepare
    the kick-off', 'here is the sales task', 'propose a phasing', 'prépare le kick-off', 'les questions
    du KO', 'voici la tâche du sales', 'voici le transcript du KO', 'qu'est-ce qu'il manque pour le phasing', 'dessine les flux', 'schématise ce processus', 'draw this process', 'fais le
    phasing', 'fais la roadmap'. Not for later meetings (meeting-follow-up)."
metadata:
    version: "6.0"
---

# Kick-off

## Main objective

Arrive at the kick-off knowing the client, ask the questions that matter, and leave with one picture
everybody agrees on: how the flows will run in Odoo, what is decided, what is still open, and how the
project is cut into phases, hours and dates.

**Works with** `impl-guidelines` (house rules) · `project-history` (creates the history, new entries) ·
`meeting-follow-up` (the minutes) · `functional-technical-challenge` (needs to dig into).

---

**Defaults, not obligations.** Do only the part that is asked (just the questions, just the phasing). The structure of the
questionnaire, the board and the roadmap are starting points. What the consultant asks for, or usually does, wins over them.

## Step 1 — Before the kick-off: the questionnaire

**Input**: the sales task, its comments, the sales meeting transcript if there is one.

1. Extract what was sold and said: apps, hours, users, entities and sites, deadlines and what drives them,
   integrations, promises made by sales.
2. Research the company on the web: [references/company-research.md](references/company-research.md).
3. List what is specific to the trade, then write the questionnaire (Excel) in everyday words, without Odoo vocabulary:
   [references/question-starters.md](references/question-starters.md) for the questions,
   [references/questionnaire.md](references/questionnaire.md) for the structure and the script.
4. Tell the consultant, separately, what looks under-sold or risky (a flow needs an app that was not sold,
   a deadline does not fit the hours). Never in a client document.
5. No `project-history.md` yet → `project-history` creates it, with the Odoo version, the hosting, the plan (Standard
   or Custom: it decides whether Studio exists) and the LLM providers the client approved. Unknown → they become questions for the kick-off.

## Step 2 — After the kick-off: whiteboard and roadmap

**Input**: the kick-off transcript or notes.

1. Write the minutes with `meeting-follow-up`, if they are wanted.
2. Complete **the same questionnaire** with the answers, what is missing, the extra information, the tricky points and
   the documents to receive: [references/questionnaire.md](references/questionnaire.md). No separate analysis file.
3. Draw the flow whiteboard, one band per flow, with the path of the goods (HTML): [references/flow-whiteboard.md](references/flow-whiteboard.md).
4. Propose the phasing, budget and timeline, and build the page (HTML):
   [references/roadmap.md](references/roadmap.md). Provisional while a point blocks.
5. List the open points (red on the board) with who answers and by when: they are the next meeting's
   agenda.

## Rules

* **Few files**: the questionnaire, the whiteboard and the roadmap. The JSON files are working files: do not deliver them.
* **Facts come from a source.** Anything else is an assumption, written as such, or a question.
* **Each flow is drawn with the standard Odoo answer.** A solution the client brings without its reason,
  or a need the standard may not cover, is red and goes to `functional-technical-challenge`.
* **Sold vs described**: every difference with what was sold is listed for the consultant, never for the
  client.
* **A proposal is not a decision.** Phasing, hours and dates enter `project-history.md` as `Scope`,
  `Estimate` and `Deadline` only once the client has validated them.
* **Language**: whiteboard and roadmap in the client's language, questionnaire in the language of the
  meeting, notes to the consultant in the team's language.

## Changelog

- v6 — after the first tests: questionnaire in Excel, completed after the kick-off instead of a separate analysis;
  roadmap in HTML; whiteboard drawn by a script: one band per flow, path of the goods from location to location, no arrow from one flow to
  another, rules under each flow, questions in one table; a button downloads it for Excalidraw.
- v5 — trade first and everyday words, question starters per activity, analysis of what is missing, PROVISIONAL
  phasing (method from the QuickStart team).
- v4 — each part can be asked alone; formats are defaults; description with trigger phrases.
- v3 — renamed from `odoo-impl-kickoff`; aligned on `project-history` and
  `functional-technical-challenge`.
- v2 — two steps: questionnaire (with web research), then whiteboard and roadmap slide.
- v1 — created.
