---
name: knowledge-documentation
description:
    "Use when something must be documented for the client's users: SOPs, procedures, user guides, working
    instructions or Knowledge articles, for a user story or a validated flow. Writes them as Standard
    Operating Procedures and, for Odoo, builds a module that creates the Knowledge articles without
    touching existing ones. Triggers: 'document this flow', 'write the SOP', 'user guide', 'Knowledge
    article', 'documente ce flux', 'écris la procédure', 'fais la doc utilisateur', 'mode opératoire',
    'articles Knowledge', 'documente les user stories'. Not for technical specs (gap-to-spec) nor for
    the decision log (project-history)."
metadata:
    version: "5.1"
---

# Knowledge documentation (SOPs)

## Main objective

After go-live, the client's people need to know how to do their job in Odoo, step by step, and their
managers need procedures they can own, audit and keep up to date. This skill turns the validated user
stories into Standard Operating Procedures written to SOP standards, and packages them as a module that,
once imported, creates the articles in the client's Knowledge app.

**Works with** `impl-guidelines` (house rules) · `plan-mode` (approval of the article tree) ·
`testing-stories` (before: the flow is accepted) · `project-history` (decisions, delivery).

---

**Defaults, not obligations.** The SOP template and its sections can be shortened or replaced by the client's own format, and a
text to paste is fine when no module is wanted. The rules that protect existing articles do not change. What the consultant asks for, or usually does, wins over them.

## Assumptions about the database

* The **Knowledge app is already installed** in the target database. The module depends on `knowledge`
  and does not install anything else.
* The database **may already contain articles** (the client's own, or from another module). They are
  never read, moved, renamed or modified: the module only creates its own articles, under its own root
  article.
* The module is imported by the consultant, the same way as a `configuration-module`. This skill writes
  and checks the module; it never imports it.
* **Standard plan**: import, check, then uninstall the module (`configuration-module`, "The client's plan"). Import
  refused → give the articles as text to paste into Knowledge.

## Workflow

1. **Read the sources**: `project-history.md`, the validated flows, the user stories, the content list of
   the configuration modules.
2. **Plan the tree** and have it approved before writing (it is the `Steps` part of the `plan-mode` plan): root article → one section per
   business flow → one SOP article per user story. Ask which stories to document if it is not clear.
3. **Write each SOP** following [references/sop-writing.md](references/sop-writing.md), in the
   **client's language**, with the template [references/sop-template.md](references/sop-template.md).
4. **Build the module** with `scripts/build_knowledge_module.py` from a JSON description
   ([references/module.md](references/module.md)). The script writes the manifest and the XML and refuses
   anything that could touch an existing article.
5. **Deliver** the module zip with the list of articles it creates and the import instructions.

## Rules

* **One user story = one SOP article.** A story too big for one procedure is split, and the split is
  said to the consultant.
* **Document what was decided and configured**, as it is in the client's database, with the exact names
  of menus, documents, buttons and fields in the client's interface language. Nothing that is not built.
* **No internal information**: no budget, hours, project history, rejected options or names of people
  who disagreed. The SOP describes how things are done, and why when it helps the reader.
* **Client data** (product, partner, user names) only where it helps the reader follow the steps.
* **Never modify existing articles**: the module creates records only, with its own XML IDs, under its
  own root; no reference to an article it did not create, no deletion.
* **Never tick Force init** when importing a new version: it overwrites the client's edits.
* **Uninstall after acceptance, not before**: the articles stay, but importing the module again would create them a
  second time ([references/module.md](references/module.md)).

## Changelog

- v5.1 — articles survive the uninstall of the module.
- v5 — fallback for clients on the Standard plan.
- v4 — template and delivery form are defaults; description with trigger phrases.
- v2 — renamed from `odoo-impl-knowledge-documentation`; aligned on `plan-mode`, `project-history` and the
  import path of `configuration-module`; warning on **Force init**.
- v1 — created: SOP writing standards applied to user stories, delivered as a data module creating
  Knowledge articles.
