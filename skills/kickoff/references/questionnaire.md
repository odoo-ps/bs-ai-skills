# Kick-off questionnaire

**One Excel file for the whole kick-off**: `kickoff-questionnaire.xlsx`. It holds the questions before the meeting and
the answers after it. Do not write a separate analysis file: status, missing answers, tricky points and documents to
receive all go in this file. It is a guide for the consultant, not a form for the client.

| Sheet | Content |
|---|---|
| Overview | Count of answered and missing questions per section, blocking points left, what we know of the company with its source |
| Questions | One line per question: what we already know, blocks the phasing or not, status, answer, more information, who answers, by when, source |
| Follow-up | Tricky points with the standard way out, documents the client must send, scope remarks |

## Before the meeting

```bash
python3 scripts/questionnaire.py build questions.json kickoff-questionnaire.xlsx
```

```json
{
  "client": "Acme", "language": "en",
  "facts": [{"text": "12 people, 15 recipes, one site", "source": "Sales task"}],
  "sections": [
    {"title": "The company", "questions": [
      "What costs you the most time today?",
      {"question": "When must you be live?", "blocking": true, "known": "Before the summer", "who": "Owner"}
    ]}
  ]
}
```

Sections, in this order, dropping what does not apply:

1. **Company and organisation**: who does what, users at launch and later, entities, sites.
2. **Current tools and data**: today's system, data to migrate, who prepares it; Odoo version, hosting and plan
   (Standard or Custom) if not known; which LLM providers the client agrees to besides Gemini.
3. **One section per business flow sold**, in the order things happen, not in app order.
4. **Priorities, pain points and deadlines**: what must work on day one, what drives the date.
5. **Legal and local constraints**: traceability, retention, mandatory documents, tax and e-invoicing.
6. **Project organisation on the client side**: who decides, who validates, who tests, time per week.

Rules for the questions:

* In the client's words: [question-starters.md](question-starters.md).
* What is already known goes in `known`, to confirm. The client is never asked what they already told us.
* Open questions first, closed ones to settle a choice. One question asks one thing.
* `blocking`: without the answer, phases, hours or go-live cannot be planned honestly.
* What fits in the meeting: ten good questions per flow rather than thirty generic ones.

## After the meeting, and after every new answer

```bash
python3 scripts/questionnaire.py update answers.json kickoff-questionnaire.xlsx
```

```json
{
  "source": "Kick-off 2027-01-12",
  "answers": {
    "1.1": "Orders taken by phone",
    "1.2": {"status": "partial", "answer": "June", "info": "Year to confirm", "who": "Owner", "due": "2027-01-20"},
    "3.4": {"status": "skipped", "info": "Not relevant, said the consultant"}
  },
  "new_questions": [{"section": 2, "question": "Who pays the keg deposit?", "blocking": true, "who": "Accountant"}],
  "facts": ["They rent kegs to bars"],
  "follow_up": [
    {"type": "tricky", "text": "Excise per degree", "way_out": "Monthly report — unverified", "who": "Consultant"},
    {"type": "document", "text": "The 15 recipe sheets, with quantities", "who": "Brewer", "due": "2027-01-22"}
  ]
}
```

| Status | When |
|---|---|
| `answered` | good enough to plan or configure, even if it came up elsewhere in the meeting |
| `partial` | an answer that is not enough; `info` says what is missing |
| `missing` | no answer. Questions left "to ask" become missing (`"keep_to_ask": true` when the meeting continues later) |
| `skipped` | set aside, by the consultant only |

* **Use everything the client said**, not only the direct answers: extra details go in `info`, new subjects become
  `new_questions` or `facts`. An unclear figure, date or name is quoted, not guessed.
* **Tricky points** are checked in the source or the docs before they are called a problem
  (`functional-technical-challenge`), and come with the standard way out.
* **Nothing is erased**: a new answer goes under the old one, with its source. Close a follow-up line by sending the
  same text with `"done": true`.
* No questionnaire was made → build it from the flows sold, then update it with the notes.
* The script prints what still blocks: use it for the phasing ([roadmap.md](roadmap.md)) and the next agenda.
* A flow under-sold or a deadline that does not fit the hours: tell the consultant in the chat, not in the file.

No Python or no `openpyxl` here? Make the same three sheets with your own Excel tool.
