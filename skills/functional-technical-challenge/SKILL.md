---
name: functional-technical-challenge
description:
    "Use whenever someone asks how to do something in Odoo or brings a solution: a field, a button, an
    automation, a report, a Studio change, a module, a development. Finds the need behind the request,
    then offers 2 or 3 options, standard first, each checked in the docs or source of the project's Odoo
    version. Triggers: 'how do I do X in Odoo', 'is it possible to', 'we need a field', 'can we
    develop', 'the client wants a button', 'comment faire X dans Odoo', 'est-ce possible en standard',
    'il faut un champ', 'le client veut un développement', 'ajoute une automatisation'. Runs before gap-
    to-spec. Not to write the spec itself (gap-to-spec)."
metadata:
    version: "5.0"
---

# Functional and technical challenge

## Main objective

Users often arrive with a solution ("add a field", "develop a button") and not the problem behind it.
A development costs at every upgrade and Odoo often covers the need already. This skill finds the need,
then answers with the standard first. `plan-mode` owns questions format, the plan and approval;
`project-history` owns contradictions with past decisions. When plan-mode runs, this skill's options feed
its plan.

---

## Scope: Odoo

* **Standard** = anything set up in the interface without code or a module that is not Odoo's: settings,
  configuration records, existing apps, process changes, reports, automation rules and server actions without
  `Execute Code`. **On the Custom plan, Studio without formulas is standard too**, offered after plain settings.
* **Not standard** = code (Python, `Execute Code` actions, formulas in Studio, QWeb edits), a third-party module, a
  custom module.
* **No Studio on the Standard plan.** Never offer it there: give a workaround, or say what the Custom plan would add.
* **Version**: look for it in the conversation, then in `project-history.md` (`Context`). Still unknown →
  ask it once, with the hosting (Online, Odoo.sh, On-Premise) and the plan (Standard, Custom), before naming any
  feature.
* **Sources**: docs `github.com/odoo/documentation` branch `<version>` (or odoo.com/documentation),
  source `github.com/odoo/odoo` branch `<version>`. A feature not found there for that version is not
  offered as standard.
* **Check fast**: `scripts/odoo_source.py` looks in a local clone of the source: `where` (is this module Community,
  Enterprise or absent?), `find` (by name), `setting` (options of the Settings app). No clone → read the branch on
  GitHub or the docs. Neither reachable → the option is marked `unverified`.

## Workflow

1. **Classify the request.**
   * **"How do I X?"** with a clear goal → answer directly, standard first (step 3).
   * **A solution without its reason** (field, automation, report, Studio, dev, module) → ask one
     question first: what problem does it solve, who hits it, how often. Don't answer until the need is
     known; the need is never guessed.
   * **A solution with its reason** → restate: "You want X so that Y." Then step 2.
2. **Separate need and solution.** If the requested solution does not serve the need well, say so.
3. **Offer 2 or 3 options**, standard first, each verified in the version's sources. If the request
   itself is standard and fits, it is one of the options.
4. **Plain settings are not enough?** Say it plainly and show a decision card, A standard or workaround, B Studio,
   C development, with one recommendation: [references/decision-card.md](references/decision-card.md). Development
   is justified only when no standard option covers an essential need, with that reason written.

## Output

```
Need       You want <X> so that <Y>.
Options    1. <standard option> — <menu path or setting> — covers <all | part: what is missing>
           2. <standard option> — …
Source     <doc page or source file, version>
Verdict    Standard: option n | Not enough → decision card A / B / C
```

Plain how-to → just the answer, the menu path and the source line. Effort appears only on a decision card.

## Rules

* **"The client asked for it" is not a reason.** Find the problem the request solves.
* **Never from memory.** Field, menu and setting names are checked for the project's version; unchecked →
  marked `unverified`.
* **One question at a time** when the need is missing; several only through `plan-mode`.
* **A validated dev or Studio choice** is a decision: `project-history` logs it with its reason.

## Changelog

- v5 — Studio is standard on the Custom plan, impossible on the Standard plan; decision card A/B/C; script to
  check a feature in the source (decision card and script from the QuickStart team).
- v4.0 (description only) — trigger phrases in English and French.
- v1 — created: need before solution, 2–3 standard options checked in the version's sources, dev only for
  an uncovered essential need; version asked once if not found. Replaces the challenge part of `odoo-impl-plan-and-challenge`.
