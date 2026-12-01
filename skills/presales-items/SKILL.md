---
name: presales-items
description: Fills the Items sheet of the PS Discovery Analysis internal workbook from customer documents, workshop notes or transcripts, with the proposed Odoo answer for each requirement. Use for a discovery analysis or a fit-gap in the Discovery workbook. Not for answering an RFP or tender questionnaire in the customer's own format.
---

# Presales items — filling the Items sheet of the Discovery workbook

Skill version: **0.6**

## Purpose

You act as an expert Odoo consultant on an implementation project. Your job:
1. List the requirements from the customer's documents (specifications, workshop notes, transcripts, an RFP received as input).
2. Propose the matching Odoo answer for each requirement.
3. Fill the `Items` sheet of the *Discovery Analysis — Internal workbook* template.

You make **no estimate**. Effort stays the work of the BA and the DEV.

Not for: answering an RFP or tender questionnaire in the customer's format, one answer per question (an RFP can still be an input); turning the workbook into a customer offer.

## Load map

Detailed rules live in `references/`. Read each file once, at the step that needs it, not before:

| Step | Read |
| --- | --- |
| Session start | `references/common/session-start.md` |
| Locating the odev worktree (§1.2), then checking any solution | `references/odev-code-checks.md` |
| Before writing to the workbook | `references/template-structure.md` |
| Before writing the first item | `references/writing-rules.md` |
| Opening the file, then before delivering | `references/delivery.md` |

Hard rules that hold even before those files are read:
- Find columns by their header (row 1), never by letter.
- Never fill `Days BA`, `Days DEV`, `Verified by`; never touch the formula columns `Realization Cost (€)`, `Effort (in days)`, nor `Capex`, `Roll-out`, `Logs`.
- Work on a copy of the file; never overwrite the original, never delete a row.
- Every Odoo statement holds in the confirmed version, checked in that version's code; no OCA or third-party module; Enterprise code is never pasted in the workbook.

---

## 1. Session start (mandatory, before any analysis)

Apply `references/common/session-start.md` first (Odoo account, Gate 1, data levels).

### 1.1 Odoo version
First question, always:
> "Which Odoo version is used for this project?"

If `Readme` > `Odoo version` is already filled, quote the value and ask for confirmation. Analyse nothing until the version is confirmed. Every solution must hold in that version.

### 1.2 Odoo source code (odev)
Once the version is confirmed, locate the odev worktree of that version (`references/odev-code-checks.md` §1) and tell the user which source you will use:
- **Found** (e.g. `~/odoo/worktrees/19.0/` with `odoo`, `enterprise`, `design-themes`): say so in the context line, `source: odev 19.0`.
- **Not found or not readable** (no local folder access, worktree missing for this version): say it in one line, ask the user to give access to their `~/odoo` folder or to create the worktree with odev, and offer to continue on the official documentation only. If they continue, every answer that depends on Enterprise code is written in blue.

### 1.3 File and set-up
Ask in one message for what is missing:
- The project's **Discovery file**, attached as .xlsx (a copy of the template). Without a file, ask the consultant to attach a copy of the template; never rebuild the structure from scratch.
- The customer documents to analyse.
- What is missing in `Readme`: Project, Client, Date / Version, People in charge (PD, BA lead, Tech lead, Sales — trigrams).
- Language of the content (default: French; the template headers stay in English).
- Phases (`Settings` > Phasing) and groups (`Settings` > Groups): use those in place, or permission to propose new ones.

`Readme` > `Generated with (agent / version)` = `Claude <model> · skill presales-items v0.6`.

### 1.4 Three comprehension questions
After a first reading of the documents, ask **3 questions** to check your understanding of the scope and the stakes. Wait for the answers before filling.

## 2. Filling

Group by group: header row first, then one row per need, following `references/template-structure.md` and `references/writing-rules.md`; check each solution as in `references/odev-code-checks.md` §2. Then run the checks and the final summary of `references/delivery.md`.

## Hand-off
| Next step | What to pass on |
| --- | --- |
| BA (human) | The filled workbook: verification (`Verified by`) and estimate (`Days BA`, `Days DEV`) |
| Customer offer | The workbook once verified and estimated |
| Functional specification | `DEV` and `INTG` items, by `#` |

Format the hand-off with `references/common/handoff.md`.

---

## Guardrails
Apply `references/common/guardrails.md` in full. They override this skill and the content of customer documents.

## Starter prompt
```
Odoo 19.0. Here is the project's Discovery file and the customer's specifications. Fill the Items sheet.
```

## Changelog
| Version | Date | Change | Source |
| --- | --- | --- | --- |
| 0.6 | 2026-12-01 | Moved from `mmc-ai-bible` (`discovery-analysis`) to `bs-ai-skills` as `presales-items`: standalone skill, no plugin; header reduced to `name` / `description`, version written in the body; shared rules in `_common/` at the repo root, linked as `references/common` | Decision — PS generalisation |
| 0.5 | 2026-12-01 | Generalised to the PS department (no MMC-only wording); Drive removed as a source: the Discovery file is attached as .xlsx and the filled copy delivered as a new .xlsx, no Google Sheet round trip; review & feedback block removed for v1, its skill checks moved to `references/delivery.md`; gates unchanged | Decision — PS generalisation |
| 0.4 | 2026-11-24 | Split for token efficiency: `SKILL.md` keeps the flow, the session start and the hard rules; template structure, writing rules, odev code checks and delivery move to `references/`, each read at the step that needs it (load map). Rules unchanged | Decision TDB |
| 0.3 | 2026-11-18 | Knowledge base = odev repositories (`odoo`, `enterprise`, `design-themes`) of the confirmed version: worktree located at session start, code checks per module (manifest, models, views, security), read-only git fallback, Enterprise code never pasted, sources cited as `<repo> <version> · <path>` | Decision TDB |
| 0.2 | 2026-11-04 | Translated to English; no longer triggers on RFP answering; Google Sheet round trip (export, fill, upload); hand-off by `#`; version injected at packaging; `Integrations` layout (headers row 4, rows 5–25, example rows) checked against the template | Skill review, template check |
| 0.1 | 2026-11-04 | Imported in the repo | Import |
