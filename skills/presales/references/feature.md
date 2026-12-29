# Feature request: "can Odoo do X?"

## 1. Find the solution
1. Say the need in one sentence, with its reason (the "why" of the ticket). The answer must serve that reason,
   not the literal wording: "hide lines" may really be "show one price per installation".
2. Search the code of the ticket's version, in this order, and stop at the first level that covers the need:
   - **Standard**: settings, options on the record, report options, a different flow that reaches the same result
     (a workaround inside the standard is still standard: a kit, a section, a pricelist, a tag, a filter).
   - **Studio**: a field, a view change, an automation without code, a report edit. Studio needs the Custom plan:
     say it.
   - **Light code**: a Studio computed field, an automation running a few lines of Python. Propose it only if the
     two levels above do not cover the need.
   - **Development**: only the impact note of `dev-spec.md` § 1.
3. How to search: `git -C ~/odoo/repositories/odoo/odoo grep -n <word> origin/<version> -- addons/<app>` (and the
   same in `enterprise`). Read the field definitions (`string`, `help`), the view that shows them, and the code that
   uses them (report templates, portal, invoice creation). A field alone proves nothing: find where it is used.
4. **Compare versions** when it matters: run the same grep on the previous and next versions (`18.0`, `19.0`,
   `saas-19.x`, `20.0`). The table "version → available / not" is often the most useful line of the answer.
5. **Cases**: list what changes the answer — the combinations that do not work together, what the customer sees
   (portal, PDF, email), what follows to the next document (delivery, invoice), multi-company, access rights.
   Keep only those that matter for this ticket.

## 2. Show it on a test database
**The test is mandatory**, whatever the verdict: the answer is proven on the database, not only read in the code.
A "yes" or a workaround is done for real (the record created, the automation run, the result read back); a
"no" is tried too (the field, option or behaviour looked for and not found, or the attempt that fails). The test
script prints what it checked; the answer says "Tested on <version>: ..." and lists what stays untested (e.g. a
real email send without a mail server). Only a blocking-questions page skips the database.
Screenshots whenever one picture says it faster than text (almost always for a standard or Studio answer;
never for a question of principle).

1. Build **in the background, as soon as the version and the apps are known** (step 1 of the skill), and read the
   code meanwhile: `python3 <skill>/../demo/scripts/run.py build qs_presales_<slug> <version> <modules>` — only the
   apps the screens need (about 50 s for Sales, 70 s for Planning + Attendances). Never wait for it in the
   foreground, never with `pgrep` or `sleep`: `run.py script` waits for the build by itself. A second ticket on the
   same version in the session: reuse the database and `run.py install` the missing apps (seconds) instead of a
   new build. The admin speaks English; for a French ticket add
   `env.ref('base.user_admin').lang = 'fr_BE'` to the data script.
2. Data: a short script with the `seed.py` helpers (`partner`, `category`, `product`, `sale`, …) or plain ORM
   (fields of the version read with `run.py fields <db> <version> <model>`, never guessed),
   shaped on the ticket's example with fictitious names, then
   `python3 <skill>/../demo/scripts/run.py script qs_presales_<slug> <version> <data.py>`. Set the feature on (the option
   ticked) so the screens show the result.
3. Serve: `python3 <skill>/../demo/scripts/run.py serve qs_presales_<slug> --port <free port>`.
4. Shots: write `shots.json`, `out_dir` = the absolute path of `clients/presales-<slug>/img/`, then
   `~/odev/virtualenvs/<version>/bin/python <skill>/scripts/shoot.py shots.json`. Format (all you need):
   ```json
   {"base": "http://localhost:<port>", "db": "qs_presales_<slug>", "login": "admin", "password": "admin",
    "out_dir": "/abs/.../clients/presales-<slug>/img",
    "shots": [{"name": "s1_form", "url": "/odoo/action-.../1", "wait": ".o_form_view",
               "click": [{"selector": "button", "contains": "Text"}],
               "boxes": [{"selector": ".o_field_widget[name=x]", "contains": "", "label": "1. Few words",
                          "color": "main|warn|ok|info", "pos": "above|below|left|right"}],
               "clip": ".o_form_sheet"}]}
   ```
   `click`, `contains`, `pos` and `clip` are optional. In `answer.json` the image is `{"img": "img/s1_form.jpg"}`,
   relative to `answer.json`.
   - One shot per step of the answer: where to click, what it changes, what the customer sees.
   - Boxes on what matters only (2 at most per shot), labels of a few words, numbered when they follow an order.
     Colours: `main` (the object), `warn` (what changes), `ok` (the result for the customer), `info` (where to click).
   - `clip` on the useful area (the lines, the menu), never the whole screen.
   - A shot that fails (box not found) is fixed, never dropped silently.
   - **One pass:** shoot the final shots directly, boxes and labels included, no raw preview series first. Place
     labels beside what they point at, never over a value. Look at them once; at most one fix round, only for a
     shot that hides or misstates the information (a misplaced label that hides nothing stays).
5. Look at every image before using it. Then stop the server (`run.py stop`). The database is left for the session;
   drop it only on request (`odev delete`, after confirmation).

## 3. The answer for the ticket
Goes in "3. Functional Specification" of the ticket template, as `answer` blocks:
- **HOW:** the solution level and the means in one line (`Standard since 19.0: Hide Composition on a section.`).
- **AS IS:** what happens today in the standard, one line.
- **TO BE:** numbered steps (`steps` blocks, each followed by its screenshot).
- **Versions:** one line, if versions differ.
- **Note:** only what the salesperson must know before promising.

No recap of the context or the business case: they are already in the ticket.
When a development is the only way, the answer ends with the impact note of `dev-spec.md` § 1.
