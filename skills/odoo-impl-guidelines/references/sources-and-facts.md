# Sources and facts

## Facts come from a source

* The sources of a project are: the vendor task and handover, meeting transcripts and notes, documents
  sent by the client, the project file, and what the consultant says in the conversation.
* What is in none of them is not a fact. Write it as an **assumption to validate** or a **question**,
  and say who must answer it.
* Never fill a gap with what "clients usually do". Industry knowledge is useful to ask better questions,
  not to answer them on the client's behalf.
* A decision is recorded with its date, its source (which meeting, which document) and **its business
  reason**, so that a later contradiction can be traced and the end-of-project decision record
  (`odoo-impl-project-handover`) can explain it without the history.

## Transcripts are noisy

Automatic transcripts (Teams, Google Meet, AI notes) misspell product names and Odoo terms, merge
speakers and cut sentences.

* Correct silently the obvious errors on Odoo vocabulary and product names (a phonetic spelling of
  "Odoo", a feature name split in two).
* Do **not** correct what changes the meaning: a figure, a date, a name, a yes/no. When such a passage
  is ambiguous, quote it and flag it instead of guessing.
* AI meeting notes are a summary, not a record: a decision that appears only in the notes and not in
  the discussion is flagged as "to confirm".

## Contradictions are surfaced

* When two sources disagree (a document says one thing, a workshop another), never pick one silently.
  Put both, with their dates and sources, in the open questions of the project file, and name who
  decides.
* When the client reverses a decision already taken, record the new decision, keep the old one visible
  as "replaced on <date>", and check the impact on configuration, tests, data files and budget. A
  reversed decision after validation is a scope change (`odoo-impl-budget`).
