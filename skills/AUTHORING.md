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

1. **Frontmatter**: `name`, `metadata.version` and a `description`. The description alone decides when the skill
   is opened, so write it in this order, under 1,024 characters:
   * **when**, first: "Use when the user gives… or asks for…";
   * what it produces, in one sentence;
   * `Triggers:` the sentences a consultant really types, in English and in French;
   * `Not for` the neighbouring cases, with the name of the skill that covers them.
2. **Main objective**: why the skill exists, in a few lines.
3. **Works with**: the skills before, after and beside it.
4. **Workflow**, **Rules**, **Changelog** (newest version first, with the reason).

## Guide, do not constrain

Separate what is **fixed** (facts, security, client data) from what is a **default** (format, length, sections,
file names), and say that the user's request and preferences win over the defaults. Each deliverable can be
asked alone.

## Style

* English, imperative, short. Say why when a rule is not obvious; say what does not belong.
* Works on any LLM: a vendor feature always has a fallback.
* No client names or figures. Odoo names are checked for the version.

## When you change something

* Renaming a skill → search the old name in every `SKILL.md` and in the README.
* New skill → add it to the README, `AGENTS.example.md` and `TRIGGER-TESTS.md`.
* Description changed → run the trigger tests again.
