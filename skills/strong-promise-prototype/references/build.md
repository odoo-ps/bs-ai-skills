# Build — one step, then stop

Read in mode `build`. You work in the repository cloned by odev, on the BA's machine, inside `odev ai` started in plan mode (`--plan`). The code is kept for the project: build it to be reviewed.

## 1. Before coding
1. Read `INDEX.md`, the brief of the step and its record. Nothing else unless the brief names it. In `project` profile the plan must be validated (control C13 blocks otherwise), and a step whose record says `challenge: required` must have its challenge file (`03_plan/challenges/S<n>.md`); if not, say so and let the BA decide.
2. No brief, or a brief covering more than one feature → guardrails §2, go back to `plan`.
3. Check `00_context/OWNERS.md`: the step's module belongs to this BA. A change needed in someone else's module is not made: open a request for its owner (`sp.py request new`).
4. Update the sources and check out the step's branch (`references/git-ship.md` §1). The previous step must be `validated`. Note the commit you start from: it is the `--base` of the controls.
5. Present your plan: files you will create or change, tests you will write, demo records you will add, the expected number of lines against the budget, and a separate list of anything the brief did not ask for. Wait for the BA's go.

## 2. Code
- First step of a new module: run `odev scaffold` from this session on the sub-task holding the brief, so the module skeleton follows odev's template. It builds one task as one module: give it one step, never the whole prototype. Later steps of the same module are plain edits in this session.
- Implement the brief and only the brief. odev's Odoo development rules apply to all code.
- Extend standard models and views by inheritance. No new view type, no custom JavaScript, unless the brief says so and the tech reviewer agreed in `DECISIONS.md`.
- Access rights are real from the start: groups and `ir.model.access.csv` for every new model. If you open them wider than the project will need, record a shortcut.
- Fewer lines is better: before writing a method, check the standard one that already does it; no helper with a single caller; no option without a rule in the brief.
- Settings: if the step needs an Odoo setting that is not in `03_plan/CONFIG.csv`, list it (`sp.py config add`) and propose how to apply it. Package it in `<prefix>_config` (data only) only if the BA accepts; otherwise apply it by hand and tick it (`sp.py config done <id> --db <name>`). Never change a setting silently: the register must show every setting done or to do, per database.
- A question only someone else can answer (a business rule, a technical choice): open a request and go on with what does not depend on it; do not guess.
- Mismatch between the brief and the target version (a field or model renamed or moved): stop and report.
- Labels and messages in English in the code; translations only if the brief asks.

## 3. Tests
- One Python test per acceptance criterion of the brief, in the module's `tests/`, named after the `T-xx` it proves.
- Tests create their own records. They never depend on the demo module.
- A test that only checks the module installs is not a test.

## 4. Proof and record
1. Install the step's module on a **fresh** database and run its tests, with odev's own commands. Show the command and the result lines.
2. Write them in the record as they are (`proof.install`, `proof.tests`), with `user_sees`, `standard_used`, `development`, `deviations`, `shortcuts`.
3. Hand over to the BA: the database to open and the clicks to replay the flow. Wait. Remove what they did not ask for and re-run the proof. Each second pass is an event `rework`.
4. Only when the BA says they replayed it: `ba_check`.

## 5. Demo data
After the BA validated the step:
- add to `<prefix>_demo/data/` only the records the step's scenario moment needs (see `04_demo/DATASET.md`);
- XML or CSV, every record with an external ID, `noupdate="1"`, dates relative to today, no database ID, no real customer record, people by role-like fictitious names;
- declare the files under `'data'` in the demo module's manifest, in dependency order;
- reinstall business modules then the demo module on a fresh database; confirm it loads and the moment can be played.

Loading is a choice: installing `<prefix>_demo` loads the demo, not installing it leaves a clean database. Write the reset commands once in `04_demo/SCENARIO.md`.

## 6. Commit, controls, stop
1. `git status`: only files inside module folders. Anything else → do not stage it, tell the BA.
2. One commit for the step (`references/git-ship.md` §2).
3. Run the controls (`references/records-controls.md` §2) with `--apply`. Blocked → fix inside the step and commit again (amend only if nothing was pushed). A bypass is the BA's decision, never yours (§4 there). Over the line budget → not blocked: ask the BA why and store it in `budget_note`.
4. The script wrote the review card and, for a red step, opened the review request: tell the BA the tech reviewer must read it before it reaches staging, and give the card's link.
5. Close the session with `sp.py close` (`references/workspace.md` §4).
6. Stop. Do not start the next step, even if it looks obvious.
