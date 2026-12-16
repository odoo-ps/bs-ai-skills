# Build — one step, then stop

Read in mode `build`. You work in the repository cloned by odev, on the BA's machine, inside `odev ai` started in plan mode (`--plan`).

## 1. Before coding
1. Read `INDEX.md` and the brief of the step. Nothing else unless the brief names it.
2. No brief, or a brief covering more than one feature → guardrails §2, go back to `plan`.
3. Update the sources and check out the step's branch (`references/git-ship.md` §1). The previous step must be `validated`.
4. Present your plan: files you will create or change, tests you will write, demo records you will add, and a separate list of anything the brief did not ask for. Wait for the BA's go.

## 2. Code
- First step of a new module: run `odev scaffold` from this session on the sub-task holding the brief, so the module skeleton follows odev's template. It builds one task as one module: give it one step, never the whole prototype. Later steps of the same module are plain edits in this session.
- Implement the brief and only the brief. odev's Odoo development rules apply to all code.
- Extend standard models and views by inheritance. No new view type, no custom JavaScript, unless the brief says so and the tech reviewer agreed in `DECISIONS.md`.
- Mismatch between the brief and the target version (a field or model renamed or moved): stop and report.
- Labels and messages in English in the code; translations only if the brief asks.

## 3. Tests
- One Python test per acceptance criterion of the brief, in the module's `tests/`, named after the `T-xx` it proves.
- Tests create their own records. They never depend on the demo module.
- A test that only checks the module installs is not a test.

## 4. Proof
Install the step's module on a **fresh** database and run its tests, with odev's own commands. Show the command and the result lines. A failure is fixed inside the step; if the fix changes the design, stop and ask.

Then hand over to the BA: the database to open and the clicks to replay the flow. Wait. Remove what they did not ask for, re-run the proof.

## 5. Demo data
After the BA validated the step:
- add to `<prefix>_demo/data/` only the records the step's scenario moment needs (see `04_demo/DATASET.md`);
- XML or CSV, every record with an external ID, `noupdate="1"`, dates relative to today, no database ID, no real customer record, people by role-like fictitious names;
- declare the files under `'data'` in the demo module's manifest, in dependency order;
- reinstall business modules then the demo module on a fresh database; confirm it loads and the moment can be played.

Loading is a choice: installing `<prefix>_demo` loads the demo, not installing it leaves a clean database. Write the reset commands once in `04_demo/SCENARIO.md`.

## 6. Commit and stop
1. `git status`: only files inside module folders. Anything else → do not stage it, tell the BA.
2. One commit for the step (`references/git-ship.md` §2).
3. Close-session routine. Status `validated`.
4. Stop. Do not start the next step, even if it looks obvious.
