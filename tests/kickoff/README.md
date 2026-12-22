# `/kickoff` tests

Runs on a client folder produced by `/sko` run 2 (fixtures stay local, see `tests/sko/README.md`).

## Cases

| Case | Input | Expected |
|---|---|---|
| Chained after `/sko` run 2 | handover notes pasted | `/sko` brief, then the guide, without a second command |
| Called alone | `/kickoff` on a folder with `.sko.json` | the guide |
| No `.sko.json` | `/kickoff` on an empty folder | asks for the qualification, runs nothing |
| English client | qualification in English | guide in English |

The renderer is the checker: `python3 skills/kickoff/scripts/build_page.py <folder> --no-open` must end without
ERROR. It can be tested with a hand-written `.kickoff.json`.

## Acceptance criteria

- The company section comes first; the other sections follow the path of what the client sells, invoicing last,
  later phases at the end; Planning is added by the page.
- Every section has a goal; questions are short, in everyday words, no Odoo vocabulary, no topic asked twice,
  nothing from the context block asked again.
- Questions specific to the client's trade appear; none asserts a fact about the client.
- Every red or orange point of the `/sko` brief is asked in the right section.
- The copy button puts the whole guide, formatting kept, in the clipboard.
