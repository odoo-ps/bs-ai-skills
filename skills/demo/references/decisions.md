# Decision cards: the consultant chooses, then the database is built

Before building a phase, every point that is not plain standard is put to the consultant in the chat, with all its
options, so they decide in one read. Plain choices stay yes/no questions. Nothing else is asked.

## One card per point

```
POINT 2 — Litres sold per order (excise declaration)
Problem: Odoo does not total the litres of an order; the accountant needs them every month.

A. Standard / workaround — export the order lines (quantity × format) to a spreadsheet once a month.
   Client gets: the figure, by hand · Effort ~0.5 h · Code: 0 lines · Plan: any
B. Studio — a "Capacity (L)" field on the product, shown on the order lines.
   Client gets: litres per line, no total · Effort ~1 h · Code: 0 lines · Plan: Custom
C. Small development — a computed "Litres" field on the order (B + a 2-line formula).
   Client gets: the total on every order, filterable · Effort ~2 h · Code: ~6 lines (formula 3, view 3)
   · Plan: Custom · Upkeep: a formula to check at each upgrade, kept by the client

Recommendation: C, the accountant gains time every month.  → A, B or C?
```

- Options always in this order: standard (or a workaround with standard tools), Studio, development. Leave out an
  option that does not exist, and say why in one line (no Custom plan: no Studio, no development in Studio).
- Each option says what the client gets, in their words, and the same four facts: effort in hours (order of
  magnitude, `../../sko/references/estimate.md`), **lines of code** (formula lines + view XML lines; 0 for settings
  and plain Studio fields), plan needed, upkeep.
- A bigger development (several documents, a workflow, a connector) is an option only to say it exists: never built,
  its implications in two lines (cost, Odoo.sh for an Online client, written approval).
- One recommendation, the reason in one line. One question that takes one word to answer.
- All cards in one message, numbered, the most important first; plain yes/no questions after them.

## After the answers

- Record every decision in `<client folder>/.demo/decisions.json` (`{"point": ..., "choice": "A|B|C", "phase": N}`)
  and read it in later phases: a client who refused developments is not asked again for each one.
- Build what was chosen: A → the workaround configured and shown; B → `studio_field` / `studio_view`;
  C → B plus the formula (`customize.md`).
- **Every development chosen is documented** in `<client folder>/developpements/DEV-<NN>-<slug>/`:
  - `README.md`: the need, the decision (who, when, which option and why), what it does, the implications, the lines
    of code, how to set it up in the client's database (Studio menus, step by step), the test to run;
  - `formula.py`: the compute formula exactly as pasted in Studio, with its dependencies on the first line;
  - `view.xml`: the inherited view's XML.
  The PDF's section "Developments, to approve" points to this folder.
