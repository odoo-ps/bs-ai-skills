# Implementation skills

Skills for functional consultants running an Odoo implementation. Each does one job; together they cover a
project from the kick-off to the handover to support.

## Architecture

```
 ALWAYS ON            impl-guidelines                 project-history
                      the house rules                 the memory: project-history.md
 ─────────────────────────────────────────────────────────────────────────────────────────
 BEFORE ACTING        functional-technical-challenge  ─►  plan-mode
                      which need? which standard?         questions, plan, approval
 ─────────────────────────────────────────────────────────────────────────────────────────
 PROJECT STEPS

  1 Kick-off     kickoff: questionnaire ─► meeting ─► whiteboard + roadmap

  2 Each flow    challenge ─┬─ A settings ───► configuration-module ─┐
                            ├─ B Studio ─────► Custom plan only ─────┤
                            └─ C development ► gap-to-spec ─► dev ───┤
                 client files ───────────────► data-import ──────────┤
                                                                     ▼
                                    knowledge-documentation ◄─ testing-stories

  3 Closing      project-handover

  Any meeting    meeting-follow-up
```

## Which skill do I need?

| I have… | Skill | I get |
|---|---|---|
| a new session on a project | [impl-guidelines](impl-guidelines/SKILL.md) | the rules every answer follows |
| a decision, a change request, a "why did we do this?" | [project-history](project-history/SKILL.md) | a dated, sourced entry in `project-history.md`, or the reason behind a past one |
| "how do I do X?", "add a field", "we need a button" | [functional-technical-challenge](functional-technical-challenge/SKILL.md) | the real need, 2–3 options, standard first; a decision card A/B/C when settings are not enough |
| something to build, configure or change | [plan-mode](plan-mode/SKILL.md) | a precise plan to approve before anything moves |
| a new project (sales task) | [kickoff](kickoff/SKILL.md) | company research and kick-off questionnaire (Excel) |
| a kick-off transcript | [kickoff](kickoff/SKILL.md) | the same questionnaire completed, flow whiteboard and roadmap (HTML) |
| a process to draw, at any time | [kickoff](kickoff/SKILL.md) | a readable board: one band per flow, path of the goods |
| any meeting transcript or notes | [meeting-follow-up](meeting-follow-up/SKILL.md) | minutes and the email to the client |
| an approved standard configuration | [configuration-module](configuration-module/SKILL.md) | an importable module (.zip) per flow, and one zip with all of them |
| client files to load into Odoo | [data-import](data-import/SKILL.md) | one tested Excel, sheet by sheet, and the questions for the client |
| a development chosen | [gap-to-spec](gap-to-spec/SKILL.md) | gap card, then the functional spec for development |
| a flow to validate, a finished spec | [testing-stories](testing-stories/SKILL.md) | the test cases, as a spreadsheet for the client |
| user stories to document | [knowledge-documentation](knowledge-documentation/SKILL.md) | SOPs as a module of Knowledge articles |
| a go-live, a handover, files to share | [project-handover](project-handover/SKILL.md) | client-safe decision record, internal note, sharing check |

## Skills guide, they do not constrain

Formats, lengths and structures are defaults. What you ask now wins, then your own preferences, then the skill.
Only the security and data rules of `impl-guidelines` cannot be changed. Put your preferences in `AGENTS.md`.

## Make sure they are used

1. Copy [AGENTS.example.md](AGENTS.example.md) to the root of the project folder as `AGENTS.md`.
2. Run the [trigger tests](TRIGGER-TESTS.md) once in each LLM you use.
3. The wrong skill opens, or none? Name it in your message, and report it: its description needs work.

## Who owns what

When two skills could answer, this decides. A skill never redoes another one's job; it points to it.

| Subject | Owner |
|---|---|
| Rules on output, version and plan, MCP, LLM consent, email, client and sensitive data | `impl-guidelines` |
| `project-history.md`: format, what is a decision, writing in it | `project-history` |
| Finding the need, standard options, choice between settings, Studio and development | `functional-technical-challenge` |
| Asking questions in rounds, plan format, approval | `plan-mode` |
| Cost of a non-standard option, specification | `gap-to-spec` |
| Client files cleaned for import | `data-import` |
| Configuration written into another database | `configuration-module`, `knowledge-documentation` for articles |
| Anything the client reads about past decisions | `project-handover` |

## Project files

| File | Written by | Client may read it |
|---|---|---|
| `project-history.md` | `project-history` | no |
| `minutes-<topic>-<date>.md` | `meeting-follow-up` | no |
| `kickoff-questionnaire.xlsx` (questions, then answers) | `kickoff` | no |
| `flows-<client>.html`, `roadmap-<client>.html` | `kickoff` | yes |
| `gap-<nn>-….md`, `spec-gap-<nn>-….md` | `gap-to-spec` | no |
| `<client>_config_<flow>.zip`, `<client>_config_all.zip` | `configuration-module` | yes |
| `imports-<client>.xlsx` | `data-import` | yes |
| `testing-stories-<flow>.xlsx` | `testing-stories` | yes |
| `<client>_sop_knowledge.zip` | `knowledge-documentation` | yes |
| `decision-record.txt` | `project-handover` | yes |
| `internal-handover-note.txt` | `project-handover` | no |

## Install

From the root of the repository:

```bash
mkdir -p ~/.claude/skills
for s in skills/*/; do ln -sfn "$PWD/${s%/}" ~/.claude/skills/"$(basename "$s")"; done
```

Scripts need Python 3. `kickoff`, `testing-stories` and `data-import` need `openpyxl`. `data-import` also tests its file on a local Odoo when there is one.

To add or change a skill, read [AUTHORING.md](AUTHORING.md).
