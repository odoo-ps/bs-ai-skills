---
name: kickoff
description:
    "QuickStart kick-off, before and after the meeting. Before: right after a /sko run 2, writes the question guide of
    the 'Kick off 1' task (general questions, then one section per activity in the order the business works, in
    everyday words, English or French). After: from the KO1 notes (Gemini transcript, minutes, the filled
    task), writes the KO1 analysis (blocking and missing points, tricky set-ups, documents to prepare) and, once
    nothing blocks, the phasing slide shown to the client. Use for /kickoff, after /sko run 2, or whenever
    KO1 notes are pasted for a client prepared with /sko, or the consultant asks for the phasing. Also in
    French: 'prépare le kick-off', 'les questions du KO1', 'voici les notes du KO1', 'fais le phasing'."
metadata:
    version: "2.5"
---

# /kickoff — from the question guide to the phasing

The consultant runs the kick-off on two screens: the guide on one, the "Kick off 1" Odoo task on the other. After the
meeting, the notes come back; the gaps are closed one by one until a phasing can be shown to the client.

| Stage | Trigger | Writes in the client folder |
|---|---|---|
| Guide | right after `/sko` run 2, or `/kickoff` | `.kickoff.json` → `KICKOFF_<slug>.html` (copy button for the task) |
| Analysis | KO1 notes pasted or dropped (folder holds `.kickoff.json`); again with every new answer | `.ko1.json` → `KO1_<slug>.html` |
| Phasing | automatically once `status` says `final`; on request ("phasing", "a first draft") even before | `.phasing.json` → `PHASING_<slug>.html` + `.pdf` |

Pick the stage from the folder and the input, never ask: no `.kickoff.json` → guide; notes or answers → analysis
(then phasing if nothing blocks); no `.sko.json` at all → ask for the qualification and run `/sko` first.

## Resources: load each one only at its stage

| File | Load when | What it gives |
|---|---|---|
| `references/method.md` | guide, always | the thread (section order), sector thinking, how to write a question |
| `references/sections/company.md` | guide, always | the general questions that open every kick-off |
| `references/sections/<area>.md` | guide, **one per activity of the client** | starter questions in everyday words |
| `references/page.md` | guide | `.kickoff.json` format |
| `references/analysis.md` | analysis | reading the notes question by question, blocking vs missing, tricky points, documents, `.ko1.json` |
| `references/phasing.md` | phasing | phase rules, hours, months, `.phasing.json` |
| `../sko/references/estimate.md` | phasing | the hours grid with margins |
| `../sko/scripts/odoo_source.py` | any stage, only when a point presumes Odoo can do something | module lookup on the client's version |
| `scripts/render.py` | every stage | checks and renders: `guide`, `analysis`, `phasing`, `status` |

Area files: `purchase`, `storage`, `production`, `sales`, `shop`, `invoicing`, `online`, `rental`, `services`,
`crm`, `people`. An activity with no file: write its questions from `method.md` alone.

The JSON formats are written in these references: never read the scripts' code to find them.

## Steps

1. **Read** `.sko.json` (facts, flagged points, language) and, after the KO1, `.kickoff.json`, `.ko1.json` if any,
   and the notes. Nothing else from the client is needed.
2. **Write** the JSON of the stage, following its reference, in the language of the rules below.
3. **Render**: `python3 <skill>/scripts/render.py <guide|analysis|phasing> <client folder>`. Fix every ERROR, read
   every WARNING, render again. Nothing opens while you fix. At the very end of the prompt, render **only the last
   document** once more with `--open`: the guide (after `/sko` run 2), or the phasing when it follows the analysis,
   else the analysis.
4. **After an analysis**, `render.py status <client folder>`: `final` → write `.phasing.json` and render the phasing
   now, without asking; `provisional only` → stop, unless the consultant asked for the phasing (it then carries the
   PROVISIONAL banner by itself).
   A final phasing is the input of `/demo`, which builds the test database of each phase.
5. **Report** in 2–3 lines: what was opened, the coverage, what blocks, and the `file://` links of the other
   documents of the prompt (the sko PDF after run 2, the analysis next to the phasing).

## Rules

- **Simple and practical.** Everyday words, no Odoo vocabulary in the guide, no repetition across a document.
- **The renderer decides what the model must not**: coverage is computed from every question's status, phases are
  named `Phase 1, 2…`, project management has a fixed label and comes first, the PROVISIONAL banner follows the open
  blocking points. Never work around a check.
- **Zero invention.** A point rests on the qualification, the notes or the code; a deduction is a question.
- **The phasing is shown to the client**: nothing internal on it (risks, salesperson, hours of a single point).
- **Read-only on the Odoo repositories**, as in `/sko`. **Writes**: the client folder only. Client data stays local.
- **Guardrails**: the same as `/sko`, already checked for this client.
- **One window per prompt.** Only the last document of the prompt opens, once, at the end; the others are
  given as their `file://` links. Never `--open` on an intermediate render, never `xdg-open` by hand (the
  scripts refuse to open the same document twice in 10 minutes anyway).
- **Language**: English by default; French when what the consultant gives is in French (`.sko.json` language, KO1 notes) or when they ask for it.

## Changelog

- 2.5 — faster: the JSON formats are in the references, never read in the scripts' code.
- 2.4 — one window per prompt: only the last document opens; the same page never opens twice.
- 2.3 — the alias domain question is always in the guide, and recalled after the KO1 when it has no answer; the copy button keeps the colours and
  sizes once pasted in Odoo (script shared with `sko`).
- 2.2 — an app not in the quote is a suggestion, never a blocking point.
- 2.1 — the guide starts with the questions still to ask; what is already known moves to the bottom;
  documents open once, at the end (`--open`); French trigger phrases.
- 2.0 — after the KO1: analysis of the notes (coverage per question, blocking and missing points, tricky set-ups,
  documents) and the phasing slide (Gantt, project management first, hours vs pack, automatic PROVISIONAL banner,
  edit mode and PDF); one renderer for the three documents, unit tests.
- 1.0 — the kick-off question guide, after `/sko` run 2.
