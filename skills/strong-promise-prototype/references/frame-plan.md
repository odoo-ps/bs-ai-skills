# Frame and plan

Read in modes `frame` and `plan`. No code in these modes.

## 1. Frame
1. Read the inputs the BA points to. Screen them: level 1–2 data, or customer content without Gate 1 → stop (common guardrails).
2. Ask for the business context and the rules the BA knows. Do not demand completeness; propose, they correct.
3. Start from the demo. Ask: what must the customer see, in what order, to believe the promise? Write `04_demo/SCENARIO.md` as numbered moments (`M1`, `M2`…), each one screen or action and the message it carries.
4. Write `02_needs/NEEDS.md`, one row per need:
   - in the prototype only if it serves a scenario moment; otherwise out, kept for the project;
   - how: `STD` (standard, possibly configured), `DEV`, `INTG`, `DATA` — the same types and the same wording as the `Items` sheet of the Discovery workbook, so rows move from one to the other without rewriting;
   - for every `DEV`: what standard already does, checked in the code of the confirmed version, and the smallest change on top. Unchecked statement → `[TO VERIFY]`.
5. Open questions go to `INDEX.md`. Never invent a business rule to fill a gap; an assumption is tagged `[ASSUMPTION]`.
6. Close with a clean conclusion. Only the conclusion is written in the brain, not the discussion.

If the project already has an `Items` sheet in its Discovery workbook, take the needs from an export of it instead of re-reading the inputs, and keep its `Ref` as source.

## 2. Plan
1. Slice into steps:
   - `S0` = foundation: the models and fields several domains share. One owner.
   - then one visible feature per step, around 200 lines, each leaving the database installable;
   - order by scenario moment; a step never depends on a later one.
2. Write `03_plan/PLAN.md` and one brief per step from `assets/brain-template/03_plan/steps/S0-template.md`. Rules in numbered points. Each brief states its kind, its line budget (default 200: Python, XML views and JS added; tests and data excluded), what is out of the step, and ends with the stop instruction.
3. Create the step's record at once (`sp.py record new`, `references/records-controls.md` §1), with its `--kind` and its `--moments`. The kind decides where a challenge agent will run: tell the BA which steps get one and which do not, and let them change it now, not during the build.
4. List the Odoo settings the steps rely on (`sp.py config add`): what, where in Odoo, and how it is applied.
   - `module`: packaged as data in `<prefix>_config` (records such as teams, stages, templates). Propose it; do it only if the BA accepts.
   - `manual`: done by hand on each database, and ticked with `sp.py config done <id> --db <name>`.
   - General settings (the options of a Settings page) are not always safe to package: list them as `manual` unless the tech reviewer agreed on a method in `DECISIONS.md`.
5. Write `05_tests/TESTS.md`: at least one case per in-prototype need, given / when / then. Use the customer's expected documents (`05_tests/expected/`) as expected results when they exist.
6. Describe the demo dataset in `04_demo/DATASET.md`: the fictitious company, partners, products and documents each moment needs. No real customer record.
7. Second opinion from odev (optional). `odev analyze` is a separate tool that reads an Odoo task, not the brain, and needs the BA's odoo.com session: you cannot run it alone. If the BA wants it, print the text to paste with `sp.py subtask <brain> [S<n>]`, explain in one sentence what the tool will return (impacted models and fields, what standard covers, an estimate), and fold its findings into the briefs. Quote its estimate as odev's output. If it is skipped, say so; the plan can still be validated.
8. Assign owners, and write them per module in `00_context/OWNERS.md`. A BA who is not the owner of `S0` starts after `S0` is validated. A change to a shared model goes through its owner, by a request.
9. Send the plan to the tech reviewer: `sp.py plan-card <brain> --by <lead>` writes `06_log/reviews/PLAN.md` (one page, closed questions) and opens a validation request. Tell the BA to send the reviewer that page.
10. Stop. The build is blocked (control C13) until the reviewer's answer is recorded: `sp.py plan-validated <brain> --by <reviewer> --verdict validated|changes|rework --analysis done|skipped`. The BA lead writes the decision in `DECISIONS.md`. On `changes` or `rework`, update the briefs and the records, then send the card again.
