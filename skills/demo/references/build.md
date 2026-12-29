# Building the database

## Version and modules

- The client's version from `.sko.json` (the Online database's version), never a guess when it is known.
- Name: `qs_<slug>`. Modules, at the first build: **every app of every phase** of `.phasing.json`, plus the country's
  localisation (`l10n_be`, `l10n_fr`…) and the language (`--load-language`, done by `run.py build`). Installing
  everything at once sets each app up right the first time (taxes, journals, routes, bridges between apps) and no
  later install can break what phase 1 built.
- Phase N configures only its apps; the others stay installed with their defaults until their phase.
- A need found later (an app nobody planned): install it on the same database (`odev run <db> -i <module>
  --stop-after-init`, server stopped), never a new database.

## Commands

```bash
R=<skill>/scripts/run.py
python3 $R build   qs_brewery saas-19.4 contacts,purchase,stock,mrp,sale_management,account,point_of_sale,l10n_be \
                   --folder <client folder>             # notes db, version and apps in .demo/project.json
python3 $R fields  qs_brewery saas-19.4 product.pricelist.item   # the fields of the version, before a raw create
python3 $R script  qs_brewery saas-19.4 phase1.py       # waits for the build if it still runs; seed.py helpers in scope
python3 $R wait    qs_brewery                           # only if you need the database without running a script
python3 $R install qs_brewery website_sale              # an app nobody planned; the server is restarted
python3 $R serve   qs_brewery                           # background server on the first free port, waits; --open for the browser
python3 $R stop    qs_brewery
python3 $R dump    qs_brewery <client folder>/qs_brewery_phase1.zip
python3 $R restore <client folder>                       # next session: latest dump, else replay .demo/phase*.py
```

`build` refuses an existing database: later phases reuse it. `--force` rebuilds it from scratch (everything in it is
lost), only to hand over clean numbers after failed tries.

## Keeping it across sessions

The database lives in the session. What survives is in the client folder: the dump of each phase
(`<db>_phase<N>.zip`, database and attachments) and `.demo/` (`project.json`, `phase<N>.py`). `restore` loads the
latest dump itself (plain SQL and filestore: `odev restore` unpacks into /var/tmp, not writable in the sandbox);
with no dump, it rebuilds by replaying the phase scripts in order, so keep each script once it ran clean.

## Pitfalls already met (and handled by `seed.py` where possible)

- odev log level in capitals (`-v WARNING`); `--non-interactive` everywhere.
- Never wait for a background build with `pgrep -f "run.py build …"`: the pattern matches the waiting command
  itself, which then waits until its timeout. `script`, `install` and `fields` wait by themselves.
- 20.0+: `tracking` has no `'none'` (False = not tracked) and `store_by` drives it; `seed.product` handles it.
- odev refuses to install while the database runs: `run.py install` stops and restarts the server for you.
- A localisation may pull an Enterprise module with a Python library missing in odev's environment (e.g. `pyjwt` for
  `l10n_be_reports`). Never install it yourself: give the consultant the one line
  (`~/odev/virtualenvs/<version>/bin/pip install <lib>`) and wait. Never switch the database to Community halfway:
  a database created with Enterprise and run without it is left inconsistent; drop it and build again.
- Load the country's chart of accounts before any accounting entry (`company(..., chart='be_comp')`).
- saas-19.x: a BoM and its lines do not take the product's unit; an MO closes only in the official tests' order;
  rounding raises a consumption wizard; backdated dates are overwritten by pending ORM writes. All handled in
  `seed.py` (`bom`, `manufacture`, `backdate`): use the helpers, never raw `create` calls. A helper that cannot
  close a document stops the script with Odoo's reason instead of leaving it half done.
- Each failed try still uses sequence numbers: rebuild once from scratch before handing over.
