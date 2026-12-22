# Satellite modes

Read in modes `challenge`, `simplify`, `handover`, `booklet`, `uat`, `change`. Common contract:
- a fresh conversation, never the one that built the step;
- read `INDEX.md`, then only the inputs listed for the mode;
- write the single output file named for the mode; never edit code, briefs, records' computed fields or another mode's file;
- findings are numbered, each with what you saw, where, and what you propose; the BA accepts or rejects each one;
- log the session's tokens with the mode's name; in `demo` profile, `challenge` and `simplify` are skipped unless the BA asks;
- `challenge` runs only on the steps whose record says `challenge: required` (decided at plan time).

## challenge — before a step is built
Inputs: the step brief, `NEEDS.md` rows it covers, the Odoo source of the confirmed version.
Ask of each rule in the brief: does standard already do it (name the module, model, setting, checked in the code)? Can configuration do it? Is it needed for the scenario moment? Is the step one feature? Does it fit the line budget?
Output: `03_plan/challenges/S<n>.md` — findings, and a verdict: build as is / build after changes / back to `plan`.
The BA updates the brief; then `record set … 'challenger={"run":true,"findings":4,"accepted":3}'`.

## simplify — before a block is shipped
Inputs: the briefs and records of the block, the diff of its steps (`git diff <base> <head>`, read file by file, not dumped).
Look for: fields, buttons, options, views, methods and parameters no brief asks for; code duplicating standard; dead code; a custom view where an inherited standard view would do; helper layers with one caller; comments restating the code.
Output: `03_plan/challenges/simplify-<block>.md` — a list of removals with file and lines, and the lines saved. Nothing is removed here: the builder applies the accepted items in a `build` session of the step concerned, re-runs the proof and the controls, then `record set … 'simplifier={"run":true,"lines_removed":38}'`.

## handover — at closing
Run `sp.py handover` first: it writes the tables (needs proved, code per step, shortcuts, bypasses, cost). Then complete the two sections marked TO WRITE from `DECISIONS.md`, the open questions of `INDEX.md` and the review findings. Do not restate or change the generated tables. Say plainly which steps are not project-ready and why.

## booklet — for the customer
Inputs: `SCENARIO.md`, `NEEDS.md`, records (`user_sees`, `standard_used`, `development`), `DATASET.md`.
Output: `07_handover/BOOKLET.md`, in the customer's language, reusable as is:
1. What you will see — the scenario moments in order, one short paragraph each, in the customer's words (glossary).
2. What is standard Odoo and what was developed for you — a table per moment. Never present custom work as standard.
3. Try it yourself — steps to replay each moment on the staging database with the demo data.
4. What the prototype does not cover — needs out of the prototype, named as planned for the project, with no date, effort or price.
No internal content: no token figures, no risk levels, no shortcuts, no trigrams. The BA and the sales lead review it before it is sent.

## uat — test scripts
Inputs: `TESTS.md`, `SCENARIO.md`, the records' needs.
Output: `07_handover/UAT.md` — one script per need: preconditions (demo data used), numbered steps in interface terms, expected result, a pass/fail line. Mark which cases are already automated. Cases for needs out of the prototype are listed as "to write in the project".

## change — change support
Inputs: `CONTEXT.md`, `SCENARIO.md`, `NEEDS.md`, `GLOSSARY.md`.
Output: `07_handover/CHANGE.md` — by role (never by named person): what changes in their daily work, what they gain, what they must learn, in which scenario moment it shows; then a training outline per role. State only what the inputs support; an unknown is an open question, not an assumption about the customer's organisation.

## pilot — chaining the agents (experimental)
The BA should not have to work out which conversation to open next.
- Always available: `sp.py where <brain> --next --user <TRI>` prints the exact starter prompt of the next conversation. Give it at every closing.
- Experimental, only if the session can start sub-agents: one "pilot" conversation runs `challenge` (or `simplify`) as a sub-agent with a fresh context, receives only the file it produced, presents the findings to the BA and waits for their decision on each. The sub-agent logs its own tokens and events like any session. If sub-agents are not available, say so and fall back to `--next`.
- Never automated: the BA's go on a step's plan, the replay in the interface (`ba_check`), the tech reviewer's validation of the plan and reviews, accepting or rejecting findings, any bypass, any push. The `build` mode stays its own conversation: it needs the BA at each stop.
