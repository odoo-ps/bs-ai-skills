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

  2 Each flow    challenge ─┬─ standard ─────► configuration-module ─┐
                            └─ not standard ─► gap-to-spec ─► dev ───┤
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
| "how do I do X?", "add a field", "we need a button" | [functional-technical-challenge](functional-technical-challenge/SKILL.md) | the real need, 2–3 options, standard first |
| something to build, configure or change | [plan-mode](plan-mode/SKILL.md) | a precise plan to approve before anything moves |
| a new project (sales task) | [kickoff](kickoff/SKILL.md) | company research and kick-off questionnaire |
| a kick-off transcript | [kickoff](kickoff/SKILL.md) | flow whiteboard, phasing, budget and timeline slide |
| any meeting transcript or notes | [meeting-follow-up](meeting-follow-up/SKILL.md) | minutes and the email to the client |
| an approved standard configuration, or clean data files | [configuration-module](configuration-module/SKILL.md) | an importable module (.zip) |
| a need the standard does not cover | [gap-to-spec](gap-to-spec/SKILL.md) | gap card, then the functional spec for development |
| a flow to validate, a finished spec | [testing-stories](testing-stories/SKILL.md) | the test cases, as a spreadsheet for the client |
| user stories to document | [knowledge-documentation](knowledge-documentation/SKILL.md) | SOPs as a module of Knowledge articles |
| a go-live, a handover, files to share | [project-handover](project-handover/SKILL.md) | client-safe decision record, internal note, sharing check |

## Who owns what

When two skills could answer, this decides. A skill never redoes another one's job; it points to it.

| Subject | Owner |
|---|---|
| Rules on output, version, MCP, LLM consent, email, client data | `impl-guidelines` |
| `project-history.md`: format, what is a decision, writing in it | `project-history` |
| Finding the need, looking for standard options | `functional-technical-challenge` |
| Asking questions in rounds, plan format, approval | `plan-mode` |
| Cost of a non-standard option, specification | `gap-to-spec` |
| Everything written into another database | `configuration-module`, `knowledge-documentation` for articles |
| Anything the client reads about past decisions | `project-handover` |

## Project files

| File | Written by | Client may read it |
|---|---|---|
| `project-history.md` | `project-history` | no |
| `minutes-<topic>-<date>.md` | `meeting-follow-up` | no |
| `kickoff-questionnaire.md` | `kickoff` | no |
| flow whiteboard, `roadmap.pptx` | `kickoff` | yes |
| `gap-<nn>-….md`, `spec-gap-<nn>-….md` | `gap-to-spec` | no |
| `<client>_config_<flow>.zip` | `configuration-module` | yes |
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

Scripts need Python 3. `kickoff` also needs `python-pptx`, `testing-stories` needs `openpyxl`.

To add or change a skill, read [AUTHORING.md](AUTHORING.md).
