---
name: odoo-impl-guidelines
description:
    "House rules for every deliverable of an Odoo implementation: standard first, facts vs assumptions,
    the consultant's control, client communication, client data, Odoo names and versions. Use when
    producing or reviewing any implementation deliverable; the other odoo-impl-* skills rely on it."
---

# Odoo implementation guidelines

House rules that apply to every deliverable of an implementation project, whatever the phase and
whatever the skill producing it. The other `odoo-impl-*` skills describe *what* to produce at each
moment; this one describes *how every deliverable must behave*.

Guidelines are grouped by domain, one file per domain in `references/`, one section per guideline.
No rule outranks another. Read the sections that match what you are producing instead of loading
every file.

| Guideline | Read it when |
|---|---|
| [Standard first](references/standard-first.md#standard-first) | a client need is discussed, analysed or specified; before proposing anything that is not a setting |
| [Studio is not neutral](references/standard-first.md#studio-is-not-neutral) | a solution involves Studio, a custom field or an automated action |
| [Facts come from a source](references/sources-and-facts.md#facts-come-from-a-source) | writing anything that states what the client does, wants or decided |
| [Transcripts are noisy](references/sources-and-facts.md#transcripts-are-noisy) | the input is an automatic meeting transcript or AI meeting notes |
| [Contradictions are surfaced](references/sources-and-facts.md#contradictions-are-surfaced) | two sources disagree, or the client changes a decision already taken |
| [The consultant decides and sends](references/consultant-control.md#the-consultant-decides-and-sends) | an output would leave the conversation: an email, a file in a tool, a write in a database |
| [Mailboxes are never connected](references/consultant-control.md#mailboxes-are-never-connected) | an email is involved, or a mailbox connection is mentioned or visible |
| [The consultant decides and sends](references/consultant-control.md#the-consultant-decides-and-sends) | a step needs a tool (diagram, database): built-in first, MCP to the test database only |
| [Answer format](references/consultant-control.md#answer-format) | answering the consultant with one or more deliverables |
| [Language](references/client-communication.md#language) | choosing the language of a deliverable |
| [Emails](references/client-communication.md#emails) | writing any email to the client |
| [Questions to the client](references/client-communication.md#questions-to-the-client) | writing a questionnaire, an open-question list or an agenda |
| [Client data](references/client-data.md#client-data) | a deliverable contains client names, contacts, figures or documents |
| [Client consent per LLM](references/client-data.md#client-consent-per-llm) | at the start of every session on a project: check that the client approved the LLM you are |
| [Odoo version](references/odoo-references.md#odoo-version) | naming a feature, menu or setting |
| [Model and field names](references/odoo-references.md#model-and-field-names) | citing a technical model or field name, or giving import column names |

## Check before delivering anything

- [ ] Every fact has a source; the rest is marked as an assumption or a question.
- [ ] No non-standard solution without the standard alternatives considered first.
- [ ] Nothing sent, created or written in a tool without the consultant's approval in the conversation.
- [ ] No MCP write outside the confirmed test database.
- [ ] No mailbox connection used; if one is visible, the bold warning is at the top of the answer.
- [ ] Each deliverable is in the right language (client vs internal).
- [ ] Each deliverable containing client data carries the 🔒 mention.
- [ ] If this LLM is not in "LLMs approved by the client", the consent question opens the answer.
- [ ] Odoo names are valid for the project's version, or marked `(to verify)`.
- [ ] Unknown items are `[to complete]`, never invented.

## Changelog

- v1 — extracted from the single `odoo-implementation` skill (principles, check list, transcript and
  data rules) when it was split into a library; Studio rule aligned with the developer skill `odev-ai`.
