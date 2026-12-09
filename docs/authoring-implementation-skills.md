# Authoring skills in this library

Rules for writing or changing a skill of the implementation library. They mirror the conventions of
the developer library so that both read the same way to a consultant, a developer and a model.

## One skill, one job

* A skill covers **one kind of work** a consultant recognises ("I have a transcript", "I have a data
  file", "this need is not standard"). If its description needs "and" between two unrelated jobs, it is
  two skills.
* Rules that apply to every skill live in `odoo-impl-guidelines`, never copied into another skill.
  A skill refers to them by name: "follow `odoo-impl-guidelines` → Client data".
* A skill never restates what another skill owns; it points to it. The database-change protocol, for
  example, exists only in `odoo-impl-database-changes`.

## Layout

```
skills/<skill-name>/
  SKILL.md            the entry point: frontmatter, objective, rules for every case, routing table
  references/*.md     optional: one file per domain or template, one `##` section per guideline
  scripts/            optional: tools the skill runs (Python 3, standard library where possible)
```

* The folder name and the `name:` of the frontmatter are identical, prefixed `odoo-impl-`.
* Keep `SKILL.md` short enough to read in full on every use (aim under 150 lines). Detail goes into
  `references/`, and the `SKILL.md` table says **when** to read each file, so the model reads the
  sections it needs instead of loading everything.

## Frontmatter

```yaml
---
name: odoo-impl-<name>
description: "<What it produces, in one sentence>. Use when <the trigger, in the consultant's words>."
---
```

The description is what decides whether the skill is loaded. Name the inputs that trigger it
(transcript, data file, vendor task…) and the deliverables it produces. No marketing words.

## Writing rules

* **English, imperative, second person**: "List the decisions", not "The decisions should be listed".
* **Say why when the rule is not obvious.** A model follows a rule better, and applies it to cases the
  author did not foresee, when it knows what the rule protects.
* **Say what does not belong.** The most useful lines of a skill are often the exclusions ("not a
  procedure for the client to follow", "never a line count").
* **No rule outranks another** inside a skill; if two rules conflict, fix the skill.
* **Generic, not project-specific.** No client names, no figures from one project. An example is
  allowed when it is clearly marked as an example and could come from any project.
* **Odoo names are checked.** A model, field or menu named in a skill exists in the version the skill
  targets; when a name changes between versions, say which version.

## Changing a skill

* Add a line to the `## Changelog` at the end of the `SKILL.md`: version, what changed, why (the
  feedback or the incident that caused it).
* A change to a rule that other skills rely on (in `odoo-impl-guidelines`) is announced to the team:
  it changes every skill at once.
