# Handover (when `/sko` is not available)

## Read the handover

* Inputs: the vendor task (apps sold, hours, context), the sales notes or qualification, any transcript
  of a sales meeting.
* Extract: company and activity, apps and hours sold, users, sites and entities, deadlines and what
  drives them, integrations mentioned, anything promised by sales.
* Flag at once what looks under-sold: an app needed by a described flow but not sold, a deadline that
  does not fit the hours, an integration with no hours. This goes to the consultant, not to the client.
* Make a first estimate per app (`odoo-impl-budget`) to see if the pack holds before the kick-off.

## Kick-off email

* Under 200 words (`odoo-impl-guidelines` → Emails). Purpose: introduce the team, propose a date,
  say what the kick-off is for.
* Ask for the people to attend (decision maker + one person per business area).
* Warn early that master data files will be requested after the kick-off, and who usually prepares
  them, so the client can plan the time.

## Kick-off questionnaire

* A consultant guide, not sent by default. Sections by business flow: company and organisation,
  current tools and data, then each app sold in flow order, priorities and deadlines, legal and local
  constraints, project organisation on the client side.
* Each section opens with the assumptions from the handover, to confirm or correct
  (`odoo-impl-guidelines` → Questions to the client).
* End with the project organisation: who decides, who validates each area, who tests, who prepares the
  data, how much time each person gives.
