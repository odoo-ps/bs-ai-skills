---
name: functional-technical-challenge
description:
    "Challenges functional and technical (dev) requests on an Odoo project: understands the need before
    answering, then offers 2 or 3 standard alternatives to Studio, code or development, each checked in
    the docs or source of the project's version. Use whenever someone asks how to do something in Odoo,
    asks for a field, an automation, a report, a Studio change, a module or a development, or brings a
    solution without its reason, including plain questions where plan-mode does not start."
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

* **Standard** = anything set up in the interface without Studio, code or a module that is not Odoo's:
  settings, configuration records, existing apps, process changes, reports, automation rules and server
  actions without `Execute Code`.
* **Not standard** = Studio, code (Python, `Execute Code` actions, QWeb edits), a third-party module, a
  custom module.
* **Version**: look for it in the conversation, then in `project-history.md` (`Context`). Still unknown →
  ask it once, with the hosting (Online, Odoo.sh, On-Premise), before naming any feature.
* **Sources**: docs `github.com/odoo/documentation` branch `<version>` (or odoo.com/documentation),
  source `github.com/odoo/odoo` branch `<version>`. A feature not found there for that version is not
  offered as standard.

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
4. **No good standard?** Say it plainly; don't force a weak alternative. Development is justified only
   when no standard option covers an essential need, with that reason written.

## Output

```
Need       You want <X> so that <Y>.
Options    1. <standard option> — <menu path or setting> — covers <all | part: what is missing>
           2. <standard option> — …
           3. <Studio | dev> — <what> — only if 1 and 2 don't cover the need
Source     <doc page or source file, version>
Verdict    Standard: option n | Not standard: <Studio | dev> — <why no standard covers the need>
```

Plain how-to → just the answer, the menu path and the source line. No effort or hours comparison.

## Rules

* **"The client asked for it" is not a reason.** Find the problem the request solves.
* **Never from memory.** Field, menu and setting names are checked for the project's version; unchecked →
  marked `unverified`.
* **One question at a time** when the need is missing; several only through `plan-mode`.
* **A validated dev or Studio choice** is a decision: `project-history` logs it with its reason.

## Changelog

- v1 — created: need before solution, 2–3 standard options checked in the version's sources, dev only for
  an uncovered essential need; version asked once if not found. Replaces the challenge part of `odoo-impl-plan-and-challenge`.
