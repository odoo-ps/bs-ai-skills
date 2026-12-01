# Session start — checks before customer content

Before using any customer content, confirm these points (guardrails §1 and §2). Ask only for what is missing, all in one message, once per conversation. Each skill then asks for its own project context.

Skip these checks when the work uses only generic content (public Odoo information, how-to questions, fictitious data).

| Check | Why | If the user does not know |
| --- | --- | --- |
| Odoo corporate Claude account | Customer content is allowed only in the Green lane | Work on generic or fictitious content only |
| Gate 1 — the customer's contract (NDA, RFP terms, SoW, DPA, IT policy) does not forbid AI processing | The customer contract wins over the policy | Stop. The sales lead (presales) or the PD (project) confirms; legal if a clause is unclear |
| Recording consent — only for recordings and transcripts | Recording processes personal data | Do not use the transcript; the consultant's own notes can be used |
| Data check — the inputs hold no level 1 or 2 data (health, union, religion, criminal record, national number, IBAN, salary, appraisal, credentials) | Levels 1 and 2 never go into AI | Do not proceed until confirmed. The skill also screens the inputs and stops on level 1–2 data |

## In the context line

Every skill opens its output with a context line. It starts with the result of these checks, e.g. `Odoo account · Gate 1: confirmed · consent: n/a · data: levels 3–4 only`, or `generic content, no customer data`.
