# Method: a business analyst's thread

The kick-off is where the whole flow is understood; budget, phasing and planning are built on it. The guide
makes sure the consultant follows a clear thread and misses nothing, while letting the client talk.

## 1. Think about the trade first

Before writing a question, list for yourself what is specific to this client's trade and could change how the
project is set up. Ask yourself:
- **The product**: what is it physically, how is it made or delivered, does it expire, is it numbered, does it
  come back (returnables, rentals, repairs)?
- **The rules of the trade**: duties and taxes, certifications, mandatory traceability, age or licence checks,
  documents that must follow the product.
- **The rhythm**: seasons, events, peaks, long or short cycles.
- **The money**: how prices are set (per customer, per period, per weight, linked to a market price), deposits,
  subscriptions, payment timing.
- **The after-sale**: returns, warranty, maintenance, recalls.

Examples of what this gives: a watchmaker → each watch and movement numbered, repairs, watches left with
retailers, certificates; aviation → part-by-part traceability, approvals, documents travelling with each part,
shelf life; a brewery → excise, kegs that come back, batch recall, best-before dates, brewing losses.
Each finding becomes a plain question in the right section. Never assert it: the client knows the trade.

When a question only makes sense if Odoo can do something (e.g. best-before dates, by-products), check it on the
client's version first with `../sko/scripts/odoo_source.py`; drop the question if it cannot.

## 2. The thread: follow the path of what the client sells

1. **The company** — always first: who they are, what hurts, why now, who uses and who decides, one company or
   several, who prepares the data. Questions from `sections/company.md`.
2. **One section per activity, in the order things physically happen**, not in the order of the sold apps:
   - makes and sells: buying → storage → production → selling (each channel apart: businesses, counter,
     online) → invoicing and accounting;
   - trading: buying → storage → selling → delivery → invoicing;
   - services: finding customers → selling → planning → doing the work → invoicing;
   - rental: booking → going out → coming back → checking → invoicing.
3. **Invoicing and accounting last** of the live chain: everything before feeds it.
4. **Later phases at the end**, titled with "(phase 2)".
5. **Planning** (phases, needs, hours, deadlines) is added by the page itself: never write it.

Title each section with the everyday name of the activity ("Selling to bars and restaurants", "The taproom"),
not the app name. Number the sections.

## 3. Each section

- **Goal**: one line, what the consultant must leave with ("know how a brew runs", "decide what must be
  traceable").
- **Open with the flow when there is one**: "Walk me through…" / "Racontez-moi…", from the trigger to the end
  (a sale, a brew, an order). A section that is not a flow (storage, invoicing) starts with its most important
  question.
- **Then the questions to dig**, the most important first: the ones whose answer changes the set-up, the budget or
  the phasing come before the details.
- **Red and orange points of the `/sko` brief** become questions here, in plain words; an app the client could use but
  that is not in the quote is a suggestion, asked last in its section ("… (not in the quote)").

## 4. Writing a question

- Everyday words, as the client speaks: "How does your accountant value your stock?" not "stock valuation";
  "What must you be able to trace if a beer has a problem?" not "lot tracking"; "the software" not module names.
- One question, one topic; two short sub-questions at most when they go together.
- Short: it is read in one glance during the call.
- Uses what is known: "Still the same four suppliers?" rather than "How many suppliers?".
- **No repetition**: a topic is asked once on the whole page, in the section where it belongs; a fact in the
  "What we already know" block is not asked again.
- Never explain Odoo, never propose a solution, never mention hours, risks or the salesperson.

## 5. What we already know (bottom of the page)

The page starts with the questions still to ask. What is already known goes in one block at the **bottom**, "What
we already know (not asked again)": what the client does, the priorities, what the sales qualification and the
handover settled, from `.sko.json`. Short lines, one fact each. Nothing in it is asked again above.
