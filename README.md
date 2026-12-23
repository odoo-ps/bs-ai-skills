# QuickStart AI skills

Claude Code skills of the QuickStart team, in the `odoo-ps/ps-ai-skills` format: one folder per skill in
`skills/`, a `SKILL.md` (`name` / `description` header), details in `references/` (loaded on demand), tools in
`scripts/`.

| Skill | Command | Step | Role |
|---|---|---|---|
| [`sko`](skills/sko/SKILL.md) | `/sko` | 1. KO1 preparation | Qualification (then handover notes) → one-page PDF brief: salesperson questions, points to check by app, estimate vs pack |
| [`kickoff`](skills/kickoff/SKILL.md) | `/kickoff` | 2. Kick-off | After `/sko` run 2 → the question guide of the "Kick off 1" task; after the KO1 → the analysis of the notes (blocking points, tricky set-ups, documents), then the phasing slide shown to the client |
| [`demo`](skills/demo/SKILL.md) | `/demo` | 3. Configuration | One phase at a time → a local test database already configured and filled with fictitious data shaped on the client, and a PDF: scenarios to test, then how to redo the set-up in the client's database |
| [`presales`](skills/presales/SKILL.md) | `/presales` | Presales (any time) | A salesperson's presales ticket (can Odoo do X, how long for a pack, can Odoo connect to Y) → missing questions first, then one page with a "Copy answer" button (text and annotated screenshots of a test database) to paste in the ticket, and the same as a PDF |
| [`discovery`](skills/discovery/SKILL.md) | `/discovery` | Discovery Analysis  | The workshop notes (Gemini) → the client's Statement of Work in the `[QS] Discovery Analysis Template` (one line per need in the client's words, Odoo solution, type, priority, phase, group), checked for wording that could promise too much; days left to the consultant, AI suggestions in side columns that count for nothing; a client copy without them; re-run after each workshop with the list of changes |
| [`import`](skills/import/SKILL.md) | `/import` | Data import (any time) | The client's data files → one Excel ready to import by hand: a README sheet with the steps, then one sheet per import in the order Odoo needs (companies before their contacts…), technical column names the import screen links by itself, values cleaned for the version; replayed on a blank local database of the version in seconds before it is handed over |

## Install

Claude Code loads skills from `~/.claude/skills/` (all projects) or `<project>/.claude/skills/`. A link is enough (`presales` and `import` use the scripts of `demo`: install it too):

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

## Using `/sko`

One command, `/sko`, or none: pasting a qualification or handover notes is enough, the skill picks the run.

| When | You paste | Result in `clients/<client>/` |
|---|---|---|
| Before the handover | the qualification (text or PDF) | `SKO_<client>.pdf`: questions for the salesperson, points to check, estimate |
| After the handover | your notes | the same PDF, updated with what the handover changed, then `KICKOFF_<client>.html`: the kick-off question guide, one click to copy into the task |
| After the KO1 | the KO1 notes (transcript, minutes, filled task) | `KO1_<client>.html`: what still blocks, what is missing, tricky set-ups, documents to prepare; then `PHASING_<client>.html` + `.pdf` once nothing blocks (or on request, marked provisional) |

## Repository rules

- **No client data**: `clients/` and `tests/*/fixtures/` are ignored by git.
- A skill stays generic: nothing client-specific in `skills/`.
- Everything in English; Odoo commit format (`[ADD] sko: …`, `[IMP]`, `[FIX]`).
- Tests: `tests/<skill>/README.md` (cases and acceptance criteria); datasets stay local.
