# The brief: one page, more for a very big project

The consultant reads it quickly and knows where to dig. Everything else stays out.

## Layout (fixed, rendered by `build_brief.py`)

1. Title: `SKO` badge + client name; one grey line: activity · platform · version (assumed or not) · run.
2. Pack line: a colour light and `Pack: comfortable | tight | too short` (FR: `large | tendu | trop court`), no
   hour figure in it; then its 1 to 3 reasons and one sentence of advice (`estimate.md`).
3. Run 1: **Ask the salesperson** — run 2: **Changed at handover**.
4. **Points to check, by app**: red first, then orange, then the green lines, the `Suggestion — <app>` block last.
   Next to each title, the verdict of the block (standard, Studio, light code, possible development, development),
   computed from its needs: do not repeat it in the title.

## Writing rules

- **No technique.** No code path, model, field, method, module name or version comparison in the brief. The
  checker rejects them. Proofs go in `.sko.json` → `proofs`.
- **Short.** One page for a usual project: about 6 salesperson questions, 8 app blocks, 3 points per block, one line
  per point. A very big project (many apps, companies or sites, several developments) may take several pages: never
  drop or merge a real point to save space.
- **Concrete, whatever the length.** Each line names a need, a risk or a question of this client that changes what the
  consultant does. No generic advice, no repetition, no standard feature described: if removing a line loses
  nothing, remove it. The most important blocks stay on page 1.
- **Each red or orange block has a `Check:` point**: what the consultant must dig, written as questions to bring to
  the KO1 ("Check: kegs numbered? deposit amount? manual line OK for go-live?").
- A point says the **risk**, not the feature: "Works only if every ingredient is tracked by lot", not "Lot tracking
  exists".
- Block title = apps + topic: `Inventory · POS — keg deposit`. Add `(P1)` when it is the client's first priority.
- Salesperson questions are the ones only the salesperson can answer: what was shown or promised in the demo,
  what was promised as automatic, hours top-up, database URL / version, a deadline without a date,
  who decides. Bold the topic. Never personal judgements on people.
- Zero invention: every point rests on the qualif, the notes or the code. A deduction is written as a question.
- A date without a year is a question, never a red point on its own.
- Language: English by default; French (`"language": "fr"`) when the qualification or the notes are in French, or
  when the consultant asks.

## `.sko.json`

The working file of the client folder; the next run reads it instead of redoing the analysis.

```json
{
  "client": "Brasserie des Trois Collines",
  "activity": "Craft brewery",
  "platform": "Online",
  "version": "20.0",
  "version_assumed": true,
  "run": 1,
  "language": "en",
  "pack": {"hours": 50, "fit": "red",
           "why": ["Seven apps, website included, for a 50 h pack", "Keg deposit does not exist in Odoo"],
           "note": "Raise a top-up with the salesperson before the KO1."},
  "salesperson": ["**Keg deposit** was shown in the demo but does not exist in Odoo. What exactly was promised?"],
  "handover": [],
  "needs": [{"id": "n1", "need": "Track deposits on kegs", "verdict": "dev", "ref": "no 'deposit|returnable|consign' in stock, point_of_sale, sale, product"},
            {"id": "n2", "need": "Quotes from the product catalogue", "verdict": "standard", "ref": "standard"}],
  "apps": [
    {"title": "Inventory · POS — keg deposit", "flag": "red", "needs": ["n1"],
     "points": ["Not in Odoo, and Studio cannot do it: development, or a manual workaround to design",
                "Check: kegs numbered? deposit amount? is a manual deposit line OK for go-live?"]},
    {"title": "Suggestion — Barcode", "flag": "green", "suggestion": true,
     "points": ["Standard, goes with Inventory: scanning at receptions"]}
  ],
  "facts": ["scope: Sales, POS, Inventory, Manufacturing, Purchase, eCommerce, Invoicing (qualif)"],
  "proofs": [{"topic": "keg deposit", "branch": "20.0", "ref": "no 'deposit|returnable|consign' in stock, point_of_sale, sale, product"}]
}
```

`needs`: every need with its `id` and verdict (`flags.md`, section 0): `standard`, `studio`, `light_code`,
`maybe_dev` or `dev`. In `apps`, `needs` lists the ids the block covers; a block about no need (deadline, SPoC) has none.
`facts`: the few facts the next run needs (scope, pack, deadline, contacts' roles, source in brackets). `proofs`:
one entry per code check. None of them is printed.

## Run 2

Read `.sko.json` and the notes. Notes win over the qualification. Then:
- `run` → 2; `salesperson` → emptied: each answer either closes a point or moves into its app block;
- `handover`: what the notes changed or added (max 6, one line each: "Keg deposit: manual line accepted for go-live");
- `needs`: keep the ids and the verdicts, change only those the notes or the code contradict, add the new needs;
- update flags, points and the colour with its reasons; check in the code only what is new. A `.sko.json`
  from before the colours still has `estimate` / `spread`: replace them with `fit` and `why`.
