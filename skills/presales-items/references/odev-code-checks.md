# Reliability — checking answers in the odev repositories

Read when locating the worktree (session start) and before checking the first solution.

## 1. Knowledge base: the odev repositories
The reference for every Odoo statement is the Odoo source code of the confirmed version, as installed by odev on the BA's machine:

| Repository | Default odev path | Holds |
|---|---|---|
| `odoo/odoo` | `~/odoo/worktrees/<version>/odoo` | Community: framework and community apps (`addons/`) |
| `odoo/enterprise` | `~/odoo/worktrees/<version>/enterprise` | Enterprise apps: Studio, Accounting, Planning, Field Service, Approvals, Documents, Sign, etc. |
| `odoo/design-themes` | `~/odoo/worktrees/<version>/design-themes` | Website themes |
| `odoo/documentation` | `~/odoo/repositories/odoo/documentation`, branch `origin/<version>` | Official user documentation (`content/**/*.rst`), read with `scripts/docs.py` |

- Use the worktree whose folder name is the confirmed version (`20.0` by default, `19.0`, `saas-19.2`…). Never answer from another version's worktree.
- If the worktree is missing but the clones exist in `~/odoo/repositories/odoo/<repo>`, read files from the version branch without changing anything: `git -C ~/odoo/repositories/odoo/odoo show origin/20.0:<path>`. Never run `checkout`, `pull`, `reset` or any command that changes the repositories.
- If the user's odev uses other paths, ask once and use theirs.

## 2. How to check a solution in the code
- An app exists in the version: its `__manifest__.py` (`name`, `depends`, `application`), in `odoo/addons/` or `enterprise/`.
- A field, model or option exists: `models/*.py` of the module (`_name`, `_inherit`, `fields.*`); settings in `res_config_settings.py`.
- What the user sees: `views/*.xml` (forms, menus, actions); access rights in `security/`.
- Search narrowly, inside the relevant modules only: first `grep -rln` to list the files, then read only the lines you need (`grep -n` in one file, or a line range). Never read whole repositories or dump long grep outputs.

Then, **for every item**, look for the functional behaviour in the official documentation of the version. It decides the `Confidence` and the tests offered after the analysis: never skip it.

```bash
python3 <skill>/scripts/docs.py search "<term>" "<term>" --version <version>        # pages, best first, with their URL
python3 <skill>/scripts/docs.py show <url> "<term>" --version <version>              # the lines that matter on one page
```

- Search with the words the documentation uses (English, the feature's label in Odoo: "deferred expense", "cost method"), 2 or 3 terms; widen or change the terms once before concluding there is no page.
- Run `show` on the best page and check that its lines say what the answer claims: a page found by a search proves only that it exists.
- Found and confirmed: add `doc: <url>` (the URL printed by the script). Not found, or the page says something else: write it in `To go further` ("no <version> documentation page found for …" or what the page says).
- No local documentation (`docs.py locate` fails): ask once whether the user can fetch it (command printed by the script); otherwise use the website `odoo.com/documentation/<version>` and the release notes, with the same rule: open the page, check its content.

## 3. Confidence and uncertainty
- Use no community module (OCA, third-party App Store) and no unverified forum information to build a solution.
- If a need is implicit, you may make a sector assumption, always tagged `[ASSUMPTION]`.

Every item gets a `confidence` level. It records what was actually checked, not how sure you feel. When the answer makes several statements, the level is that of the weakest one.

| Level | Criteria |
| --- | --- |
| `Verified` | Found in the odev code of the confirmed version (`code:` line in `Sources`) **and** behaviour confirmed in the official documentation of that version (`doc:` line) or by a passed database test (`test: … · PASS` line, references/db-tests.md). No `[ASSUMPTION]`, no `[OPEN POINT]`. |
| `Partial` | Only one kind of proof (code without doc or test, or doc without code), or the answer relies on an `[ASSUMPTION]`, or it combines settings never checked together. |
| `Unverified` | No source, conflicting sources, Enterprise code not reachable, a failed database test, or `To be clarified`. The script writes the `Functional answer` in `#FC787D`. |

- For `Partial` and `Unverified`, say in `To go further` what is missing (e.g. "no 20.0 documentation page found").
- For `DEV`, `INTG` and `DATA` items, the level applies to the statements about the standard (what Odoo does and does not do) and the extension points named.
- Never raise a level to avoid a review: the script rejects `Verified` without a `code:` line and a `doc:` or passed `test:` line, or with `[ASSUMPTION]` or `[OPEN POINT]`; an item with a failed test that is not `Unverified`; and `To be clarified` that is not `Unverified`.
- The level sets the order of the BA review; it removes no item from it.

## 4. Enterprise code stays internal
- `odoo/enterprise` is not public. Never copy Enterprise code into the workbook, and never quote it in `Functional answer` (its content can be reused for the customer).
- `Technical Comment` may name Enterprise modules, models and fields, not paste code.
- In `Sources`, one proof per line: code as `code: <repo> <version> · <path>` (e.g. `code: enterprise 20.0 · approvals/models/approval_request.py`), the documentation page as `doc: <url>`, a database test as `test: <script> · odev <version> <edition> · PASS|FAIL`.
