# `/kickoff` tests

## Unit tests

The checks of the renderers (duplicates, Odoo vocabulary, coverage, phase names, project management, internal words,
automatic PROVISIONAL banner, safe embedding) run without any client data:

```bash
python3 -m unittest discover -s tests/kickoff
```

## Runs

Run on a client folder produced by `/sko` run 2 (fixtures stay local, see `tests/sko/README.md`).

| Case | Input | Expected |
|---|---|---|
| Guide chained after `/sko` run 2 | handover notes pasted | the `/sko` brief, then the guide, without a second command |
| Analysis | KO1 notes pasted | `KO1_<slug>.html`; every guide question has a status; coverage and blocking points shown |
| New answers | answers to the blocking points pasted | the analysis is updated, not started over; when nothing blocks, the phasing comes out by itself |
| Phasing on request | "phasing" with blocking points open | slide with the PROVISIONAL banner listing their topics |
| English client | qualification in English | every document in English |

`python3 skills/kickoff/scripts/render.py <guide|analysis|phasing> <folder> --no-open` must end without ERROR;
`render.py status <folder>` says whether the phasing can be final.

## Acceptance criteria

- Guide: company section first, then the path of what the client sells, invoicing last, later phases at the end;
  a goal per section; short questions in everyday words; nothing asked twice.
- Analysis: blocking points are the ones that prevent planning, each with who answers; tricky points say the standard
  way out; documents are concrete and counted; no email.
- Phasing: project management first (~15%), Phase 1 includes the data import, phases named Phase N, hours vs pack
  with the gap shown, nothing internal; one 16:9 page, readable full screen and as a PDF.
