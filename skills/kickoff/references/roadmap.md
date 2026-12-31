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
* **PROVISIONAL** in the subtitle while a point blocks ([analysis.md](analysis.md)), with the blocking topics
  listed under the phasing.
* Mark the go-live of each phase as a milestone.
* Dates are a proposal: the slide says so.

## Roadmap slide

Built with `scripts/build_roadmap_slide.py` from a JSON description of the phasing. The layout is a
Gantt: one row per phase with its hours under the name, a coloured bar between its dates, the flows of
the phase as a label on the bar, and the milestone dates as dashed vertical lines on top.

```json
{
  "title": "Project roadmap",
  "subtitle": "phasing, budget, planning — proposal",
  "language": "en",
  "phases": [
    {"name": "Kick-off", "hours": "10h", "start": "2027-01-06", "end": "2027-01-15", "label": ""},
    {"name": "Phase 1", "hours": "35h", "start": "2027-01-15", "end": "2027-02-02", "label": "From quote to sale"},
    {"name": "Phase 2", "hours": "25h", "start": "2027-02-02", "end": "2027-03-04", "label": "From sale to cash"},
    {"name": "Nice to have", "hours": "15h", "start": "2027-03-26", "end": "2027-04-20",
     "label": "Price lists\nReordering rules\nRoutes\nAutomations"}
  ]
}
```

```bash
python3 scripts/build_roadmap_slide.py phasing.json roadmap.pptx
```

* Write the JSON in the client's language (titles, phase names, labels); `hours` may be `"[to confirm]"`.
* If the script cannot run in your environment, give the consultant the same content as a table
  (phase · hours · start · end · flows) so the slide can be filled by hand.
* The consultant adds the slide to the client deck.
