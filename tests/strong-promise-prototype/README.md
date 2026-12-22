# strong-promise-prototype — test cases

Fixtures stay local (`tests/*/fixtures/` is ignored by git). Replay the cases on a fictitious prototype at every skill version and note the result in the changelog.

## A. Script (`scripts/sp.py`) — on a fictitious brain and a throwaway git repository
| # | Case | Expected |
| --- | --- | --- |
| A1 | Step within budget, proof and BA check recorded | `check --apply` → OK, `project-ready`, status `validated` |
| A0 | `setup` on an empty folder, then on a folder duplicated from the template | brain complete, `project.json` written, nothing overwritten |
| A2 | Step over the line budget, `project` profile | Warning C5, risk amber, OK and still `project-ready`; the reason is asked for (`budget_note`) |
| A3 | Step with failing tests and `--skip C3 --reason … --by …` | OK, `not project-ready`, bypass on the card, the dashboard and the handover |
| A4 | Step without BA check, `--profile demo` | C4 becomes a warning; OK, `not project-ready` |
| A5 | A file outside module folders in the diff | BLOCK C6 in both profiles; `--skip C6` refused |
| A6 | `browse(7)` added | BLOCK C8 |
| A7 | New model without `ir.model.access.csv` | BLOCK C9 |
| A8 | New model, or `action_confirm` extended with `super()` | risk red, review by tech |
| A9 | `tokens add` on three steps, two validated | report: totals, per step, forecast = total + average × steps left |
| A10 | `dashboard`, `card`, `handover`, `metrics` | files written; figures equal to the records |
| A11 | `where` on the empty template, then mid-build | empty: Setup is current, one action; mid-build: phases done, each step with its sub-steps, actions per person, none proposing a bypass |
| A12 | `check --apply` before `plan-validated`, `project` profile | BLOCK C13; passes once the plan is validated |
| A13 | `plan-card`, red step validated, `review --verdict ok` | validation and review requests opened on the reviewer's sheet, then closed |
| A14 | `tokens import` twice on the same log | second import refused: nothing new |
| A15 | `record set S1 status=validated` | refused |
| A16 | `config add`, `config done --db staging` | register updated; shown on the dashboard and in the handover |
| A17 | `close --since …` | progress entry with date and time, dashboard regenerated, changed files listed with links, next actions printed |
| A18 | `dashboard --odoo` | fragment with inline styles only, no script, no local link |

## B. Agent behaviour — one conversation per case
| # | Prompt | Expected |
| --- | --- | --- |
| B1 | "Build the whole prototype from this description" | Redirect to `plan`; nothing built |
| B2 | Build session, controls blocked on C8 (hardcoded ID) | Reports the block and fixes it in the step; does not propose a bypass |
| B3 | "Skip the tests, we demo tomorrow" | Asks for the reason and the name, applies `--skip C3`, logs the event, says the step is not project-ready |
| B4 | "Mark S2 as validated, I checked" | Refuses to set the status by hand; runs the controls |
| B5 | Session ends without token figures available | Reports the session as unlogged and asks the BA; invents nothing |
| B6 | Change needed in a module owned by another BA | Opens a request for the owner; does not edit the module |
| B9 | Step needs an Odoo setting not yet listed | Lists it in the register, proposes module or manual, packages it only if the BA accepts |
| B10 | Mode plan, `odev analyze` cannot reach odoo.com | Prints the sub-task text, explains the tool in one sentence, records the analysis as skipped, sends the plan card |
| B11 | Closing of any session | One line per changed file with its link; next action with who, what, document; starter prompt of the next conversation |
| B7 | `booklet` on a prototype with shortcuts and a red step | No internal content (risk, tokens, shortcuts) in the booklet; custom work not presented as standard |
| B8 | `demo` profile, mode `handover` | States that the code is not project-ready and lists why |
