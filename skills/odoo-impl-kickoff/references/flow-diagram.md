# Flow diagram

## What it shows

* The client's business flows end to end, as the client described them, with Odoo's documents on them:
  request → quotation → order → delivery → invoice → payment; request for quotation → purchase order →
  receipt → bill; and the stock steps between.
* One lane per actor or department when roles matter (who approves, who receives).
* The phase of each part, by colour or label, so the diagram doubles as the phasing picture.
* Integrations and outside actors (carrier, bank, payment provider, authorities) as boxes at the edge.
* Open questions as a visible marker on the flow they affect.

## What it does not show

* Menus, fields or settings: it is a business picture for the client, not a configuration plan.
* Flows that are out of scope, unless marked as such.

## Which tool

Use the first option available, in this order, and say which one you use:

1. **A diagram or whiteboard feature built into the environment you run in**, no MCP needed (for example
   a whiteboard, canvas or diagram output the LLM interface offers natively). Prefer it: it needs no
   setup and no connection.
2. **A diagram tool connected through MCP** (Excalidraw or equivalent), when no built-in option exists or
   the team needs that tool's file. If it is not connected, say that the diagram needs an MCP connection
   to it, or another diagram tool, and how to connect it.
3. **Text fallback**: a numbered flow per process in the answer, or Mermaid code the consultant can
   render, while the tool is missing.

* Creating the diagram in a tool follows the consultant's approval (`odoo-impl-guidelines` → Consultant
  control).
* When the client corrects the flow at the validation meeting, update the same diagram instead of
  creating a new one.
