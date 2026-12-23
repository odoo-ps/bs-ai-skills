# QuickStart AI skills

Claude Code skills of the QuickStart team. One folder per skill in `skills/`: a `SKILL.md`, details in
`references/` (read when needed), tools in `scripts/`.

| Skill | When | You give | You get |
|---|---|---|---|
| [`sko`](skills/sko/SKILL.md) | 1. Before the kick-off | The sales qualification, then your handover notes | A one-page PDF: questions for sales, points to check, estimate vs pack |
| [`kickoff`](skills/kickoff/SKILL.md) | 2. Kick-off | `/sko` done, then the kick-off notes | The question guide to paste in the task, then what still blocks and the phasing slide |
| [`demo`](skills/demo/SKILL.md) | 3. Configuration | The phase to build | A test database configured with fictitious data, and a PDF: what to test, how to set it up |
| [`presales`](skills/presales/SKILL.md) | Any time | A presales ticket | The questions to ask first, then the answer with screenshots, ready to paste |
| [`discovery`](skills/discovery/SKILL.md) | Discovery Analysis | The workshop notes | The Statement of Work of the QS template, filled; you enter the days |
| [`import`](skills/import/SKILL.md) | Any time | The client's data files | One Excel ready to import, one sheet per import, already tested |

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

Requirements: `odev` and the Odoo Community (+ Enterprise) sources it manages (`~/odoo/repositories/odoo/`),
Python 3, Chrome (odev provides one) for the PDF and the screenshots.

## Repository rules

- **No client data**: `clients/` and `tests/*/fixtures/` are ignored by git.
- A skill stays generic: nothing client-specific in `skills/`.
- Everything in English; Odoo commit format (`[ADD] sko: …`, `[IMP]`, `[FIX]`).
- Tests: `python3 -m unittest discover -s tests/<skill>` (sko: cases in `tests/sko/README.md`); real datasets stay
  local.
