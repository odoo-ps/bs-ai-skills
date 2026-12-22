# Workspace — repository, brain, index

Read in mode `setup` and whenever you write in the brain.

## 1. Three homes
| Home | Holds | Never holds |
| --- | --- | --- |
| Git repository (GitHub → Odoo.sh), cloned by odev | Business modules, the demo module, their tests, `requirements.txt`, `.gitignore`, a 3-line `README.md` | Any other Markdown, inputs, specs, logs, `odoo.conf` |
| Brain: the project's Drive folder, mounted in the session | Context, inputs, needs, plan and step briefs, demo scenario, tests, log | Code, generic knowledge, another customer's content |
| BA machine only | Databases, filestore, `odoo.conf`, agent sessions | — |

### Repository layout
```
<repo>/
  <prefix>_base/        shared models and fields (step S0)
  <prefix>_<domain>/    one small module per domain, with tests/
  <prefix>_demo/        data only; depends on the business modules;
                        files declared under 'data', not 'demo'
  <prefix>_config/      settings as data, only if the BA accepts (CONFIG.csv)
  requirements.txt  .gitignore  README.md
```
`<prefix>` is the short code chosen at setup and written in `INDEX.md`. Modules sit at the repository root.

## 2. Brain layout
```
<CLIENT> - Strong promise/
  INDEX.md
  00_context/   CONTEXT.md  GLOSSARY.md  DECISIONS.md  OWNERS.md  project.json
  01_inputs/    raw inputs, read-only
  02_needs/     NEEDS.md
  03_plan/      PLAN.md  CONFIG.csv  steps/S<n>-<slug>.md  challenges/
  04_demo/      SCENARIO.md  DATASET.md  files/
  05_tests/     TESTS.md  expected/
  06_log/       PROGRESS-<trigram>.md  FEEDBACK.md  tokens.csv  events.csv  activity.csv  requests.csv  metrics.csv
                records/S<n>.json  reviews/S<n>.md
  07_handover/  HANDOVER.md  BOOKLET.md  UAT.md  CHANGE.md
  08_requests/  <TRI>.md: what is waiting for each person (generated)
  DASHBOARD.html   generated
  99_archive/
```
- Fallback when no Drive folder is mounted: the same tree in `clients/<client>/strong-promise-prototype/` of the skills repository (ignored by git), or any local folder the BA names that is **outside** the prototype repository. Say in the context line `brain: local` and remind the BA at closing to sync it to the Drive.
- Markdown and CSV, plus the JSON records and the generated `DASHBOARD.html`. A native Google Doc or Sheet cannot be read once mounted: keep it where it is and put its link in `INDEX.md`.
- `01_inputs/` is never edited. What you extract goes to `02_needs/`.
- One file, one owner: a brief per step, a record per step, a progress file per BA. Never edit another BA's file.
- Several contributors: `00_context/OWNERS.md` says who owns each module and each brain file. Anyone who needs something from someone else (another BA, sales, the tech reviewer) opens a request (`sp.py request new`): it appears on that person's sheet in `08_requests/`, in `where` and on the dashboard until it is answered.
- The CSV files, the records and `project.json` are written through `scripts/sp.py` only, one command at a time, so two BAs do not overwrite each other. Every state change is logged with its date, time and author in `06_log/activity.csv`.
- Dates carry the time everywhere (`YYYY-MM-DD HH:MM`): decisions, progress entries, feedback.
- Stable IDs: `N-xx` need, `S-n` step, `T-xx` test. A brief names the needs it covers, a test the need it proves, a commit its step.

## 3. Mode `setup`
1. Confirm in one message: customer, Odoo.sh project, repository path, integration branch, version / edition, module prefix, BAs and their domains (trigrams), BA lead, tech reviewer, customer-data status (Gate 1), and the profile (`project` by default, `demo` for a quick demo only — `SKILL.md` §1).
2. One command creates or completes the brain and writes `00_context/project.json`: `sp.py setup <brain> --client … --profile … --prefix … --odoo … --bas … --lead … --reviewer … --repo …`. It copies only the template files that are missing and never overwrites: a folder duplicated from the Drive template is safe. Then fill `00_context/CONTEXT.md` and the Project block of `INDEX.md`.
3. Check the workstation and list what is missing, without installing anything: odev set up with the AI plugin, the worktree of the version (`~/odoo/worktrees/<version>/`), RTK, pre-commit, ruff, the repository cloned by odev.
4. Check the repository's `.gitignore` covers `odoo.conf`, `.claude/`, `*.md` except `README.md`. Propose the lines if not.

## 4. Open and close a session
**Open.** Note the time: it is the `--since` of the close. Run `sp.py where <brain>` and show it: the position, the requests waiting for this BA, the next action. Read `INDEX.md`, then only what its map marks for the mode and step. Report any file missing or not indexed before working.

**Close (every mode).** One command does the log, the tokens, the dashboard and the list of changed files:
```bash
sp.py close <brain> --ba <TRI> --mode <mode> --step S<n> --since "<session start>" --jsonl <session log> --done "…" --decisions "…" --blockers "…" --next "…"
```
Without a readable session log, give `--input --output --cache-read --cache-write` from the figures the BA reads out, or neither and report the session as unlogged. Then:
1. Update the step's line in `03_plan/PLAN.md` and the state table, map and open questions of `INDEX.md` (with date and time).
2. Decisions taken against a redirect, or changing the scope, go to `00_context/DECISIONS.md` with date and time.
3. In your closing block, list every brain file changed, one line each: the link printed by the script, then what changed.

`INDEX.md` and `PLAN.md` are written only at closing, never in the middle of a session.

## 5. Reading discipline
- Never list or read the whole brain. `INDEX.md`, then named files.
- Large inputs: read the part the BA points to; summarise once into `NEEDS.md`, then work from `NEEDS.md`.
- Odoo source: search inside the relevant module only (`grep -rln`, then the lines needed) in the worktree of the confirmed version. Never another version's worktree.
