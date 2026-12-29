# `/sko` tests

Test qualifications are real ones, **anonymised**. They stay on the consultant's machine in `tests/sko/fixtures/`
(ignored by git): even anonymised, a qualification can be recognised from its context. Each case separates the
*qualification* (what the salesperson wrote) from the *handover notes* (what the consultant learns next).

## Cases

| Case | Input | Run |
|---|---|---|
| Before the handover | qualification only, empty folder | 1 |
| After the handover | handover notes, folder from run 1 | 2 |
| French on request | qualification + "in French" | 1 |

Outputs go to `clients/<case>/` (ignored by git). The renderer is the checker:
`python3 skills/sko/scripts/build_brief.py <folder>` must end without ERROR.

**Economy**: one thread, no parallel agents. After a small change, rerun only the case it touches. The renderer can
be tested without a full run (hand-written `.sko.json`).

## Acceptance criteria

- One page for a usual project; several for a very big one, every line concrete.
- No technique in the brief (no code path, model, field, module); proofs are in `.sko.json`.
- Every red or orange block has a `Check:` point; about 6 salesperson questions and 3 points per block, more only for a very big
  project.
- Every non-standard demo promise is a salesperson question in run 1.
- Nothing invented: every point rests on the qualification, the notes or a code proof.
- Pack line: a colour (green, orange, red) with 1 to 3 reasons and no hour figure; two runs on the same
  qualification give the same colour.
- One verdict per need (standard, Studio, light code, maybe dev, dev) in `.sko.json`; two runs give the same verdicts.
- An app not in the sold scope is only a suggestion: green block, no effect on the colour.
- Run 2 keeps run 1's points unless the notes close them; handover changes are listed.
- Expected red points per fixture are noted next to the fixtures, locally.
