# Suggested days (side columns, not counted)

The consultant enters the real Days BA / Days DEV. The suggestion only saves them time and must never be mistaken for
a figure: it lives in columns Q:S, after a blank column, titled NOT COUNTED, and the client copy removes them.

## What a line's days cover

- **Days BA**: configuring and testing that line, and showing it to the key user. Not project management, not
  setup, not go-live: Pricing adds those on top (setup +10 %, go-live +10 %, project management +20 % of BA days).
  Counting them in the line would count them twice.
- **Days DEV**: writing and testing the code of a DEV line. Zero on STD and DATA lines (the checker warns
  otherwise).
- Steps of 0.25 day. Never a range.

## Orders of magnitude seen in a real discovery (a start, not a rule)

| Line | BA | DEV |
|---|---|---|
| A setting, a rule, a filter, a favourite, a Studio field | 0.25 | 0 |
| A small flow (operation type, approval, list for a role) | 0.25 – 0.5 | 0 |
| A flow with several steps, or a project structure with fields | 0.5 – 1 | 0 |
| Users and access rights by role | 0.75 – 1 | 0 |
| A central structure with many Studio fields (e.g. one project per contract, ~25 fields, stages) | 1.5 – 2 | 0 |
| Accounting moved into Odoo (chart, taxes, bank, opening balance, open invoices) | about 3 | 0 |
| An import prepared by the client (products, contacts) | 0.5 – 1.25 | 0 |
| A migration that needs cleaning (open projects, stock with lots) | 1 – 2.5 | 0 |
| An automation or server action with a few lines of code | 0.25 – 0.5 | 0.25 – 0.5 |
| A larger development (several models, a report written by hand) | 0.5 | from 1, say what drives it |

Pick one value per line and write in `basis`, in a few words, what it rests on ("Deux champs Studio + test",
"Import après nettoyage par le client"). For a line To be clarified, give the value for the most likely answer and
say it ("Si un projet par contrat"). For a Drop, leave the suggestion empty.

## What to say to the consultant

In the chat reply, never a total presented as the price: the sum of the suggestions, if given, is labelled
"suggestion only, Pricing uses your figures".
