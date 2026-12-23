# Writing a skill

## Before you start

* **One skill, one job** a consultant recognises ("I have a transcript"). Two unrelated jobs are two skills.
* **Check who owns the subject** in [README.md](README.md#who-owns-what). Point to the owner; never copy its
  rules.

## Layout

```
skills/<skill-name>/
  SKILL.md            frontmatter, objective, workflow, rules, changelog — under 110 lines
  references/*.md     detail and templates, one file per topic, read only when needed
  scripts/*.py        tools; they check their input and refuse what is unsafe
```

Folder name = `name:` in the frontmatter, lowercase with hyphens.

## SKILL.md

1. **Frontmatter**: `name`, and a `description` that says what it produces, then "Use when…" with the words a
   consultant would use. The description alone decides when the skill is loaded.
2. **Main objective**: why the skill exists, in a few lines.
3. **Works with**: the skills before, after and beside it.
4. **Workflow**, **Rules**, **Changelog** (newest version first, with the reason).

## Style

* English, imperative, short. Say why when a rule is not obvious; say what does not belong.
* Works on any LLM: a vendor feature always has a fallback.
* No client names or figures. Odoo names are checked for the version.

## When you change something

* Renaming a skill → search the old name in every `SKILL.md` and in the README.
* New skill → add it to the README: diagram, "Which skill do I need?", "Who owns what", "Project files".
