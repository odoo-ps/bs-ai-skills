# Decision record

Plain text (Markdown syntax is fine), in the client's language.

## Structure

```
# <Client> — Implementation decisions
Odoo <version> · <hosting> · Live since <date> · Last updated <date>

## Scope
What is in production, per phase; what was left out and the reason, stated neutrally.

## Decisions by business flow
### <Flow, e.g. Purchase to receipt>
- <Decision>. <Why: the business need, the rule or constraint, the advantage of this choice.>
  Configuration: <where it lives in Odoo>. Since <date>.

## Customisations and developments
<Name> — what it does — why the standard was not enough — where it is documented.

## Data
What was imported, from which source, as of which cut-off date.

## Where to find more
Knowledge articles per flow, user guides.
```

## Writing rules

* **Only the final decision.** Not what it replaced, not the options considered, not how long it took. If
  the past still matters to understand the system, state the fact: "Products created before <date> use …".
* **"It was decided to … because …"** Impersonal, with the business reason. Never "the consultant
  decided", "the client refused", "after long discussions": nobody is credited or blamed.
* **The reason stands on its own** for a reader who was in no meeting. "Because it was asked" is not a
  reason.
* **Nothing internal**: budget, hours, overruns, commercial discussions, delays, disagreements, opinions,
  failed tests, rework, open doubts, `D-nn` numbers.
* **Nothing that could start an argument.** Read each line as the client's director would. If the fact
  still matters, phrase it neutrally or move it to the handover note.
