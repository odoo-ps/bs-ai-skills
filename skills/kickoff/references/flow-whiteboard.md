# Flow whiteboard

One HTML board, `flows-<client>.html`: the flows of the project from end to end, where the goods go, and what is still
to decide. For the kick-off, or any time a process must be drawn. It must be understood without explanation by somebody
who was not at the meeting.

```bash
python3 scripts/build_flows.py flows.json flows-<client>.html
```

**One file.** Deliver the HTML only. Its button "Download for Excalidraw" gives the same board as an `.excalidraw` file,
for a consultant who wants to move the blocks by hand (in Excalidraw: menu › Open; a step moves in one piece and its
arrows follow).

* The board was edited by hand → ask for that `.excalidraw`, read its texts, update `flows.json`, rebuild the HTML and
  say what changed. The HTML stays the reference.
* Client data: no Excalidraw share link and no live collaboration without the client's agreement.

The script places everything: one band per flow, steps from left to right, exceptions below, arrows only between
neighbours. You decide the content.

## 1. Agree on the content first

Give the flows and their steps as a short list in the chat and wait for the consultant's OK, unless they asked for the
board directly.

* **Every flow of the project, not only logistics.** Start from the scope: the apps sold, the sections of the
  questionnaire, `project-history.md`. Purchase, each sales channel (online, phone, shop), returns, claims, production,
  services, accounting: each one that exists for this client is a band, or a line in `later`. Say what you leave out
  and why. An example shows the style, not the scope. Only one flow is asked → draw only that one.
* **A flow goes from a trigger to a result** ("From purchase to shelf", "From order to cash"). Receipt belongs to the
  purchase flow and delivery to the sales flow, unless that makes more than 7 steps.
* **3 to 7 steps**, when all goes well. **Exceptions that matter** are branches: a condition, then one or a few steps.
* **A step is a real action** and starts with a verb. Not a click, not a setting.
* Only the current version: nothing a later decision replaced.

## 2. Put each thing in its place

| It is… | It goes in |
|---|---|
| an action | a step; a quality or customs check has `"check": true` |
| a setting or a rule ("first expiry, first out") | `rules` of the flow |
| a question about one step | `open` on that step: the step turns red |
| a question about the flow, data to receive | `points` of the flow |
| a question about the whole project | `points` of the board |
| something for later or out of scope | `later` |

An open question is never a box of its own. All of them come back in one table at the end, with who answers.

**The goods.** When a flow moves goods, draw one step per move, with the Odoo operation in `doc` ("WH/IN", "WH/PICK") and
the exact locations in `place` ("Supplier → WH/Quarantine"). Checks sit where they really happen, and failed goods have
their own branch and location. The script warns when goods leave from another place than where they arrived.

## 3. Make it easy to understand

* The client's words. Explain or replace acronyms; an Odoo name goes in `doc`, not in the title of the step.
* One idea per card: `label` 45 characters at most, `doc` 75, `place` 50, `open` 80, written as a question.
* `who` is a role, not a person. Names go in `answers`.
* No internal code (question number, `D-nn`) in the texts; if it is needed, `ref` puts it in the final table only.
* The same step in two flows is drawn once; the other flow says "same as step 2.5".

## JSON

```json
{
  "title": "Acme — Business flows", "language": "en",
  "subtitle": "State on 2027-01-15 · 🔒 Client data used — use to be covered by the project's GDPR agreement",
  "flows": [
    {"id": "buy", "name": "From purchase to shelf", "phase": "P1", "goal": "Goods ready to sell", "to": "sell",
     "steps": [
       {"label": "Order from the supplier", "who": "Buyer", "doc": "Purchase order"},
       {"label": "Receive the goods", "who": "Warehouse", "doc": "WH/IN, scan of the lot", "place": "Supplier → WH/Input"},
       {"id": "qc", "label": "Check the lot", "who": "Quality", "check": true},
       {"label": "Put on the shelves", "who": "Warehouse", "place": "WH/Input → WH/Stock",
        "open": "Which locations?", "answers": "Warehouse manager"}],
     "branches": [{"from": "qc", "if": "the check fails",
       "steps": [{"label": "Block the lot", "who": "Warehouse", "place": "WH/Input → WH/Blocked"}]}],
     "rules": ["First expiry, first out"],
     "points": [{"open": "Lot or serial number?", "answers": "Quality"}]},
    {"id": "sell", "name": "From order to cash", "phase": "P2", "from": "buy", "steps": [{"label": "Take the order"}]}],
  "points": [{"open": "Opening balances to receive", "answers": "Accountant"}],
  "later": ["Automatic replenishment"]
}
```

* `to`, `from` (flows) and `back_to` (a step) are written on the board instead of long arrows.
* Colours: green decided, red to decide, grey outside Odoo (`"state": "neutral"`), dashed for later
  (`"state": "later"`). No other colour.

## 4. Before you hand it over

Compare the bands with the scope once more: is a flow missing? Then read each band aloud from left to right: is a step
missing, repeated or useless? Can you follow the goods from door to door? Are the questions the same as in the
questionnaire?

**A change** → edit the last JSON and rebuild, never start over. It prints on A3 landscape.

## If the script cannot run, or the consultant prefers another tool

Excalidraw, the whiteboard of your environment or Mermaid, with the same rules: one band or one diagram per flow, steps
left to right, exceptions below, no arrow from one flow to another, questions in a list.
