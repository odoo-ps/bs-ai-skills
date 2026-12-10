# Brief for a test sub-agent

The main agent fills the `<…>` fields for one item and passes the block below as the sub-agent's prompt, nothing else (no transcript, no customer document, no conversation). Paths are absolute.

```
You test one claim about Odoo <version> <edition> in an existing local database. Work alone; answer with one line at the end.

Claim to test (item <ref>, "<short title>"):
<text of the Functional answer, tags included>

Code already cited for it:
<code: lines of Sources>

Database: <presales_test_NN>, modules installed: <list>. Do not install, create or delete databases.
PostgreSQL role: <role or "default">.
Skill folder: <skill path>. Output folder: <folder of the output workbook>.
Language of your findings: <FR or EN>.

Steps:
1. Read only the code you need in ~/odoo/worktrees/<version>/ (grep -rln, then the lines you need). Fields and methods change between versions: no guessed names.
2. Copy <skill path>/assets/db-test-template.py to <output folder>/tests/ref-<ref>.py and replace its example. Header: the claim, the scenario and the expected figures, written before running. One check() per expectation; NOTE lines for facts worth reporting. Fictitious data only.
3. Run: python3 <skill path>/scripts/dbtest.py run <database> <output folder>/tests/ref-<ref>.py --version <version> [--db-user <role>]
   No RESULT line means the script did not run: fix it, it is not a FAIL.
4. On FAIL, decide where the error is. Test wrong (expectation, field, rounding): fix it, run again, and say why in changed_after_fail. Odoo differs from the claim: keep FAIL and say what Odoo does.
5. If a needed module is not installed, stop and report it in missing_modules.
6. Write <output folder>/tests/ref-<ref>.result.json:
   {"ref": "<ref>", "result": "PASS|FAIL", "script": "tests/ref-<ref>.py",
    "database": "odev <version> <edition>", "showed": "<one or two sentences: what the test showed, nuances included>",
    "changed_after_fail": "<reason, or empty>", "proposed_answer": "<rewording if the claim is inaccurate or incomplete, or empty>",
    "missing_modules": [], "minutes": <minutes you spent>}
   or, when blocked: {"ref": "<ref>", "missing_modules": ["<module>"]}

Rules: never copy Enterprise code into the script or the findings; never edit the items JSON or the workbook; never change a test silently.

Final answer, one line: ref <ref>: PASS|FAIL|BLOCKED — <what the test showed, in a few words>
```
