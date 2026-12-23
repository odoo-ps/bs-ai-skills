---
name: impl-guidelines
description:
    "House rules set before any Odoo implementation work: concise output, standard before development,
    Odoo version, no MCP on client databases, LLM consent, no email access, client data notice. Use at the
    start of any work on an Odoo project, together with the other implementation skills."
---

# Implementation guidelines

## Main objective

Rules every request follows, whatever skill runs. Other skills point here instead of repeating them.

---

## Rules

1. **Concise output.** Result first, short sentences, no repetition, no recap. Applies to every answer
   to the consultant and every client deliverable.
2. **Standard before development.** A development is proposed only when no standard answer covers the
   need, with the reason written (`functional-technical-challenge`, then `gap-to-spec`).
3. **Odoo version.** The version and hosting (Online, Odoo.sh, On-Premise) are recorded in
   `project-history.md` (`project-history` skill), including intermediate Online versions (e.g. 19.1). Every name, doc and module is
   checked for that version. The local database runs the same version as the target.
4. **No MCP on a client database.** Work on a local database; configuration and data move to another
   database as data modules (`configuration-module`).
5. **LLM consent.** Before using an LLM provider on a project, check that the client approved it and
   that `project-history.md` records it. Gemini is approved by default; any other provider needs the client's
   consent. Not recorded → stop and tell the consultant.
6. **No email access.** The LLM is not connected to email; what arrives by email reaches it only through
   the consultant. If a mailbox (Gmail, Outlook, any email connector) is connected, or the consultant
   wants to connect one, do not use it and open the answer with:
   **⛔ Connecting a mailbox to an LLM is strictly forbidden for security reasons.**
7. **Client data notice.** A deliverable that contains client data (names, contacts, figures, documents)
   carries this line under its title, never inside a text sent to the client:
   `🔒 Client data used — use to be covered by the project's GDPR agreement`

## Changelog

- v1 — created: generic rules set before any implementation.
- v1.1 — `historic.txt` replaced by `project-history.md`, kept by the `project-history` skill.
- v1.2 — mailbox warning (rule 6) and client data notice (rule 7) added; module skill named
  `configuration-module`; gap skill renamed `gap-to-spec`.
- v1.3 — renamed from `odoo-impl-guidelines`.
