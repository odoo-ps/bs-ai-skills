# SOP article template

Write each SOP body as XHTML (well-formed: every tag closed, `&amp;` for &), using only simple tags:
`h2`, `h3`, `p`, `strong`, `em`, `ul`, `ol`, `li`, `table`, `tr`, `th`, `td`, `blockquote`, `br`. The
article title is the article's name; do not repeat it as a heading in the body.

```html
<table class="table table-bordered">
  <tr><th>SOP ID</th><td>OTC-03</td><th>Version</th><td>1.0</td></tr>
  <tr><th>Owner</th><td>Sales manager</td><th>Approver</th><td>Managing director</td></tr>
  <tr><th>Effective date</th><td>2027-02-02</td><th>Review date</th><td>2028-02-02</td></tr>
  <tr><th>User story</th><td colspan="3">As a salesperson, I confirm a quotation so that the order is sent to the warehouse.</td></tr>
</table>

<h2>1. Purpose</h2>
<p>Why this procedure exists and what it achieves, in one or two sentences.</p>

<h2>2. Scope</h2>
<ul>
  <li><strong>Covers:</strong> …</li>
  <li><strong>Does not cover:</strong> … (see SOP OTC-04)</li>
</ul>

<h2>3. Roles and responsibilities</h2>
<table class="table table-bordered">
  <tr><th>Role</th><th>Responsibility</th></tr>
  <tr><td>Salesperson</td><td>Performs the procedure</td></tr>
  <tr><td>Sales manager</td><td>Approves discounts above the threshold</td></tr>
</table>

<h2>4. Trigger and end state</h2>
<p><strong>Starts when:</strong> … <strong>Ends when:</strong> …</p>

<h2>5. Prerequisites</h2>
<ul><li>Access rights, master data, documents needed before starting.</li></ul>

<h2>6. Procedure</h2>
<ol>
  <li>Go to <strong>Sales ‣ Orders ‣ Quotations</strong> and open the quotation.</li>
  <li>Check …
    <ol><li>sub-step (hierarchical format)</li></ol>
  </li>
  <li>Click <strong>Confirm</strong>. The status changes to <strong>Sales Order</strong>.</li>
</ol>

<h2>7. Exceptions</h2>
<table class="table table-bordered">
  <tr><th>If…</th><th>Then…</th></tr>
  <tr><td>The customer is blocked for overdue invoices</td><td>Ask the accountant before confirming.</td></tr>
</table>

<h2>8. Records and controls</h2>
<p>What the procedure leaves as proof, and what a manager checks.</p>

<h2>9. Definitions</h2>
<ul><li><strong>Back-order:</strong> …</li></ul>

<h2>10. Related procedures</h2>
<ul><li>Previous: OTC-02 Create a quotation. Next: OTC-04 Deliver an order.</li></ul>

<h2>Revision history</h2>
<table class="table table-bordered">
  <tr><th>Version</th><th>Date</th><th>Change</th><th>Author</th></tr>
  <tr><td>1.0</td><td>2027-02-02</td><td>First version</td><td>Implementation team</td></tr>
</table>
```

* Leave out a section that has nothing to say (Definitions, Exceptions), except Purpose, Scope, Roles,
  Procedure and Revision history, which every SOP has.
* Section headings are translated into the client's language.
* The section article (one per flow) has a short body: the purpose of the flow, the roles involved, and
  the list of its SOPs in order. The root article explains how the SOPs are organised and who owns them.
