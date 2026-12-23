# Writing a good SOP

Standards gathered from common SOP practice, applied to procedures performed in Odoo.

## Before writing

* **Start from the outcome.** Write in one sentence what the procedure achieves and why it matters; if
  the purpose is vague, the steps will be vague too.
* **Know the reader.** An SOP is written for the role that performs it (warehouse operator, accountant),
  at their level, in plain language, not for the consultant.
* **Set the boundaries**: the trigger that starts the procedure, the end state that finishes it, what is
  covered and what is not, and the other procedures it hands over to.
* **Name the roles**: who performs, who approves, who is informed. Every step has one owner.

## Choose the format per SOP

| Format | Use it when |
|---|---|
| Step-by-step | The task is linear and routine (create a quotation, validate a receipt) |
| Hierarchical | Steps need sub-steps or extra detail (month-end closing, inventory count) |
| Decision table / flowchart | The next step depends on a condition ("if the quality check fails…"). More than two if/then branches in a step-by-step SOP is the signal to switch |
| Checklist | A quick reference for a task the reader already knows, or a compliance check |

Formats can be combined: a hierarchical SOP with one decision table for the step that branches.

## Writing the steps

* **Active voice, present tense, imperative**: "Click **Validate**", not "The receipt should be
  validated".
* **One action per step**, numbered, in the exact order it happens in Odoo.
* **Exact interface names in bold**, as the user sees them in their language: menus as
  **App ‣ Menu ‣ Sub-menu**, buttons, fields, statuses.
* **Say what the user should see** after an important step (a status, a new document, a message), so
  they know it worked.
* **Warnings before the step** they apply to, not after: ⚠️ for irreversible actions or legal impact.
* **Exceptions in their own section**, as "If … then …", for every exception the user story or the
  decisions mention.
* **Short**: a procedure the reader can follow on one screen beside Odoo. Background goes in the purpose,
  not in the steps.
* **Define the terms and acronyms** the reader may not know (FEFO, back-order, landed costs).

## Control and maintenance

* Each SOP carries an **ID, a version, an owner (role), an approver, an effective date and a review
  date** (default: one year), and a **revision history**.
* Include the **records or proofs** the procedure leaves (the validated document, the attached file),
  when an auditor or a manager needs them.
* Link the **related SOPs** (previous and next procedure in the flow).
* Before delivery, the SOP should be **tested by someone who did not write it**: suggest that the key user
  runs it once in the test database; the testing stories of the flow (`testing-stories`) are a
  good check.
* After delivery, the client owns the SOP: updates are made in Knowledge, where the version history keeps
  track of them.
