# Records, controls, requests, tokens, dashboard

Read before the first record, control, request, token log, card or dashboard. `<sp>` = `python3 <skill>/scripts/sp.py` (standard library only). `<brain>` = the brain folder. Run `<sp> <command> -h` for the exact options; never guess one. Every line the script writes carries the date **and the time**.

Prefer the composed commands: fewer calls means less context re-read, which is where most tokens go.

| Moment | One command |
| --- | --- |
| Start of a prototype | `<sp> setup <brain> --client … --profile project --prefix … --odoo "20.0 Enterprise, Odoo.sh" --bas TDB,CLA --lead TDB --reviewer NFL --repo <repo>` |
| Start of a session | `<sp> where <brain>` |
| End of a session | `<sp> close <brain> --ba TDB --mode build --step S2 --since "<session start>" --jsonl <session log> --done "…" --next "…"` |

## 1. The step record
One JSON file per step, `06_log/records/S<n>.json`: the single source for the dashboard, the review card, the handover and the metrics. Created in mode `plan`, filled in mode `build`.

```bash
<sp> record new <brain> S2 --title "Quote template from sector" --owner CLA --module cyclo_sale --kind views --needs N-03 --tests T-04 --moments M2 --budget 200
<sp> record set <brain> S2 'user_sees=Quote template preselected from the customer sector' 'standard_used+=Quotation templates' --by CLA
```
- `--kind`: `model` (new model or field on a shared model), `logic` (business rule, method extended), `views`, `data`, `config`. It decides the challenge: `required` for `model` and `logic`, `skip` for the others. Override with `--challenge required|skip` when the BA decides otherwise.
- `key=value` takes dotted keys and JSON values; `key+=value` appends to a list.

| You fill (from the brief and from what happened) | The script computes — never edit |
| --- | --- |
| `user_sees`, `standard_used`, `development` | `lines`, `code_lines`, `files` (from git) |
| `proof.install` = `{"command","ok"}`, `proof.tests` = `{"command","passed","failed"}` | `controls`, `risk`, `risk_flags` |
| `ba_check` = `{"done":true,"by":"TDB"}` — only after the BA said they replayed the flow | `review.required_by`, `project_ready` |
| `deviations`, `decisions`, `budget_note`, `shortcuts` = `{"what","redo_in_project"}` | `status` = `validated` (refused by `record set`), `commit`, `branch` |
| `challenger`, `simplifier`, `status=pushed` after a push | `bypass` (through `--skip`), `review` (through `<sp> review`) |

Write what is true. `proof` holds the command you really ran and its real result. A shortcut (anything the project must redo) is recorded when it is taken.

## 2. The controls
```bash
<sp> check <brain> S2 --base <commit before the step> [--head <commit of the step>] --by CLA            # report only
<sp> check <brain> S2 --base <commit before the step> --apply --by CLA                                 # validates if nothing blocks
```
The repository comes from `project.json` (`--repo` overrides). Exit code 1 = blocked. Show the output as it is.

| ID | Control | `project` | `demo` |
| --- | --- | --- | --- |
| C1 | Record complete (needs, what the user sees, standard used) | blocks | warns |
| C2 | Install proof on a fresh database | blocks | blocks |
| C3 | Tests passed, at least one per test case of the brief | blocks | warns |
| C4 | BA replayed the flow in the interface | blocks | warns |
| C5 | Line budget (Python + XML views + JS added; tests and data excluded) | warns | warns |
| C6 | Changed files are inside module folders only | blocks, no bypass | blocks, no bypass |
| C7 | No JavaScript or static assets without a decision in the record | blocks | warns |
| C8 | No hardcoded database ID | blocks | warns |
| C9 | A new model comes with access rights | blocks | warns |
| C10 | The demo and config modules hold data only | blocks | warns |
| C11 | Changed modules belong to the step owner (`OWNERS.md`) | warns | warns |
| C12 | Tokens logged for the step | warns | warns |
| C13 | Plan validated by the tech reviewer | blocks | not required |

A blocked control is fixed in the step. The line budget is a signal: over budget, the step turns amber; ask the BA why in one line and store it in `budget_note`.

On `--apply` the script also writes the review card and, for a red step, opens a review request for the tech reviewer. You do not write either by hand.

## 3. Risk and review
- **red** — new model, access rights, a standard method extended, a stored computed field, JavaScript, `sudo()` or raw SQL → the tech reviewer reads the step;
- **amber** — line budget exceeded, deviation from the brief, a control bypassed → the BA reads it and says why;
- **green** — views, data, simple fields → the BA's check is enough.

The reviewer answers on the card, or tells the BA, who records it:
```bash
<sp> review <brain> S0 --by NFL --verdict ok                     # closes the request
<sp> review <brain> S0 --by NFL --verdict changes --finding "…"  # one --finding per finding; opens a request for the step owner
```

## 4. Bypass
The BA may decide to pass a control, typically for a quick demo. You apply it, you do not suggest it.
```bash
<sp> check <brain> S2 --base <ref> --skip C3 --reason "tests written after tomorrow's demo" --by CLA --apply
```
- A reason and a name are mandatory. The bypass shows on the card, the dashboard and the handover, and makes the step `not project-ready`.
- Never bypassable: **C6**, and the two stops no script can check for you: real customer data, and a push to staging or production.
- More than two bypasses in `project` profile: stop and tell the BA the profile is in practice `demo`; the BA lead decides.
- Log it: `<sp> event add <brain> --type bypass --step S2 --detail "C3 tests" --ba CLA`.

## 5. Requests — when you need someone
Whenever the work waits for a person (a review, the validation of the plan, a question to another BA or to sales, a decision), open a request. It stays visible until it is answered: on the person's sheet `08_requests/<TRI>.md`, in `where`, and at the top of the dashboard.
```bash
<sp> request new <brain> --to TDB --from CLA --type question --step S2 --subject "Can a lead change sector after creation?" [--doc 03_plan/steps/S2-….md]
<sp> request list <brain> [--to NFL]
<sp> request close <brain> R-003 --by TDB --answer "Yes, by the sales manager only"
```
- Types: `review`, `validation`, `question`, `decision`. Review and validation requests are opened and closed by `check`, `plan-card`, `review` and `plan-validated`.
- At session start, list the requests addressed to this BA and deal with them first.
- Never edit someone else's file to get unblocked, and never answer a request on someone's behalf.

## 6. Tokens and cost
```bash
<sp> tokens import <brain> S2 --mode build --jsonl <session log> --ba CLA     # imports only what is new since the last import of that file
<sp> tokens add <brain> S2 --mode build --input 150000 --output 90000 --cache-read 700000 --cache-write 40000 --model claude-opus-5-6 --ba CLA
<sp> tokens report <brain>
```
- An import remembers where it stopped in each log, so a conversation that covers several modes is never counted twice. Use one conversation per mode anyway.
- If you cannot read the session log, ask the BA for the session's figures. Never invent or estimate one: an unlogged session is reported as unlogged.
- Framing and planning sessions are logged against the step `S-`.
- The report separates output, input, cache write and cache read, and converts to money with the rates of `assets/rates.json` (a brain can override them in `00_context/RATES.json`). Most tokens are cache read — the context re-read at each call — billed at a fraction of the input price: quote the money, not the raw token count.
- The forecast at completion is arithmetic on measurements, not a commitment; say so when you quote it.
- What keeps the cost down: fewer, composed commands; `INDEX.md` first and named files only; one conversation per mode and per step; briefs in numbered points; satellite modes in fresh conversations.

## 7. Events
`redirect` (a guardrail redirected the BA), `stop`, `rework` (a step redone after the BA's check or a review), `bypass`, `finding`.
```bash
<sp> event add <brain> --type redirect --step S2 --detail "custom widget asked, standard view kept" --ba CLA
```
No customer content in the detail: these lines feed the skill's improvement.

## 8. Where we are, changed files, dashboard
```bash
<sp> where <brain>                 # phases, every step with its sub-steps, who does what next, links
<sp> where <brain> --line          # one line for the context line
<sp> where <brain> --next --user CLA   # the exact starter prompt of the next conversation for that person
<sp> changed <brain> --since "2026-12-22 09:30"   # brain files changed, one line each, with a link
<sp> dashboard <brain>             # DASHBOARD.html at the brain root (also run by `close`)
<sp> dashboard <brain> --odoo      # DASHBOARD-odoo.html: a fragment for an Odoo task description
```
- `where` derives everything from the brain; nobody types it. Its actions are rules, not advice: present them as they are, add none of your own, and never turn "fix" into "bypass".
- When you report changed files, give one line per file: the link printed by the script, then what changed in a few words.
- The dashboard is for people: who does what next (with a filter per person and links to the documents), every step with its sub-steps and owner, the scenario moments, cost, settings, and the activity log. Point the BA to it instead of summarising the terminal.
- `--odoo` writes a simplified version with inline styles and no links, for people who only open the Odoo task. Pasting it is the BA's action; you never write to odoo.com.

## 9. Handover and metrics
```bash
<sp> handover <brain>      # 07_handover/HANDOVER.md skeleton (mode handover completes it)
<sp> metrics <brain>       # one line in 06_log/metrics.csv, at rehearse and at closing
<sp> moment <brain> M1 --result played|broken --by TDB [--note "…"]   # result of a rehearsed scenario moment
```
