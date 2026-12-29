# The page: `.kickoff.json` and its rules

`render.py guide` renders `<client folder>/.kickoff.json` into `KICKOFF_<slug>.html`: large section titles, each
question in bold with an empty `→` line below for the answer, a Planning block at the end, and a **Copy
document** button that copies the whole guide (colours and sizes kept) for the "Kick off 1" task. The page opens once, when it is final (`render.py ... --open`).

```json
{
  "client": "Brasserie des Trois Collines",
  "language": "fr",
  "header": "Pack 50 h (+20 h à confirmer) · Démarrage visé : 1er juin (année ?)",
  "context": [
    "Bières en bouteilles et en fûts, vendues aux bars, au taproom et bientôt en ligne",
    "Priorités : la production et la traçabilité, puis la consigne des fûts"
  ],
  "sections": [
    {"title": "L'entreprise", "goal": "comprendre qui vous êtes et ce qui coince",
     "questions": ["Présentez-nous la brasserie : votre histoire, votre équipe, qui fait quoi ?"]},
    {"title": "La production", "goal": "savoir comment se déroule un brassin",
     "questions": ["Racontez-moi un brassin, de la recette jusqu'à la bière en bouteille ou en fût."]}
  ]
}
```

- `language`: `en` or `fr` (labels of the page: context title, "Objectif / Goal", Planning, button).
- `header`: one line for the consultant (pack, go-live); the task is internal.
- `sections`: in the order of the thread (`method.md` §2), without numbers (the page numbers them) and without
  Planning (the page adds it).

## What the checker refuses (ERROR) or flags (WARNING)

- ERROR: a missing key, an empty section, a section without a goal, the same question twice.
- ERROR: Odoo vocabulary in a question (bill of materials, manufacturing order, pricelist, reordering rule,
  operation type, valuation, journal, module, Studio…): say it as the client would.
- Not refused: a guide without "Alias domain: Odoo or private?"; the renderer adds it to the first section and to
  `.kickoff.json`. Without an answer after the KO1, the analysis recalls it under "Missing, not blocking".
- WARNING: a question over 160 characters; two questions that look alike.
