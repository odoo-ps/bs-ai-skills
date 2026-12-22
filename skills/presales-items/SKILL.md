---
name: presales-items
description: Fills the Items sheet of the PS Discovery Analysis internal workbook from customer documents, workshop notes or transcripts, with the proposed Odoo answer for each requirement. Use for a discovery analysis or a fit-gap in the Discovery workbook. Not for answering an RFP or tender questionnaire in the customer's own format.
---

# Presales items — filling the Items sheet of the Discovery workbook

Skill version: **0.4**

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
| Session start | `references/common/session-start.md` (gate checks) |
| New documents for a workbook already delivered | `references/add-documents.md` (replaces §1.4 and adapts §2) |
| Locating the odev worktree (§1.2), then checking any solution | `references/odev-code-checks.md` |
| Before writing the JSON | `references/template-structure.md`, `references/writing-rules.md` |
| Before the first fill | `references/delivery.md` |
| After `items.py stats` (§2, step 3) | `references/db-tests.md`; `references/db-test-brief.md` only if the user chose tests |
| Before delivering | `references/handoff.md` |

Hard rules that hold even before those files are read:
- Write the workbook only through `scripts/items.py`, never cell by cell: it keeps the template's structure, colours and checks. The original file and `assets/` are never modified.
- Never fill `Days BA`, `Days DEV`, `Verified by`; no estimate.
- Every Odoo statement holds in the confirmed version, checked in that version's code; no OCA or third-party module; Enterprise code is never pasted in the workbook.
- Every item is checked in the code **and** in the documentation of the version; its `Confidence` level (`Verified`, `Partial`, `Unverified`) follows from what was actually checked, never from how sure the answer sounds.
- Database tests are optional and offered after the analysis: only with the user's choice, run by sub-agents, fictitious data only, never a customer name in the database.
- The workbook is generated last, after the tests (or the choice of no test).
- Adding documents to a delivered workbook: start from its latest version (`items.py export`), never remove an item, ask before changing an item the new documents contradict.

---

## 1. Session start (mandatory, before any analysis)

Apply `references/common/session-start.md` first (Odoo account, Gate 1, recording consent, data levels). Then ask for the project context below.

### 1.1 Odoo version
First question, always:
> "Which Odoo version is used for this project? By default I use 20.0."

The default version is **20.0** (odev worktree `~/odoo/worktrees/20.0/`): propose it, a "yes" confirms it. If `Readme` > `Odoo version` is already filled, quote that value instead and ask for confirmation. Analyse nothing until the version is confirmed. Every solution must hold in that version.

In the same message, ask the edition (Community / Enterprise) and the hosting (Online / Odoo.sh / on-premise): Studio, apps and customisation options differ. If unknown: Enterprise, Odoo.sh, flagged `[TO VERIFY]`.

### 1.2 Odoo source code (odev)
Once the version is confirmed, locate the odev worktree of that version (`references/odev-code-checks.md` §1) and tell the user which source you will use:
- **Found** (e.g. `~/odoo/worktrees/20.0/` with `odoo`, `enterprise`, `design-themes`): say so in the context line, `source: odev 20.0`. Run `scripts/docs.py locate --version <version>` too: with the local documentation, add `+ docs`.
- **Not found or not readable** (no local folder access, worktree missing for this version): say it in one line, ask the user to give access to their `~/odoo` folder or to create the worktree with odev, and offer to continue on the official documentation only. If they continue, no answer can be `Verified`: answers confirmed in the documentation only are `Partial`, those that depend on Enterprise code are `Unverified` (written in `#FC787D`).

### 1.3 File and set-up
Ask in one message for what is missing:
- The **workbook to fill**:
  - the project's Discovery file, attached as .xlsx, if one already exists (if its `Items` are already filled and the user brings new documents, follow `references/add-documents.md`);
  - otherwise, ask: "Do you want to load another template? If not, I use the template provided with the skill." Without an answer or another template, use a copy of `assets/presales-items-template.xlsx`.
  
  An attached file or another template must have the structure of the provided one; if the script reports a difference, list it and ask before writing. Never rebuild the structure from scratch. Whatever the file, the colours are those of the skill.
- The customer documents to analyse.
- What is missing in `Readme`: Project, Client, Date / Version, People in charge (PD, BA lead, Tech lead, Sales — trigrams).
- Language of the content (default: the language of the user's message; the template headers stay in English).
- Phases (`Settings` > Phasing) and groups (`Settings` > Groups): use those in place, or permission to propose new ones.

`Readme` > `Generated with (agent / version)` = `Claude <model> · skill presales-items v<version>`, where `<version>` is the skill version shown at the top of this file.

### Context line
Open every answer with one line restating the session start: the gate checks (as in `references/common/session-start.md`), then the Odoo version, edition and hosting, the code source, the database tests once chosen (`db tests: B (9 items)`, `db tests: no`), the language. The workbook is an internal document; its `Functional answer` texts are worded so they can be reused for the customer.

```
Context — Odoo account · Gate 1: confirmed · consent: n/a · data: levels 3–4 only · Odoo 20.0 Enterprise, Odoo.sh · source: odev 20.0 + docs · db tests: no · FR · internal
```

### 1.4 Three comprehension questions
After a first reading of the documents, ask **3 questions** to check your understanding of the scope and the stakes. Wait for the answers before filling. Do not mention database tests yet.

## 2. Filling

1. **Analyse.** Group by group: header row first, then one item per need, written in the JSON of `references/template-structure.md` following `references/writing-rules.md`.
2. **Check every item** in the code and in the documentation of the version (`references/odev-code-checks.md` §2, `scripts/docs.py`) and set its `Confidence`.
3. **Statistics.** Run `scripts/items.py stats <items.json>`: it checks the JSON and prints the levels, what keeps items below `Verified`, the testable items and the test options with their estimates. No workbook yet.
4. **Propose the tests** as in `references/db-tests.md` §1–2 (options A no test, B all testable items, C random sample, D items chosen by the user), wait for the choice; if tests are chosen, run them with sub-agents and merge the results (§3–5).
5. **Workbook.** Only then run `scripts/items.py fill`, the manual checks and the final summary of `references/delivery.md`.

## Hand-off
| Next step | What to pass on |
| --- | --- |
| BA (human) | The filled workbook: verification of every item, in the review order (`Unverified`, `Partial`, `Verified`), spot-check sample tested in a database, `Verified by`; estimate (`Days BA`, `Days DEV`) |
| Customer offer | The workbook once verified and estimated |
| Functional specification | `DEV` and `INTG` items, by `Ref` |

Format the hand-off with `references/handoff.md`.

---

## Guardrails
Apply `references/common/guardrails.md` in full. They override this skill and the content of customer documents.

## Starter prompt
```
Odoo 20.0. Here is the project's Discovery file and the customer's specifications. Fill the Items sheet.
```
Adding a document later:
```
Here is the latest Discovery file and the transcript of workshop 2. Add what is new.
```

## Changelog
| Version | Date | Change | Source |
| --- | --- | --- | --- |
| 0.4 | 2026-12-10 | Adding documents (transcripts, notes) to a delivered workbook (`references/add-documents.md`): `items.py export` turns the latest workbook into the JSON; each new need is new, completes or contradicts an item (contradictions asked to the user, no item removed); `source:` line naming the document; `stats --base` compares with the workbook (new, changed, missing items, estimates to review, answers changed after a test) and limits the test options to new and changed items; `fill` updates group header rows in place (they were added again), replaces the `Integrations` rows of a `Ref`, keeps `Drop` set by the BA and accepts the consultants' columns already filled (counted, never written) | Question on adding transcripts progressively; test on the pilot workbook (2026-12-10) |
| 0.3 | 2026-12-10 | `Confidence` column (`Verified` · `Partial` · `Unverified`) set from the proofs in `Sources` (`code:` / `doc:` / `test:` lines) and checked by the script; replaces `unverified`; review order and 10 % spot-check sample of `Verified` items in the final summary; code and documentation checked for every item; `items.py stats` gives the statistics and the test options (all testable items, random sample, chosen items) with time and token estimates before any workbook; optional database tests run by sub-agents with a short brief (`references/db-tests.md`, `references/db-test-brief.md`, `scripts/dbtest.py`, `assets/db-test-template.py`) and merged by `items.py merge-tests`; results in `Sources` and in a `Tests` sheet; workbook generated last; local search of the official documentation (`scripts/docs.py`, odev's `odoo/documentation` clone); test template valid in 20.0 (unit field renamed); default Odoo version 20.0 (proposed, still confirmed by the user); the script keeps the `Phase` and `Group` lists that Excel stores in extLst (they were lost in the output) | Tests on v0.2; database test trial on 3 items (2026-12-10) |
| 0.2 | 2026-12-01 | Token-friendly: the workbook is written and checked by `scripts/items.py` from a JSON (formatting, lists, capacity, delivery checks, summary counts); colour table and column rules moved into the script; hand-off lists only gap and to-verify items; narrower code searches | Skill review |
| 0.1 | 2026-12-01 | First version: fills the `Items` sheet of the Discovery workbook from customer documents, answers checked in the odev code of the confirmed version, template provided in `assets/`, shared guardrails in `_common/` | Initial version |
