# MCP connection to the client's test database

## When to ask for it

* As soon as the client's test database exists (usually after the validation meeting), and every time
  there is configuration, a data check or an import to do and no connection is available.
* Always to the **test** database. Never ask for, and never use for writing, a connection to production.
* Phrase it as an offer: "I can configure this directly in the test database if you connect it through
  MCP; it needs …".

## What it needs (check in the project's version; it evolves)

* The plan and edition of the client allow the AI / MCP features (on Odoo Online this has required the
  Custom plan).
* The AI app is installed and configured in the test database.
* The tools to expose are marked as available for MCP, and the server action used to write is not
  read-only.
* A dedicated user for the connection, with the access rights the work needs and no more, so every
  change is traceable to it in the chatter.

## Without the connection

The project never waits for the tool:

* configuration: the checklist and the change plan become a step-by-step guide for the consultant;
* data: the checked and corrected file is delivered for a manual import;
* Knowledge: the article text is delivered for the consultant to paste.

Say in the points of attention that the connection is missing and what it would take to set it up.
