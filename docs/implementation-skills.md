# Odoo implementation skills

A library of small skills for functional consultants running an Odoo implementation, from the kick-off
to the handover of a live project. It is the implementation counterpart of the developer library
(`odoo-guidelines`, `odoo-git`, `odev-ai`…) and follows the same conventions: one folder per skill in
`skills/`, one `SKILL.md` (frontmatter `name` / `description`), the detail in `references/`, the tools in
`scripts/`. All skills share the project referential `clients/<client>/00_referentiel_projet.md`, the
same file `/sko` creates before the kick-off.

`odoo-impl-guidelines` holds the house rules every other skill relies on: load it with any of them.

| Skill | Use it when |
|---|---|
| [odoo-impl-guidelines](../skills/odoo-impl-guidelines/SKILL.md) | producing or reviewing any deliverable: standard first, facts vs assumptions, consultant control, no mailbox connection, client consent per LLM, client communication and data, Odoo names |
| [odoo-impl-project-file](../skills/odoo-impl-project-file/SKILL.md) | starting a project, opening a session, or after any meeting or deliverable: the referential is the single source of truth |
| [odoo-impl-kickoff](../skills/odoo-impl-kickoff/SKILL.md) | debriefing the kick-off, proposing the phasing, drawing the flows, running the validation meeting (kick-off preparation stays with `/sko`) |
| [odoo-impl-meeting-follow-up](../skills/odoo-impl-meeting-follow-up/SKILL.md) | turning a meeting transcript or notes into minutes, decisions, to-dos and the follow-up email |
| [odoo-impl-client-email](../skills/odoo-impl-client-email/SKILL.md) | the consultant pastes a client email: classify it, update the referential, draft the reply |
| [odoo-impl-workshop](../skills/odoo-impl-workshop/SKILL.md) | analysing a phase: questionnaire, user stories, fit-gap, configuration checklist |
| [odoo-impl-gap-to-spec](../skills/odoo-impl-gap-to-spec/SKILL.md) | a need is not standard: gap card, alternatives, then the functional spec handed to development (`odev-ai`) |
| [odoo-impl-database-changes](../skills/odoo-impl-database-changes/SKILL.md) | configuring the client's **test** database through MCP (never production): configuration, records, imports, Knowledge |
| [odoo-impl-data-import](../skills/odoo-impl-data-import/SKILL.md) | requesting, checking (`scripts/check_import.py`), correcting or importing master and opening data |
| [odoo-impl-go-live](../skills/odoo-impl-go-live/SKILL.md) | testing, training, go/no-go, cutover, post-go-live support, phase closure |
| [odoo-impl-budget](../skills/odoo-impl-budget/SKILL.md) | estimating, updating consumed hours, budget alerts, scope changes |
| [odoo-impl-project-handover](../skills/odoo-impl-project-handover/SKILL.md) | the project goes live or passes to support, or the brain is shared: client-safe decision record |

## How the skills fit together

```
/sko ─► kickoff ─► validation ─► ┌──────── phase N ──────────────────────────────┐ ─► project-handover
        (debrief, phasing)       │ workshop ─► database-changes ─► data-import    │    (decision record)
                                 │    └─► gap-to-spec          ─► go-live         │
                                 └────────────────────────────────────────────────┘
any meeting ─► meeting-follow-up     any pasted email ─► client-email
all of them ─► project-file (read first, update after)     every estimate or scope change ─► budget
```

## Adding or changing a skill

Read [authoring-implementation-skills.md](authoring-implementation-skills.md) first.
