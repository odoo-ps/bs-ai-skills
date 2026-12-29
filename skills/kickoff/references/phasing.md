# The phasing slide

A 16:9 slide shown to the client to agree on what will be set up, when, and for how many hours. It replaces the
phasing sheet of the kick-off deck: open full screen, or insert the PDF in the deck.

## When

- **Automatically** once `render.py status` says `final` (no blocking point left in `.ko1.json`).
- **On request** ("phasing", "a first draft", in the chat): render it even with open blocking points; the renderer adds
  the PROVISIONAL banner listing their topics. Never remove it by hand: close the blocking points instead.

## Phases

- **Project management first**, about 15% of the total (25 h sold → ~4 h): kick-off, documentation, follow-up. Its
  label is fixed by the renderer; give only `pm.hours`.
- **Then Phase 1, 2…**, named by the renderer in this order (never "MVP"). Each phase delivers something the client
  uses for real, end to end; order by dependency first (products and stock before selling from stock), then by what
  the client needs first (the go-live, a season, a legal date).
- **Phase 1 includes the data import** (contacts, products, stock, recipes…); there is no separate import phase.
- **Later phases** (after the go-live, "phase 2" of the sale) get `"later": true`: hatched, and named when the hours
  do not fit ("…or postpone phase 4").
- `apps`: the apps of the phase in the client's words (`Ventes · Facturation`); `does`: what is set up, in a few words.

## Hours and months

- Hours per phase from the grid of `../sko/references/estimate.md` (the phasing shows hours, the sko brief does not), rounded; an order of magnitude, never a quote. Never shrink
  them to fit the pack: the slide shows the gap ("about 20 h are missing: extend the pack, or postpone phase 4"),
  which the consultant presents to the client.
- `months`: from the kick-off month to the end of the last phase; `start`/`end` are month positions (0 = first
  month, halves allowed), `golive_at` the position of the go-live. A phase of a few hours still spans the weeks the
  client needs to test.

## `.phasing.json`

```json
{
  "client": "Brasserie des Trois Collines", "language": "fr", "golive": "1er juin 2027",
  "months": ["Janv", "Févr", "Mars", "Avr", "Mai", "Juin", "Juil", "Août", "Sept"], "golive_at": 5,
  "pack": 50, "pm": {"hours": 10},
  "phases": [
    {"apps": "Contacts · Achats · Inventaire · Fabrication", "hours": 26, "start": 0, "end": 3,
     "does": "Reprise des données, brassage en 2 étapes, lots et dates limites"},
    {"apps": "Site web · eCommerce · Abonnements", "hours": 12, "start": 8, "end": 9,
     "does": "Boutique en ligne, box mensuelle", "later": true}
  ]
}
```

The renderer refuses a phase `name`, a missing `pm.hours`, months out of range and internal words (risk, blocking, dev,
Studio, module…), and warns when project management is far from 15%. On the page, **Edit** changes
hours and texts in place and recomputes the totals; moving, adding or removing a phase is asked in the chat and
written back to `.phasing.json`.
