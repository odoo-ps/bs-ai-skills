# Database tests (optional)

Read after the analysis, when `items.py stats` has run (`SKILL.md` §2, step 3). The main agent proposes, prepares and merges; **sub-agents write and run the tests** (`references/db-test-brief.md`), so the main context never holds test code or command output.

A test runs the claim of a `Functional answer` in a disposable Odoo database of the confirmed version. The code shows that a feature exists, the documentation what it should do, the test what it does. It checks server-side behaviour only, not screens or the user journey.

## 1. Conditions
Propose tests only if all of these hold; otherwise say in one line why there are no tests and go to the workbook:
- you can run commands on the user's machine and start sub-agents (Claude Code), not in the Claude app;
- `python3 <skill>/scripts/dbtest.py locate <version>` finds the worktree and the virtualenv of the confirmed version;
- for Enterprise answers, the `enterprise` worktree exists.

## 2. Proposal
Show the statistics printed by `items.py stats` (levels, what keeps items below `Verified`, testable items), then its options with their estimates:

| Option | Items |
| --- | --- |
| A. No test | — |
| B. All testable items | `STD` items without a `doc:` line nor a test, except `To be clarified` and items marked `untestable` |
| C. Random sample (20 % by default, `--sample <n>`) | Stable sample of the testable items |
| D. Items chosen by the user | Refs given by the user; estimate = per-item figure × number |

Say that the estimates are not measured yet for writing a test (constants at the top of `items.py`) and will be compared with the real time. Mark an item `"untestable": "<reason>"` in the JSON when its claim is about screens, layout or a third-party system, before running `stats`. Without a clear choice, no test. The context line then shows `db tests: <option> (<n> items)` or `db tests: no`.

## 3. Database (main agent)
- One database per session, created with odev (follow the `odev` skill rules), named `presales_test_<major>` (e.g. `presales_test_20` for 20.0), never a customer name:
  `odev create -f -V <version> presales_test_<major> -i <modules> --log-level=warn [--db_user=<role>]`
- `<modules>`: the list `stats` prints (taken from the `code:` lines), limited to the chosen items, plus the localisation the claims depend on. Install everything before starting the sub-agents: they never install modules.
- `--db_user`: only when `locate` reports that `~/.odoorc` sets another PostgreSQL role (otherwise: `permission denied for schema public`).
- Fictitious data only, created by the scripts. Never import customer data, even anonymised.

## 4. Sub-agents
- One sub-agent per item, **3 at a time**; each gets the brief of `references/db-test-brief.md`, filled with that item only. Never pass the transcript, the customer documents or the conversation.
- Each sub-agent writes `tests/ref-<ref>.py` and `tests/ref-<ref>.result.json` next to the output workbook and answers with one line. Do not read their scripts or outputs unless a result is unclear.
- A result with `missing_modules`: install them (`odev run presales_test_<major> -i <module> --stop-after-init`), then start that item again.

## 5. Merging
```bash
python3 <skill>/scripts/items.py merge-tests <items.json> tests/
```
It writes the `test:` lines in `Sources`, the `tests` entries and the `Confidence` (a `FAIL` makes the item `Unverified`; a `PASS` makes it `Verified` when the code is cited and the answer has no `[ASSUMPTION]` or `[OPEN POINT]`), then lists what is left to the main agent:
- `FAIL`: decide with the sub-agent's finding whether the answer is wrong; correct it or explain the gap in `To go further`.
- `answer to review`: the sub-agent proposes a rewording (e.g. a factor set per unit, not per product); you decide, the sub-agent never edits the JSON.
- `test changed after a failure`: repeat it in the final summary with its reason.

Then run `items.py stats` again and, only then, `items.py fill` (references/delivery.md).

## 6. End
- Ask the user before deleting the database: `odev delete -f presales_test_<major>`.
- Final summary: option chosen, tests run, `PASS` and `FAIL` refs, tests changed after a failure, estimated vs reported time (printed by `merge-tests`).
