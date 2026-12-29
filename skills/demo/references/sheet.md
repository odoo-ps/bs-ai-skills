# The PDF: test, then set-up

One document, `<client folder>/CONFIG_P<N>_<slug>.pdf`, built from `assets/sheet.html` with `run.py pdf`, which also adds a
copy button to the HTML sheet next to it. Short and
direct: the consultant tests with it, then redoes the set-up with it.

## Header

Phase number and title, client, version, and the access block: database name, address, one login per role.

## Part 1 — Test

- 4 to 6 scenarios, in the order of the business flow. Each: a title saying what is done ("Deliver a bar"),
  numbered steps with the exact menu path (`Inventaire ▸ Produits ▸ Lots/Numéros de série`) and the record to open,
  then one line **"You see:"** with what proves it works.
- Use the records the script created, by name: the consultant must find them at once.
- End with one box: what to show the client and confirm (defaults chosen while waiting for an answer).

## Part 2 — How it is set up

In the order to redo it in the client's database: company and accounting, apps, settings (table: setting, why),
locations and rules, categories, products (table), bills of materials or other records, Studio changes (field,
view XML). Then, apart, **"Developments, to approve"**: for each one, what it shows in the demo, its formula and
view to paste in Studio, its implications, and the standard way to do without it (`customize.md`), pointing to its
folder `developpements/DEV-<NN>-<slug>/`. Then a "built for the next phases" box, and one line on the fictitious data
(not to copy into the client's database).

## Labels

Menus and settings exactly as the client sees them in their language, taken from the version's translation files
(`git grep -A1 'msgid "Lots & Serial Numbers"' -- '<module>/i18n/fr.po'` in the worktree), never translated from
memory.
