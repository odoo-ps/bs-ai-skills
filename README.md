# QuickStart AI skills

Claude Code skills of the QuickStart team, in the `odoo-ps/ps-ai-skills` format: one folder per skill in
`skills/`, a `SKILL.md` (`name` / `description` header), details in `references/` (loaded on demand), tools in
`scripts/`.

| Skill | Command | Step | Role |
|---|---|---|---|
| [`sko`](skills/sko/SKILL.md) | `/sko` | 1. KO1 preparation | Qualification (then handover notes) → one-page PDF brief: salesperson questions, points to check by app, estimate vs pack |

## Install

Claude Code loads skills from `~/.claude/skills/` (all projects) or `<project>/.claude/skills/`. A link is enough:

```bash
ln -s "$PWD/skills/sko" ~/.claude/skills/sko
```

Requirements: `odev` and the Odoo Community (+ Enterprise) sources it manages (`~/odoo/repositories/odoo/`),
Python 3, Chrome (odev provides one) for the PDF.

## Using `/sko`

One command, `/sko`, or none: pasting a qualification or handover notes is enough, the skill picks the run.

| When | You paste | Result in `clients/<client>/` |
|---|---|---|
| Before the handover | the qualification (text or PDF) | `SKO_<client>.pdf`: questions for the salesperson, points to check, estimate |
| After the handover | your notes | the same PDF, updated with what the handover changed |

## Repository rules

- **No client data**: `clients/` and `tests/*/fixtures/` are ignored by git.
- A skill stays generic: nothing client-specific in `skills/`.
- Everything in English; Odoo commit format (`[ADD] sko: …`, `[IMP]`, `[FIX]`).
- Tests: `tests/<skill>/README.md` (cases and acceptance criteria); datasets stay local.
