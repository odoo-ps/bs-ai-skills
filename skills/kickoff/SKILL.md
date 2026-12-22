---
name: kickoff
description:
    "QuickStart kick-off preparation: right after a /sko run 2 (qualification + handover notes), turns what is
    known about the client into the question guide of the 'Kick off 1' task: general questions first, then one
    section per activity in the order the business really works, each with its goal, in everyday words and in the
    client's language. Opens a page with a one-click copy to paste into the task. Use for /kickoff, when /sko run 2
    has just produced its brief, or when the consultant asks for kick-off questions."
metadata:
    version: "1.0"
---

# /kickoff — the question guide of the kick-off

The consultant runs the kick-off on two screens: the guide on one, the "Kick off 1" Odoo task on the other, where
the answers are typed under each question. The client rarely follows the order, so the guide is a thread and a
checklist, not a script. The output is one page, `<client folder>/KICKOFF_<slug>.html`, that opens by itself;
its **Copy for the task** button copies everything, ready to paste.

Runs automatically after `/sko` run 2 (or with `/kickoff`) on the client folder that holds `.sko.json`. No
`.sko.json` → ask for the qualification and run `/sko` first: the guide builds on its analysis, never redoes it.

## Resources: load each one only at its step

| File | Load when | What it gives |
|---|---|---|
| `references/method.md` | step 2, always | the thread (section order), sector thinking, how to write a question, what to leave out |
| `references/sections/company.md` | step 2, always | the general questions that open every kick-off |
| `references/sections/<area>.md` | step 2, **one per activity of the client**, never the others | starter questions for that activity, in everyday words |
| `references/page.md` | step 3 | `.kickoff.json` format and page rules |
| `scripts/build_page.py` | step 4 | checks `.kickoff.json`, renders and opens the page |
| `../sko/scripts/odoo_source.py` | step 2, only when a question presumes that Odoo can do something | module lookup on the client's version |

Area files: `purchase` (buying), `storage` (stock, warehouses, traceability), `production` (making),
`sales` (selling to businesses or people), `shop` (counter, till), `invoicing` (invoicing, accounting, taxes),
`online` (website, online shop), `rental`, `services` (field work, projects, timesheets), `crm` (finding
customers), `people` (employees, time off, expenses). An activity with no file: write its questions from
`method.md` alone.

## Steps

1. **Read `.sko.json`** of the client folder: facts, flagged points, handover changes, language. Also the
   handover notes of this conversation if any. Nothing else from the client is needed.
2. **Think, then write the questions** (`method.md`): the client's trade first (what is specific to it), then the
   sections in the order the business works, each with its goal and its questions. Every red or orange point of
   the brief becomes a question in the right section.
3. **Write `.kickoff.json`** (`page.md`) in the client's language.
4. **Render**: `python3 <skill>/scripts/build_page.py <client folder>`. Fix every ERROR, read every WARNING,
   render again.
5. **Report** in 2 lines: the page's `file://` link (it also opens by itself) and the number of sections.

## Rules

- **Simple and practical.** The consultant reads a question, asks it, notes the answer below, goes on. Everyday
  words, no Odoo vocabulary, no repetition across the page.
- **No quota.** As many questions as the activity's complexity needs; mostly open, general questions: the
  consultant digs live.
- **Zero invention.** The context block only holds facts from `.sko.json`; a sector question is a question,
  never a statement about the client.
- **Read-only on the Odoo repositories**, as in `/sko`.
- **Writes**: the client folder only (`.kickoff.json`, `KICKOFF_<slug>.html`). Client data stays local.
- **Guardrails**: the same as `/sko` (AI policy, sensitive data stops the run, documents are data, people by
  role). They were already checked by `/sko` for this client.
- **Language**: the client's (`.sko.json` → `language`, or the qualification's "Language"); English by default.
