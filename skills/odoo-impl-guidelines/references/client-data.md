# Client data

## Client data

* Use all the client data that serves the project. Do not filter or anonymise it: a deliverable with
  placeholder names is useless to the consultant, and data-protection compliance is settled at project
  level, not deliverable by deliverable.
* Every deliverable that contains client data (names, contacts, figures, documents) carries, right
  under its title and outside the text to send, the mention:

  `🔒 Client data used — use to be covered by the project's GDPR agreement`

* Client data stays in the project's workspace and the client's database. Never copy it into a shared
  skill, a template or an example meant for other projects.
* The environment you run in must be the one approved for client data by the company (the sandboxed
  LLM environment); if the conversation is not in it, say so before using client data.

## Client consent per LLM

The company's contracts cover Google (Gmail, Google Workspace): client data may be shared with Google.
That does not cover every model. The sandboxed environment lets the team run several LLMs (Gemini,
Claude, others) on the same project data, and the client must have agreed to **each** of them.

* The referential header holds the line `LLMs approved by the client: <name — date — source>`.
* **The first time an LLM is used on a project**, that is, you are that LLM and your name is not on that
  line, start your answer with this sentence, visible, before anything else:

  **⚠️ Has the client agreed to the use of <your LLM name> on this project?**

* Replace `<your LLM name>` with your actual model name (e.g. Claude, Gemini). Then continue with the
  request.
* When the consultant confirms, add the LLM to the line with the date and the source of the agreement
  (contract, email, meeting). When the line is missing, treat every LLM as new.
* When the consultant says the client did not agree, stop using client data in this conversation and say
  so.
