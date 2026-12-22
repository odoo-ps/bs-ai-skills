---
name: demo
description:
    "QuickStart configuration, one phase at a time: builds a local test database on the client's Odoo version,
    already configured for the phase and filled with fictitious data shaped on the client (from /sko and /kickoff),
    then writes a PDF in two parts: the scenarios to test, and how everything was set up, to redo it in the client's
    database. Standard first, Studio only with a Custom plan, never code. Use for /demo, 'build phase N', or once
    the phasing of /kickoff is final."
metadata:
    version: "1.0"
---

# /demo — a ready test database per phase

The consultant does nothing in the test database: everything is set up and alive when it is handed over. They test
with the PDF, then redo the set-up in the client's real database, guided by the second part of the same PDF.

## Inputs

The client folder: `.phasing.json` (the phase's apps and content), `.ko1.json` (decisions, tricky points),
`.sko.json` (facts: version, licence, language), and `.demo/` once phase 1 is built: `project.json` (database,
version, apps), `phase<N>.py` (each phase's script) and the dumps `<db>_phase<N>.zip`. No phasing yet → say so and
stop: run `/kickoff` first. One conversation per phase is the normal way: each one starts from the last dump.

## Resources: load each one only at its step

| File | Load when | What it gives |
|---|---|---|
| `references/build.md` | steps 2–5 | odev commands, the client's version, modules, pitfalls met, server, dump |
| `references/data.md` | step 3 | fictitious data shaped on the client, what a phase needs to feel alive |
| `references/customize.md` | step 3, only when the phase needs more than settings | Studio rules, inherited views, development |
| `references/sheet.md` | step 6 | the PDF: test scenarios, then the set-up |
| `assets/sheet.html` | step 6 | the PDF's layout, to fill |
| `scripts/run.py` | steps 0–6 | `build`, `script` (with `scripts/seed.py` helpers), `install`, `serve`, `stop`, `dump`, `restore`, `pdf` |

## Steps

0. **Phase 2 and later: get the database back** with `run.py restore <client folder>`: the latest dump, or a rebuild
   that replays `.demo/phase*.py` when no dump is usable. Never start a later phase from an empty database.
1. **Ask what a wow needs, no more.** The real choices the KO1 left open, usually 3 to 8, grouped and answerable
   by yes/no in everyday words ("I record the brew in two steps: yes?"). Start step 2 meanwhile.
2. **Build once, for the whole project** (phase 1 only): every app of every phase in `.phasing.json`, the
   localisation and the language, so each app is set up right the first time: `run.py build qs_<slug> <version>
   <modules> --folder <client folder>` (notes the project in `.demo/project.json`). Later phases reuse this
   database and never rebuild it.
3. **Configure and fill** in one phase script, saved as `<client folder>/.demo/phase<N>.py` (`references/data.md`, `references/customize.md`), run with
   `run.py script`. Phase 1 lays the foundation of the whole project (company, people, the full range, partners,
   irreversible settings) and weeks of history; later phases only add their set-up and data. Fix and rerun until
   `COMMITTED`.
4. **Check** in the database, with a short script, what the scenarios will show (lots, traceability, states).
5. **Hand over clean**: if the build needed several tries, `run.py build --force` once so numbers start at 1;
   `run.py serve`; `run.py dump <db> <client folder>/<db>_phase<N>.zip`.
6. **Write the PDF** (`references/sheet.md`), `run.py pdf`. It opens by itself; so does the database in the browser.
7. **Report** in 3 lines: database and logins, what the phase covers, what is still to confirm.

## Rules

- **Standard first.** Studio only if the client has the Custom plan (`.sko.json`); otherwise say it and stay
  standard. Never a Python line: a development is explained (need, why standard and Studio fall short,
  implications, what the client must approve), never built.
- **Never change a base view**: Studio-like changes are inherited views and `x_studio_` fields.
- **Think of the next phases**: settings that cannot be changed later (chart of accounts, lots, units, valuation)
  are set right now; nothing done here should have to be undone later.
- **Fictitious data only**, shaped on the client: never their real records.
- **Local databases `qs_` only**; nothing is ever written to a client database. The database lives in the
  session: the dump in the client folder is what keeps it.
- **Language**: the client's for the database and the PDF; English by default.

## Changelog

- 1.0 — first version: one database for the whole project, built once with every app; each phase configures and
  fills it, checks it, dumps it and documents it; helpers in `seed.py` carry the pitfalls met on saas-19.x and stop
  with Odoo's reason instead of leaving a document half done.
