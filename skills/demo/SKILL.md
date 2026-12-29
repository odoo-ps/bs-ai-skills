---
name: demo
description:
    "QuickStart configuration, one phase at a time: builds a local test database on the client's Odoo version,
    already configured for the phase and filled with fictitious data shaped on the client (from /sko and /kickoff),
    then writes a PDF in two parts: the scenarios to test, and how everything was set up, to redo it in the client's
    database. Standard first, Studio only with a Custom plan, never code. Use for /demo, 'build phase N', or once
    the phasing of /kickoff is final. Also in French: 'fais la démo', 'monte la démo', 'prépare la base de test',
    'configure la phase 1', 'prépare la config'."
metadata:
    version: "1.5"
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
| `references/decisions.md` | step 1 | decision cards: options, lines of code, recommendation; recording; dev folder |
| `references/customize.md` | step 3, only when the phase needs more than settings | Studio rules, inherited views, development |
| `references/sheet.md` | step 6 | the PDF: test scenarios, then the set-up |
| `assets/sheet.html` | step 6 | the PDF's layout, to fill |
| `scripts/run.py` | steps 0–6 | `build`, `script` (with `scripts/seed.py` helpers), `install`, `serve`, `stop`, `dump`, `restore`, `pdf` |

## Steps

0. **Phase 2 and later: get the database back** with `run.py restore <client folder>`: the latest dump, or a rebuild
   that replays `.demo/phase*.py` when no dump is usable. Never start a later phase from an empty database.
1. **Let the consultant decide** (`references/decisions.md`): one decision card per point that is not plain
   standard, with every option in the order standard → Studio → development, each with its effort, lines of code,
   plan and upkeep, and a recommendation; plain choices as yes/no questions. Start step 2 meanwhile; build step 3
   from the answers (recorded in `.demo/decisions.json`).
2. **Build once, for the whole project** (phase 1 only): every app of every phase in `.phasing.json`, the
   localisation and the language, so each app is set up right the first time: `run.py build qs_<slug> <version>
   <modules> --folder <client folder>` (notes the project in `.demo/project.json`), **in the background**: write
   the phase script meanwhile. Later phases reuse this database and never rebuild it. **Never wait for the build
   with `pgrep`, `sleep` or a loop** (a `pgrep -f` pattern matches its own command and waits until its timeout:
   8 minutes lost once): `run.py script` and `install` wait for the build by themselves.
3. **Configure and fill** in one phase script, saved as `<client folder>/.demo/phase<N>.py` (`references/data.md`, `references/customize.md`), run with
   `run.py script`. Phase 1 lays the foundation of the whole project (company, people, the full range, partners,
   irreversible settings) and weeks of history; later phases only add their set-up and data. Use the `seed.py`
   helpers; before any raw `create`, read the model's fields for this version once (`run.py fields <db>
   <version> <model>…`, seconds) instead of guessing them. Fix and rerun until `COMMITTED`.
4. **Check** in the database, with a short script, what the scenarios will show (lots, traceability, states).
5. **Hand over clean**: if the build needed several tries, `run.py build --force` once so numbers start at 1;
   `run.py serve` (first free port from 8069: another session may hold 8069; give the port it prints);
   `run.py dump <db> <client folder>/<db>_phase<N>.zip`.
6. **Write the PDF** (`references/sheet.md`), `run.py pdf`. Nothing opens while you fix it: once it is final,
   `run.py pdf <html> --open`, then open the database once (`run.py serve <db> --open`, or the URL it printed).
7. **Report** in 3 lines: database and logins, what the phase covers, what is still to confirm.

## Rules

- **Standard, then Studio, then development**, and the consultant chooses (step 1). Studio only with the Custom
  plan (`.sko.json`). A small development chosen by the consultant (a computed field) is built in the demo and
  documented in `<client folder>/developpements/`; a bigger one is described, never built. Nothing reaches the
  client's database without their written approval.
- **Never change a base view**: Studio-like changes are inherited views and `x_studio_` fields.
- **Think of the next phases**: settings that cannot be changed later (chart of accounts, lots, units, valuation)
  are set right now; nothing done here should have to be undone later.
- **Fictitious data only**, shaped on the client: never their real records.
- **Local databases `qs_` only**; nothing is ever written to a client database. The database lives in the
  session: the dump in the client folder is what keeps it.
- **Language** of the database and the PDF: English by default; French when what the consultant gives is in French (`.sko.json` language, phasing, notes) or when they ask for it.

## Changelog

- 1.5 — faster: `script` and `install` wait for a background build by themselves (`run.py wait`), a dead
  build is reported at once; `run.py fields` lists a model's fields for the version; `seed.product` handles
  20.0+ tracking (no 'none').
- 1.4 — the same PDF or database page never opens twice in 10 minutes; this file restored after it was emptied by
  mistake in 1.3's merge.
- 1.3 — `run.py pdf` adds a copy button to the HTML sheet, which keeps its look once pasted in Odoo; `--open` opens
  that page.
- 1.2 — nothing opens before the end (`--open` on `pdf` and `serve`); `serve` takes the first free port
  from 8069 (another session may hold it); French trigger phrases.
- 1.1 — decision cards before building (standard → Studio → development, effort, lines of code, plan, upkeep);
  the build follows the answers, recorded in `.demo/decisions.json`; small developments built in the demo and
  documented in `developpements/`.
- 1.0 — first version: one database for the whole project, built once with every app; each phase configures and
  fills it, checks it, dumps it and documents it; helpers in `seed.py` carry the pitfalls met on saas-19.x and stop
  with Odoo's reason instead of leaving a document half done.
