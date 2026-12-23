# Flow whiteboard

## What it shows

* The client's business flows end to end, as described at the kick-off, with the Odoo documents on them
  (quotation → sales order → delivery → invoice → payment; request for quotation → purchase order →
  receipt → bill; and the stock and production steps between).
* One lane per role or department when it matters who does the step or who approves.
* Outside actors at the edge: carrier, bank, payment provider, marketplace, authorities.
* The phase of each part (a label "P1", "P2"…), so the whiteboard also reads as the phasing.

## Colour code

| Colour | Meaning |
|---|---|
| 🟩 **Green** | Decided at the kick-off (or earlier, from a source) |
| 🟥 **Red** | Open point: to dig into, to decide, or not covered by the standard |
| ⬜ Neutral | Context: outside actors, documents, notes |

* Every red element carries a short label of what is open ("approval threshold?", "lot or serial?").
  The same points appear in the minutes with an owner and a date.
* A legend with the three colours is always on the board.
* Out-of-scope flows are left out, or drawn in neutral and labelled "out of scope".

## Tool

Use, in this order:

1. **The whiteboard or diagram feature built into the LLM environment you run in.** Create the board
   there, with the colour code above.
2. If the environment has none, write the diagram as **Mermaid** code with the same colours, so the
   consultant can render it (Mermaid live editor or any Markdown viewer that supports Mermaid):

```mermaid
flowchart LR
  classDef decided fill:#c8f7c5,stroke:#2e7d32,color:#1b5e20
  classDef open fill:#ffcdd2,stroke:#c62828,color:#b71c1c
  classDef neutral fill:#f5f5f5,stroke:#9e9e9e
  Q[Quotation] --> SO[Sales order]:::decided
  SO --> D{Delivery in 1 or 2 steps?}:::open
  D --> I[Invoice at delivery]:::decided
  CARRIER[Carrier]:::neutral -.-> D
```

* Keep the board (or its Mermaid source, `flow-whiteboard.md`) with the project files.
* When the client corrects the flows, update the same board: a point that gets decided turns green.
