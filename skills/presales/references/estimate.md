# Estimate: "how long for this pack / this scope?"

The salesperson needs a number to sell; the consultant knows the reality. The skill frames the scope with
questions, gives a wide range with its assumptions, and lets the consultant adjust it before anything is pasted.
This is a presales estimate: independent of any other skill's grid.

## 1. Questions first
Without a clear scope, any number is a guess: ask, and render a `questions` page (copy for the chatter).
Pick only the questions that move the number, grouped by theme, 10 at most:
- **Scope**: which apps, which flows really used (e.g. sales with delivery and invoicing, or quotes only)?
- **Size**: companies, warehouses, users, number of products / customers / orders per month.
- **Data**: what is imported (contacts, products, stock, open invoices, history), from which tool, how clean.
- **Specific**: reports or documents to adapt, approvals, integrations (each one is its own question:
  `integration.md`), localisation (country, accounting).
- **Change**: who is trained, how many sessions, go-live date, a key user available.
- **Constraints**: deadline, budget already announced to the customer, Online / Odoo.sh.

Blocking: the apps and flows in scope. Everything else can be an assumption written next to the number.

## 2. The estimate
The skill has no record of past packs to learn from: it gives an order of magnitude, never a precise figure.
- A **wide, rounded range** for the whole scope (`about 40 to 80 h`): bounds rounded to tens, the top about
  twice the bottom, never a single number. One line says what pushes it up.
- Built from blocks, shown to the consultant in a table (block, weight `small / medium / large`, assumption):
  project management, each app or flow, data imports, documents, training, each integration or development (its
  own line, "to be confirmed by a developer"). No hours per block: only the consultant turns them into hours.
- Project management and training are never forgotten.
- Base the blocks on the questions' answers, not on a fixed grid. Say which blocks are the least certain.

## 3. The page
- `sections` (for the consultant, not copied): the table of blocks with the assumptions, then "To check" —
  the 2 or 3 blocks where their experience should overrule the skill.
- `answer` (copied in the ticket): the range, what it includes, the assumptions, what it excludes, the next step.
  No block detail unless the consultant wants it in.
- Verdict level `estimate`, text: "Order of magnitude: about X to Y h, to be confirmed by the consultant."
- The consultant reviews and edits `answer.json` (or asks to change a block) before copying: the skill never
  presents its range as final.
