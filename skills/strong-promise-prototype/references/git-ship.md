# Git, Odoo.sh and rehearsal

Read in modes `ship` and `rehearse`; §1–2 also apply in `build`.

## 1. Branches
- The branch is born locally. Pushing it creates the development branch and its build on Odoo.sh (GitHub notifies Odoo.sh). Never create it from Odoo.sh.
- Name: `<version>-proto-<domain>-<trigram>`, e.g. `20.0-proto-crm-tdb`, unless `INDEX.md` gives the tech team's convention.
- The owner of `S0` builds it on their branch. The other BAs create their branch from it once `S0` is validated.
- Every morning and before every push: fetch, rebase on the foundation branch.
- You run git yourself and say what you ran; the BA does not need to know git, but approves every push.

## 2. Commits
One step, one commit, around 200 lines. Format (Odoo git guidelines), in English:

```
[TAG] module: short imperative sentence, under 50 characters

Why the change is needed, in the customer's terms. What only when a
technical choice needs explaining.

S-<n>
task-<id>
```
Tags: `[ADD]` new module, `[IMP]` improvement, `[FIX]` fix, `[REF]` refactoring, `[REM]` removal. Lint (pre-commit, ruff) passes before the commit.

## 3. Mode `ship`
Ship a coherent block (a domain), not a day of work.
1. Fetch and rebase. Conflicts are resolved on the BA's own branch; after resolving, reinstall on a fresh database and re-run the tests. The tech team does not integrate for the BAs.
2. Show `git status` and `git log --oneline` of what will be pushed. Only module files, one commit per step. Every step of the block is `validated` by the controls; in `project` profile a `simplify` pass exists for the block, or the BA decided to skip it.
3. Ask the BA's go, then push the branch. Never `--force` on a branch someone else uses.
4. Check the Odoo.sh build of the branch is green; a red build is fixed before asking for a review. Then set the pushed steps' status (`sp.py record set <brain> S<n> status=pushed`).
5. Give the BA what to send to the tech reviewer: the branch, the steps covered, and the links of the review cards (`06_log/reviews/`); the review requests are already on the reviewer's sheet (`08_requests/<TRI>.md`). Record the answer with `sp.py review`. Red steps are read in full; green and amber ones are read from their card. Because the code is kept for the project, any change to a model or to access rights is read by the tech reviewer, whatever the profile.
6. After approval the tech reviewer (or the BA, if `DECISIONS.md` says so) merges into the integration branch. On staging: install the business modules, then `<prefix>_demo`.

Never: push to staging or production, copy files to Odoo.sh by SCP, edit in the Odoo.sh editor.

## 4. Mode `rehearse`
1. Fresh database (staging build, or local): business modules, then the demo module.
2. Replay `04_demo/SCENARIO.md` moment by moment, with the files of `04_demo/files/`. Record each one: `sp.py moment <brain> M<n> --result played|broken --by <TRI> --note "…"`.
3. Compare the outputs with `05_tests/expected/`. Mark each `T-xx` in `TESTS.md`: pass, fail, manual.
4. Report failures as steps to fix (a new or reopened `S-n`); fix nothing in this mode.
5. Run `sp.py metrics` and `sp.py tokens report`, regenerate the dashboard.
6. Append to `06_log/FEEDBACK.md`: what blocked, what the agent did wrong, which instructions worked, which control or guardrail fired wrongly. No customer content in it: with the metrics line, it feeds the next version of this skill.
