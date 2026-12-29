# QuickStart AI skills

Claude Code skills of the QuickStart team. One folder per skill in `skills/`: a `SKILL.md`, details in
`references/` (read when needed), tools in `scripts/`.

| Skill | When | You give | You get |
|---|---|---|---|
| [`sko`](skills/sko/SKILL.md) | 1. Before the kick-off | The sales qualification, then your handover notes | A one-page brief to copy into the task, and its PDF: questions for sales, points to check, a colour for the fit with the pack |
| [`kickoff`](skills/kickoff/SKILL.md) | 2. Kick-off | `/sko` done, then the kick-off notes | The question guide to paste in the task, then what still blocks and the phasing slide |
| [`demo`](skills/demo/SKILL.md) | 3. Configuration | The phase to build | A test database configured with fictitious data, and a PDF: what to test, how to set it up |
| [`presales`](skills/presales/SKILL.md) | Any time | A presales ticket | The questions to ask first, then the answer with screenshots, ready to paste |
| [`discovery`](skills/discovery/SKILL.md) | Discovery Analysis | The workshop notes | The Statement of Work of the QS template, filled; you enter the days, kept on the next run |
| [`import`](skills/import/SKILL.md) | Any time | The client's data files | One Excel ready to import, one sheet per import, already tested |

**Language of what the skills produce:** English by default; French when what you give is in French, or when you ask for it.

## Lexicon

**Say it in your own words.** Typing the command is not needed: these phrases start the skill too.

| Skill | Phrases |
|---|---|
| `sko` | « prépare le KO1 », « analyse la qualif », « voici la qualification », « voici mes notes de passation » |
| `kickoff` | « prépare le kick-off », « les questions du KO1 », « voici les notes du KO1 », « fais le phasing » |
| `demo` | « fais la démo », « monte la démo », « prépare la base de test », « configure la phase 1 » |
| `presales` | « ticket presales », « réponds au commercial », « est-ce possible dans Odoo » |
| `discovery` | « voici les notes de l'atelier », « fais la discovery », « mets à jour la discovery » |
| `import` | « nettoie ces fichiers », « prépare les imports », « reprise de données » |

**Words used by the skills**

| Word | Meaning |
|---|---|
| Qualif (qualification) | The salesperson's form: pack, apps sold, the client's expectations, contacts, deadlines |
| Passation (handover) | The meeting where the salesperson hands the client over to the consultant |
| SKO | The consultant's preparation of the kick-off: run 1 on the qualif, run 2 after the handover |
| KO1 | The first meeting with the client (kick-off) |
| Pack | The hours sold to the client (Success Pack) |
| 🟢 🟠 🔴 | sko pack: comfortable / tight / too short (FR: large / tendu / trop court) · app points: standard / to frame / development needed |
| Phasing | The plan in phases shown to the client after the KO1; each phase is then built with `demo` |
| SPoC | The client's single point of contact, the key user trained first |
| Statement of Work | The Discovery backlog: one line per need, with its Odoo solution; both quote and roadmap |
| Must / Nice / Drop / To be clarified | Priority of a Discovery line: needed, nice to have, left out, still open |
| STD / DEV / INTG / DATA | Type of a Discovery line: standard (Studio included), code, integration, data import |
| Days BA / Days DEV | The consultant's days (analyst / developer) per line; the AI only suggests them on the side |
| `versions/` | Earlier versions of a Discovery workbook, saved before each new run |

## Install

Claude Code loads skills from `~/.claude/skills/` (all projects) or `<project>/.claude/skills/`. A link per skill is enough (`presales` and `import` also use the scripts of `demo`):

```bash
ln -s "$PWD/skills/sko" ~/.claude/skills/sko
ln -s "$PWD/skills/kickoff" ~/.claude/skills/kickoff
ln -s "$PWD/skills/demo" ~/.claude/skills/demo
ln -s "$PWD/skills/presales" ~/.claude/skills/presales
ln -s "$PWD/skills/discovery" ~/.claude/skills/discovery
ln -s "$PWD/skills/import" ~/.claude/skills/import
```

**With odev** the skills of this branch are installed for you (`skills.branches` set to `odoo-ps/bs-ai-skills:qs-ai`)
and refreshed once a day. To get the latest version now:

```bash
git -C ~/odoo/repositories/odoo-ps/bs-ai-skills pull origin qs-ai
```

Check the version in the Changelog at the bottom of each `SKILL.md`.

Requirements: `odev` and the Odoo Community (+ Enterprise) sources it manages (`~/odoo/repositories/odoo/`),
Python 3, Chrome (odev provides one) for the PDF and the screenshots. `discovery` needs the department's
`[QS] Discovery Analysis Template.xlsx`; `import` uses `openpyxl` (in odev's virtualenvs).

## Repository rules

- **No client data**: `clients/` and `tests/*/fixtures/` are ignored by git.
- A skill stays generic: nothing client-specific in `skills/`.
- Everything in English; Odoo commit format (`[ADD] sko: …`, `[IMP]`, `[FIX]`).
- Tests: `python3 -m unittest discover -s tests/<skill>` and `-s tests/repo` (every SKILL.md complete) before each
  push; sko also has end-to-end cases in `tests/sko/README.md`.
  Real datasets stay local.
