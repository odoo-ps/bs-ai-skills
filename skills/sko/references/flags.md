# Flags: what deserves the consultant's attention, and how to check it in the code

The brief lists only what can go wrong. A need that is plain standard (quotes, invoices, basic stock) is not
checked and is not written down, beyond a single green line per group of apps.

## 1. The three flags

| Flag | Meaning | Typical signs |
|---|---|---|
| 🔴 `red` — can tip into dev | Odoo does not do it; a workaround exists but the client's wording ("automatic", "always", "per …") goes beyond it | Feature absent from the code; automation across apps; custom document layout; a connector nobody named |
| 🟠 `orange` — borderline / to frame | Standard or configuration, but only under a condition the client may not meet, or a choice that is hard to undo | Works only if X; irreversible setting; demo shown on another version; heavy unknown in hours; Studio needed without a Custom plan |
| 🟢 `green` — standard | Nothing to dig | Grouped in one line ("Sales · Purchase — standard, nothing to dig") |

Flag every **demo promise** that is not plain standard: the salesperson must confirm it before the client hears
otherwise from the consultant (it goes in the salesperson questions in run 1).

**Under-sold scope**: a flow the client describes needs an app that was not sold (e.g. "we invoice at the
counter" without Point of Sale, "monthly box" without Subscriptions, field work without Field Service). It is a
red block titled `Not sold — <app>` and always a salesperson question: was it left out on purpose, sold later, or
missed? It weighs on the colour (`estimate.md`), and the pack note says it would need more hours if added,
without a figure.

## 2. What to look for in the qualification

Scan section 3 (needs, demo) and section 4 (priorities) first; that is where the risk is. Compare section 2
(how they work today) and section 3 with the sold scope: every flow needs its app. For each need ask:
- Does it cross two apps, or combine two features (e.g. lots + POS, rental + several warehouses)? Two standard
  features may not work together → follow the flow in the code.
- Does the wording ask for more than the standard ("automatically", "real time", "per customer", "always")?
- Is it in the `Watch for` list of the app file (`apps/<app>.md`)?
- Is it legal (excise, e-invoicing, certified POS)? The code proves the module exists, never the rule: the rule is
  a `Check:` point for the client or their accountant. Country rules: `legal.md`.
- Does it need Studio while the licence is not Custom (Online)? → orange, the client pays a different plan.

## 3. Checking in the code (read-only, targeted)

Check only flagged candidates. Stop as soon as the proof is found: 1–3 searches per point.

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
- Online: no third-party module, no Python; Studio = Custom plan.
- Hardware and providers (payment terminals, carriers, banks, e-invoicing platforms): support depends on the
  provider and the country; an unnamed provider is a salesperson question.
- Returnable containers, deposits, consignment: rarely native, always check.
- Anything "automatic" between two apps: usually an automation rule (Studio) or dev.
