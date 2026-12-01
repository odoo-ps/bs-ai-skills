# Reliability — checking answers in the odev repositories

Read when locating the worktree (session start) and before checking the first solution.

## 1. Knowledge base: the odev repositories
The reference for every Odoo statement is the Odoo source code of the confirmed version, as installed by odev on the BA's machine:

| Repository | Default odev path | Holds |
|---|---|---|
| `odoo/odoo` | `~/odoo/worktrees/<version>/odoo` | Community: framework and community apps (`addons/`) |
| `odoo/enterprise` | `~/odoo/worktrees/<version>/enterprise` | Enterprise apps: Studio, Accounting, Planning, Field Service, Approvals, Documents, Sign, etc. |
| `odoo/design-themes` | `~/odoo/worktrees/<version>/design-themes` | Website themes |

- Use the worktree whose folder name is the confirmed version (`19.0`, `20.0`, `saas-19.2`…). Never answer from another version's worktree.
- If the worktree is missing but the clones exist in `~/odoo/repositories/odoo/<repo>`, read files from the version branch without changing anything: `git -C ~/odoo/repositories/odoo/odoo show origin/19.0:<path>`. Never run `checkout`, `pull`, `reset` or any command that changes the repositories.
- If the user's odev uses other paths, ask once and use theirs.

## 2. How to check a solution in the code
- An app exists in the version: its `__manifest__.py` (`name`, `depends`, `application`), in `odoo/addons/` or `enterprise/`.
- A field, model or option exists: `models/*.py` of the module (`_name`, `_inherit`, `fields.*`); settings in `res_config_settings.py`.
- What the user sees: `views/*.xml` (forms, menus, actions); access rights in `security/`.
- Search narrowly, inside the relevant modules only: first `grep -rln` to list the files, then read only the lines you need (`grep -n` in one file, or a line range). Never read whole repositories or dump long grep outputs.

Then confirm the functional behaviour in the official documentation (`odoo.com/documentation/<version>`) and the release notes.

## 3. Uncertainty
- Use no community module (OCA, third-party App Store) and no unverified forum information to build a solution.
- With conflicting sources, unverified information, or an Enterprise feature you could not check in the code: mark the item `"unverified": true` (the script writes its `Functional answer` in `#FC787D`) and explain the doubt in `To go further`.
- If a need is implicit, you may make a sector assumption, always tagged `[ASSUMPTION]`.

## 4. Enterprise code stays internal
- `odoo/enterprise` is not public. Never copy Enterprise code into the workbook, and never quote it in `Functional answer` (its content can be reused for the customer).
- `Technical Comment` may name Enterprise modules, models and fields, not paste code.
- In `Sources`, cite code as `<repo> <version> · <path>` (e.g. `enterprise 19.0 · approvals/models/approval_request.py`), plus the documentation page when one exists.
