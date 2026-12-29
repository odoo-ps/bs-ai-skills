# Flags: what deserves the consultant's attention, and how to check it in the code

The question that matters most: **is each need standard, Studio, or a development that Studio cannot replace?**
The brief prints what can go wrong; plain standard is grouped in one green line per group of apps.

## 0. One verdict per need

So that two runs on the same qualification agree, go through **every** need of section 3 (and the flows of section 2
that need Odoo), in the order of the text, and write one line each in `.sko.json` → `needs`. Take the **first** level
that covers the need as it is written (same levels as the `presales` skill):

| `verdict` | Meaning | Flag in the brief |
|---|---|---|
| `standard` | A feature or a setting covers the need as it is written | 🟢 (🟠 if it is a choice hard to undo) |
| `studio` | A field, a view change, an automation **without code**, a report edit | 🟢 (🟠 if the content is not defined, or no Custom plan) |
| `light_code` | A Studio computed field, or an automation running a few lines of Python: code the client keeps and must approve | 🟠 |
| `maybe_dev` | One of the levels above is enough under one reading of the need, not under the other | 🟠, the point gives both readings |
| `dev` | The need **as it is written** is beyond all of them (logic across several documents, a new workflow, a connector), and the code shows it | 🔴 |

`dev` needs a proof in the code and the client's own words; a doubt or a deduction is `maybe_dev`. `ref` is the
proof; obvious standard needs no search (`"ref": "standard"`). A run on a client that already has `needs` keeps
the verdicts, unless a new input or the code contradicts one.

Each need has an `id`; each app block lists the ids it covers. The brief prints the heaviest verdict of the block
next to its title, so "standard, to decide early" is never mistaken for "possible development". Every need that is
`light_code`, `maybe_dev` or `dev` must be in a block; the checker refuses a flag that does not match the verdict.

## 1. The three flags

| Flag | Meaning | Typical signs |
|---|---|---|
| 🔴 `red` — development needed | Odoo does not do it, Studio cannot either, and the client's wording ("automatic", "always", "per …") asks for it | Feature absent from the code; logic across apps; a connector to write |
| 🟠 `orange` — borderline / to frame | Standard or configuration, but only under a condition the client may not meet, or a choice that is hard to undo | Works only if X; irreversible setting; demo shown on another version; heavy unknown in hours; Studio needed without a Custom plan |
| 🟢 `green` — standard | Nothing to dig | Grouped in one line ("Sales · Purchase — standard, nothing to dig") |

Flag every **demo promise** that is not plain standard: the salesperson must confirm it before the client hears
otherwise from the consultant (it goes in the salesperson questions in run 1).

**App not in the sold scope**: adding an Odoo app is easy, so it is a **suggestion**, never a constraint. When a flow
the client describes would be covered by such an app (e.g. Barcode with Inventory), write one 🟢 block, last,
titled `Suggestion — <app>` (several apps: the same block), with `"suggestion": true` and what it brings in one line. It has no effect on
the colour of the pack and is not a salesperson question. What still counts is the need itself: if the app does not
cover it either, the need gets its own verdict.

## 2. What to look for in the qualification

Scan section 3 (needs, demo) and section 4 (priorities) first; that is where the risk is. Compare section 2
(how they work today) and section 3. For each need ask:
- Does it cross two apps, or combine two features (e.g. lots + POS, rental + several warehouses)? Two standard
  features may not work together → follow the flow in the code.
- Does the wording ask for more than the standard ("automatically", "real time", "per customer", "always")?
- Is it in the `Watch for` list of the app file (`apps/<app>.md`)?
- Is it legal (excise, e-invoicing, certified POS)? The code proves the module exists, never the rule: the rule is
  a `Check:` point for the client or their accountant. Country rules: `legal.md`.
- Does it need Studio while the licence is not Custom (Online)? → orange, the client pays a different plan.

## 3. Checking in the code (read-only, targeted)

Check every need that is not obviously standard. Stop as soon as the proof is found: 1–3 searches per point.

1. Module name: never from memory, names change between versions.
   `python3 <skill>/scripts/odoo_source.py find --branch <b> "<functional name>"`, then
   `where --branch <b> <module>`. Missing module → it may be a Settings option: `setting --branch <b> "<keyword>"`.
2. The feature: the field, option or method that carries it, one module path per search:
   `git -C <repo> grep -n -E "<keyword>" origin/<b> -- '<module>/models/*.py'`, then read 20–40 lines around the
   hit with `git show origin/<b>:<file>`. Never a whole file.
3. Absence: a search with no hit on the relevant modules is the proof (`no "deposit" in stock, sale, pos`).
4. Demo promises: check `previous_branch` and `previous_stable` too (`resolve` gives them). A behaviour that differs
   is an orange point.
5. Look for the **edge**: data carried by the order and not the line, an option limited to some product types. The
   edge is what turns into dev.

Never `fetch`, `checkout`, `pull` or edit the repositories. Each proof goes in `.sko.json` → `proofs`
(`{"topic", "branch", "ref"}`), never in the brief text.

## 4. Known traps (always re-check on the target branch)

- Irreversible after the first moves: stock valuation, lot / serial tracking, multi-company, currency, fiscal
  localisation, units of measure, warehouse structure → orange, "decide at the KO1".
- Online: no custom or third-party module; Studio and light code need the Custom plan.
- Hardware and providers (payment terminals, carriers, banks, e-invoicing platforms): support depends on the
  provider and the country; an unnamed provider is a salesperson question.
- Returnable containers, deposits, consignment: rarely native, always check.
- Anything "automatic" between two apps: an automation without code (`studio`), a few lines of Python (`light_code`) or `dev`.
