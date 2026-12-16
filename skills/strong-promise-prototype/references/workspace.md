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
  requirements.txt  .gitignore  README.md
```
`<prefix>` is the short code chosen at setup and written in `INDEX.md`. Modules sit at the repository root.

## 2. Brain layout
```
<CLIENT> - Strong promise/
  INDEX.md
  00_context/   CONTEXT.md  GLOSSARY.md  DECISIONS.md
  01_inputs/    raw inputs, read-only
  02_needs/     NEEDS.md
  03_plan/      PLAN.md  steps/S<n>-<slug>.md
  04_demo/      SCENARIO.md  DATASET.md  files/
  05_tests/     TESTS.md  expected/
  06_log/       PROGRESS-<trigram>.md  FEEDBACK.md
  99_archive/
```
- Fallback when no Drive folder is mounted: the same tree in `clients/<client>/strong-promise-prototype/` of the skills repository (ignored by git), or any local folder the BA names that is **outside** the prototype repository. Say in the context line `brain: local` and remind the BA at closing to sync it to the Drive.
- Markdown and CSV only. A native Google Doc or Sheet cannot be read once mounted: keep it where it is and put its link in `INDEX.md`.
- `01_inputs/` is never edited. What you extract goes to `02_needs/`.
- One file, one owner: a brief per step, a progress file per BA. Never edit another BA's file.
- Stable IDs: `N-xx` need, `S-n` step, `T-xx` test. A brief names the needs it covers, a test the need it proves, a commit its step.

## 3. Mode `setup`
1. Confirm in one message: customer, Odoo.sh project, repository, integration branch, version / edition, module prefix, BAs and their domains (trigrams), tech reviewer, customer-data status (Gate 1).
2. Create the brain. If the folder was duplicated from the Drive template (an `INDEX.md` with unfilled `<…>` placeholders is already there), copy nothing and overwrite nothing: add only what is missing. Otherwise copy `assets/brain-template/` into the brain location. Then rename `06_log/PROGRESS-TRI.md` per BA, fill `INDEX.md` and `00_context/CONTEXT.md`. Remove the `.gitkeep` files only if deletion is allowed; they are harmless.
3. Check the workstation and list what is missing, without installing anything: odev set up with the AI plugin, the worktree of the version (`~/odoo/worktrees/<version>/`), RTK, pre-commit, ruff, the repository cloned by odev.
4. Check the repository's `.gitignore` covers `odoo.conf`, `.claude/`, `*.md` except `README.md`. Propose the lines if not.

## 4. Open and close a session
**Open.** Read `INDEX.md`. Compare its map with the folder (names only). Report files missing or not indexed before any work. Then read only what the map marks for the mode and step.

**Close (every mode, in this order).**
1. Append to `06_log/PROGRESS-<trigram>.md`: date, mode and step, done, proof, decisions, blockers, next.
2. Update the step's status in `03_plan/PLAN.md` (`todo`, `in progress`, `to check`, `validated`, `pushed`).
3. Update `INDEX.md`: state table, map (files added or removed), open questions, `updated:` line.
4. Decisions taken against a redirect, or changing the scope, go to `00_context/DECISIONS.md`.

`INDEX.md` and `PLAN.md` are written only by this routine, never in the middle of a session.

## 5. Reading discipline
- Never list or read the whole brain. `INDEX.md`, then named files.
- Large inputs: read the part the BA points to; summarise once into `NEEDS.md`, then work from `NEEDS.md`.
- Odoo source: search inside the relevant module only (`grep -rln`, then the lines needed) in the worktree of the confirmed version. Never another version's worktree.
