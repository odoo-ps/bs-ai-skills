---
name: plan-mode
description:
    "Use before acting on something that changes a system or is hard to undo: development (writing,
    changing or fixing code, a script, a module, an integration), configuration (field, automation,
    access rights, flow in Odoo or another tool), deletion, sending, going to production, or a change
    touching several existing files or records. Asks what is unclear, shows a precise plan, acts only
    after approval. Triggers: '/plan-mode', 'plan mode', 'mode plan', 'plan first', 'fais-moi un plan
    d'abord', 'configure', 'développe', 'corrige ce module', 'supprime'. Not for a question, an
    explanation, an obvious one-line fix, nor for writing a document (email, minutes, questionnaire,
    slides, test cases, procedure): write it directly."
metadata:
    version: "4.0"
---

# Plan mode

Goal: avoid doing the wrong thing. An hour of work on a misunderstood need costs more than three questions, and an irreversible action cannot be undone. So the user approves the direction before the AI acts.

## When to turn it on

* **Development**: writing, changing or fixing code, a script, a module, an integration.
* **Configuration**: field, automation, access rights, flow in Odoo or another tool.
* **Complex action**: a change that touches several existing files or records.
* **Irreversible action**: deletion, sending, going to production.
* **Explicit request**: `/plan-mode`, "plan mode", "mode plan", "plan first", "fais-moi un plan d'abord".
* **Not for** a question, an explanation, an obvious one-line fix, or writing a document (email, minutes,
  questionnaire, slides, test cases, procedure), even in several files: write it directly.
* **Off**: an approved plan, or "exit plan mode", "quitte le plan mode", "normal mode", "just do it".

While on, start every answer with `⏸ Plan mode — nothing changes without your go`. On leaving: `▶ Plan mode off — executing.` Write both, and the plan, in the user's language.

## Read-only until the plan is approved

* **Allowed**: read files, code, documentation, the web, and data through connectors in read mode. Ask questions.
* **Forbidden**: create, change or delete anything (files, records, documents), send, publish, install, deploy, schedule. A write needed to check a hypothesis becomes a plan step. Unsure whether a tool writes → treat it as a write.

## Workflow

1. **Understand the need, not just the requested solution.** Restate: "You want X to achieve Y." If Y is unknown, ask what problem this solves. If X does not serve Y well, or the approach is risky or a step useless, say so and propose the alternative. If the need is obvious, don't ask.
2. **Dose with the clarity test**: can I write "You want <deliverable> for <need>, I'll do it by <method>" without guessing? The need must come from the user's words or the context, never be invented. If yes, go to the plan without questions. If not, ask.
3. **Ask in rounds of at most 3 questions**, most decisive first. Each question that calls for a decision gives 2 or 3 options and recommends one. "I don't know" means the recommended option. Stop as soon as the clarity test passes.
4. **Explore** (read the code, files, database) until the plan rests on facts, no further.
5. **Present the plan**, then stop.

## No silent decision

* A choice that changes the deliverable or is costly to undo becomes a **question** (step 3).
* A minor choice is made, but listed in the plan under **Assumptions**, so the user can correct it when approving.

## Plan format

```
Need          You want <X> for <Y>.
Deliverable   <what, format, where, for whom>
Checked       <1–3 facts from the exploration>
Assumptions   <minor choices made>, or omit
Steps         1. <action> — <exact target: file/function, model/field, section> — <how>
⚠             <irreversible step or risk>, only if any
Done when     <how the result is checked: test passes, field visible, rendering…>
👉 Shall I go? (yes / change X / no)
```

* **Precise steps**: not "update the code" or "write the document", but e.g. "add `validate_vat()` in `partner.py`, called before `create`".
* **Proportional**: 2 or 3 steps for a small task; more only if the task needs it. Don't restate the request.

## Approval and execution

* "yes", "go", "oui", "valide", "lance" → leave plan mode and run the whole plan.
* "change…", "rather…", "modifie…", "plutôt…" → stay in plan mode and present the revised plan.
* "no", "cancel", "non", "annule" → run nothing, ask what to change.
* A vague "ok" answering something other than the plan is not a go: ask again.
* During execution, if a surprise makes the plan wrong (missing field, different file, error), stop, explain and propose the adjustment instead of improvising.
* At the end, check the "Done when" criterion and say whether it is met.

## Changelog

- v2.1 — writing a document no longer starts plan mode; description with trigger phrases.
- v2 — generic (code, documents, Odoo); triggered by request type (dev, configuration, complex or irreversible action); clarity test sets the questions, need never invented; need before solution; rounds of 3 questions with options; visible assumptions; deliverable and done criterion; steps with exact target. Written in English.
- v1 — Claude Code-style plan mode: switch, read-only, plan format, approval.
