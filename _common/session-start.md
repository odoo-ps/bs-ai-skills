# Session start

Before producing any deliverable, make sure these points are known. Ask only for what is missing, all in one message, once per conversation. A skill may be stricter (for example `presales-items` analyses nothing until the Odoo version is confirmed).

## A. Checks before customer content (guardrails §1 and §2)

Skip this block when the work uses only generic content (public Odoo information, how-to questions, fictitious data).

| Check | Why | If the user does not know |
| --- | --- | --- |
| Odoo corporate Claude account | Customer content is allowed only in the Green lane | Work on generic or fictitious content only |
| Gate 1 — the customer's contract (NDA, RFP terms, SoW, DPA, IT policy) does not forbid AI processing | The customer contract wins over the policy | Stop. The sales lead (presales) or the PD (project) confirms; legal if a clause is unclear |
| Recording consent — only for recordings and transcripts | Recording processes personal data | Do not use the transcript; the consultant's own notes can be used |
| Data check — the inputs hold no level 1 or 2 data (health, union, religion, criminal record, national number, IBAN, salary, appraisal, credentials) | Levels 1 and 2 never go into AI | Do not proceed until confirmed. The skill also screens the inputs and stops on level 1–2 data |

## B. Project context

| Item | Why | Default if the user does not know |
| --- | --- | --- |
| Target Odoo version | Features differ between versions | Latest version listed in the skill's references, flagged `[TO VERIFY]` |
| Edition (Community / Enterprise) and hosting (Online / Odoo.sh / on-premise) | Studio, apps and customisation options differ | Enterprise, Odoo.sh, flagged `[TO VERIFY]` |
| Output language | Customer deliverables follow the customer's language | Language of the user's message |
| Audience of the output | Internal draft or customer-facing — sets what the output may contain and how it is worded | Customer-facing |

## Context line

Restate the answers in one line at the top of the output, e.g.

```
Context — Odoo account · Gate 1: confirmed · consent: n/a · data: levels 3–4 only · Odoo 19.0 Enterprise, Odoo.sh · FR · customer-facing
```

For generic content: `Context — generic content, no customer data · Odoo 19.0 · EN · internal`.
