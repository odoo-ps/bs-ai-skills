# From the workshop notes to the items

## 1. Coverage: nothing forgotten

Gemini notes have a summary, "Décisions", "Étapes suivantes" and "Détails". The details carry the needs; the
decisions and next steps are easy to lose. Before writing, list every point of every part and give each one a
destination:

| Destination | When |
|---|---|
| an item (new, or an existing one completed) | a need the client wants Odoo to cover |
| a Drop with its reason | decided against, out of this analysis, or kept outside Odoo |
| To be clarified | discussed but not decided, or postponed to another workshop |
| a question for the next workshop (chat reply) | not discussed enough to write a line |
| nothing | pure context (history of the company, people's opinions) |

A decision "En accord" always shows: in the solution of the line it shapes ("Validé en atelier 1"), or as a Drop.
A next step of the consultant ("configurer…", "envoyer un exemple…") is not an item: it goes to the chat reply.

Notes are written by a machine and the consultant's own documents can hold mistakes: when two sources disagree
(a name, a number, a decision), do not pick one silently, write the question.

## 2. Groups: logical flows ("scopes")

- A group is a flow the client recognises, named in their words: "Centre de tri", "Stock chantier & consignation",
  "Facturation & analytique". Not an Odoo app.
- Data first ("Données & reprise": products, contacts, imports, users and access rights), then the flows in the
  order the business works, then accounting.
- Each group gets a letter (A, B, C… in the order of `groups`); refs are computed by the template: A.01, A.02…
- **Pricing adds up 9 groups only** (Data!A4:A12). Groups that only hold Drops do not count. With more scopes,
  merge groups and use **sections** to show the finer split (a section is a separator row, free text, e.g.
  "PUBLIC (GRANDS COMPTES)", "CENTRE DE TRI"). For a very big project, keep the same logic: fewer, wider groups;
  more sections.
- Sections: by client flow or by phase, case by case; the last one is always "DÉCISIONS / HORS PÉRIMÈTRE" with
  the Drops.

## 3. Type

| Type | When |
|---|---|
| STD | standard configuration, Studio fields and views, automations without code, reports built with Studio |
| DEV | any line of code: Python in an automation or server action, a module, a QWeb report written by hand |
| INTG | data exchanged with another system (API, EDI, connector, webhook, file exchange) |
| DATA | import or migration (products, contacts, open projects, starting stock, opening balance) |

A DEV line always has a Technical Comment: what is built, "environ N lignes de code", and what to validate.

## 4. Priority and phase

- **Must**: needed to work on day one, or a development whose value the client confirmed.
- **Nice**: useful, can wait; it stays in the file with its estimate (Pricing shows it apart).
- **Drop**: decided against or out of the analysis; always a reason and the workshop ("Refusé en atelier 1 : …").
- **To be clarified**: not decided yet. Write what is missing in the solution ("To be clarified : …") and add the
  question to the chat reply.
- **Phase 1 to 4** only (Timeline adds up Phases 1 to 4). Phase 1 is what the client needs to start; follow the
  order of the flows. A Drop has no phase.

## 5. A new run on the same client

- Start from the previous `discovery.json`: keep the `id`, the order and the wording the consultant may have
  corrected. Never rewrite a line the new notes do not touch.
- A workshop can reverse a decision (e.g. a process first kept on Excel, then brought into Odoo): change the line
  (priority, solution), and the diff will show it. Never keep two contradicting lines.
- Run `fill.py diff` and give its result in the chat reply.

## 6. The chat reply (no other file than the Excel)

Short, for the consultant only, in their language:

1. **Questions for the next workshop**, grouped by theme, ready to ask (the To be clarified lines and the points
   not discussed enough).
2. **What changed since the last run** (the diff, in a few lines): new lines, decisions reversed.
3. **Lines to look at**: DEV lines, checker warnings kept on purpose, assumptions, anything that could not be
   checked in the Odoo code.
4. **Points of the notes not turned into a line**, and why (context, next steps of the consultant).
5. **To fill by hand, advice only** (never written by the skill): the Timeline calendar (starting week,
   preparation, go-live and buffer weeks of each phase, rows 36 to 39: the template still holds its example
   values), the days per week of BA and DEV, Customer involvement, and in Pricing the number of users, hosting and
   extra activities. Give what the workshops said (e.g. "12 utilisateurs cités en atelier 1") as a suggestion.
