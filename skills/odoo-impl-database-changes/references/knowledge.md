# Knowledge documentation

## Structure

* One parent article per project, e.g. "Odoo configuration", with one child article per business flow
  ("Purchase to receipt", "Order to delivery", "Returns"…), plus one child "Settings and master data".
* Written in the **client's language**: the articles are the client's documentation after go-live.

## Content of a flow article

* **Purpose**: what the flow is for, in two sentences.
* **Steps**: who does what, on which document, in which app, in order; the step names the client uses.
* **Configuration behind it**: settings, operation types, routes, rules, quality points, approval rules,
  with their values. This is what lets the next consultant understand why the flow behaves as it does.
* **Exceptions**: what to do on a return, a cancellation, a failed check.
* **History**: date — change — reason (decision and its source).

## Update rules

* Planned in the change plan, so covered by the same approval.
* Updated in the same session as the change: an article written "later" is never written.
* Append to the history; do not rewrite past entries.
* When the change was made in test, say so in the history line, and update it again when redone in
  production.
