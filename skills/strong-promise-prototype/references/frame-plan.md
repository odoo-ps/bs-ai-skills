# Frame and plan

Read in modes `frame` and `plan`. No code in these modes.

## 1. Frame
1. Read the inputs the BA points to. Screen them: level 1–2 data, or customer content without Gate 1 → stop (common guardrails).
2. Ask for the business context and the rules the BA knows. Do not demand completeness; propose, they correct.
3. Start from the demo. Ask: what must the customer see, in what order, to believe the promise? Write `04_demo/SCENARIO.md` as numbered moments (`M1`, `M2`…), each one screen or action and the message it carries.
4. Write `02_needs/NEEDS.md`, one row per need:
   - in the prototype only if it serves a scenario moment; otherwise out, kept for the project;
   - how: `STD` (standard, possibly configured), `DEV`, `INTG`, `DATA`;
   - for every `DEV`: what standard already does, checked in the code of the confirmed version, and the smallest change on top. Unchecked statement → `[TO VERIFY]`.
5. Open questions go to `INDEX.md`. Never invent a business rule to fill a gap; an assumption is tagged `[ASSUMPTION]`.
6. Close with a clean conclusion. Only the conclusion is written in the brain, not the discussion.

If the project already has an `Items` sheet in its Discovery workbook, take the needs from an export of it instead of re-reading the inputs, and keep its `Ref` as source.

## 2. Plan
1. Slice into steps:
   - `S0` = foundation: the models and fields several domains share. One owner.
   - then one visible feature per step, around 200 lines, each leaving the database installable;
   - order by scenario moment; a step never depends on a later one.
2. Write `03_plan/PLAN.md` and one brief per step from `assets/brain-template/03_plan/steps/S0-template.md`. Rules in numbered points. Each brief states what is out of the step and ends with the stop instruction.
3. Write `05_tests/TESTS.md`: at least one case per in-prototype need, given / when / then. Use the customer's expected documents (`05_tests/expected/`) as expected results when they exist.
4. Describe the demo dataset in `04_demo/DATASET.md`: the fictitious company, partners, products and documents each moment needs. No real customer record.
5. Challenge the plan with `odev analyze`, **from this `odev ai` session**: it reads an Odoo task, so ask the BA to paste the brief(s) into a sub-task of the project's task (one sub-task per domain) and give you its ID. The brain stays the source; the sub-task is a copy. Fold back into the briefs: impacted models and fields, what standard covers, anything it would implement differently. Quote its estimate as odev's output, without endorsing it.
6. Assign owners. A BA who is not the owner of `S0` starts after `S0` is validated.
7. Stop. The tech reviewer validates the plan before any build; write the validation in `DECISIONS.md`.
