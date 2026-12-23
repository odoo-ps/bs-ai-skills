---
name: knowledge-documentation
description:
    "Documents a client's user stories as Standard Operating Procedures and delivers them as an Odoo data
    module that creates Knowledge articles in the client's database, under their own section and without
    touching existing articles. Use when the consultant wants documentation, SOPs or Knowledge articles for
    the client's user stories or validated flows."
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

## Assumptions about the database

* The **Knowledge app is already installed** in the target database. The module depends on `knowledge`
  and does not install anything else.
* The database **may already contain articles** (the client's own, or from another module). They are
  never read, moved, renamed or modified: the module only creates its own articles, under its own root
  article.
* The module is imported by the consultant, the same way as a `configuration-module`. This skill writes
  and checks the module; it never imports it.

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
  own root; no reference to an article it did not create, no deletion, no function call.
* **Never tick Force init** when importing a new version: it overwrites the client's edits.
* **Never uninstall** the module once imported: uninstalling deletes the articles it created, including
  the client's later edits. Say it in the delivery note.

## Changelog

- v2 — renamed from `odoo-impl-knowledge-documentation`; aligned on `plan-mode`, `project-history` and the
  import path of `configuration-module`; warning on **Force init**.
- v1 — created: SOP writing standards applied to user stories, delivered as a data module creating
  Knowledge articles.
