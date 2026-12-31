# Phasing, budget and timeline

## Phasing

* A phase goes live on its own: it delivers a flow the client uses for real, end to end ("From quote to
  sale", "From sale to cash", "Logistics"). A phase that only "configures an app" is not a phase.
* Order phases by dependency first (accounting before flows that post in it; products and stock before
  selling from stock), then by what the client needs first (legal deadline, first goods, first sales).
* Phase 1 is the smallest set that meets the first hard deadline.
* Put the "nice to have" items in their own last block, so the client sees them and sees they come last.
* Phase 1 includes the data import it needs: contacts, products, stock (`data-import`).
* List what is out of scope under the phasing, explicitly.

## Budget

* Hours per phase, kick-off included, with the **buffer shown separately** (default 15 %).
* The total is compared with the hours sold. When it does not fit, say it first to the consultant with
  two or three options (move a flow to a later phase, simplify, complementary pack). Never shrink an
  estimate to make it fit.
* When the hours sold or an estimate cannot be derived from the sources, write `[to confirm]` instead of
  a figure.

## Timeline

* A start and end date per phase, from the kick-off date, the client's availability, the deadlines that
  drive the go-live, and the hours (a phase of 35 h does not fit in a week when the client gives four
  hours a week).
* **Provisional** while a point blocks: the questionnaire script lists them ([questionnaire.md](questionnaire.md)), and
  they go in `provisional`.
* Mark the go-live of each phase as a milestone.
* Dates are a proposal: the page says so.

## The page

One HTML page, `roadmap-<client>.html`: a row per phase with its hours, its flows, its bar and its go-live. It opens in
any browser, without internet, and prints or saves as PDF on one landscape page.

```bash
python3 scripts/build_roadmap.py phasing.json roadmap-<client>.html
```

```json
{
  "title": "Project roadmap", "subtitle": "Phasing, hours and planning", "language": "en",
  "total": "100 h, of which 13 h buffer",
  "provisional": ["Excise rule (accountant)"],
  "out_of_scope": ["Website"],
  "phases": [
    {"name": "Kick-off", "hours": "10 h", "start": "2027-01-06", "end": "2027-01-15"},
    {"name": "Phase 1", "hours": "35 h", "start": "2027-01-18", "end": "2027-03-05", "golive": "2027-03-08",
     "flows": ["From purchase to shelf", "Data import"]},
    {"name": "Nice to have", "hours": "15 h", "start": "2027-05-24", "end": "2027-06-25", "flows": ["Price lists"]}
  ]
}
```

* The client reads this page: their language, no internal remark, no gap with the hours sold.
* `flows`: the same names as on the flow whiteboard. `hours` and `total` may be `"[to confirm]"`.
* `provisional`: the blocking topics; leave it out once they are closed, or when the consultant decides so.
* Cannot run the script → write the same page, or give a table (phase · hours · start · end · go-live · flows).
* The consultant wants a PowerPoint slide → give it: this format is a default.
