# The page: answer.json

One folder per ticket: `<workspace>/clients/presales-<slug>/` with `answer.json`, `img/` (screenshots) and what
`render.py` writes (`PRESALES_<client>.html`, `.pdf`). The format is in the header of `scripts/render.py`.

```json
{
  "kind": "feature",
  "title": "Hide component lines from the customer on quotations",
  "client": "Electrotech", "version": "saas-19.4", "date": "23/12/2026", "lang": "en",
  "verdict": {"level": "standard", "text": "Possible as is since Odoo 19.0: ... No Studio, no development."},
  "sections": [{"title": "Versions", "blocks": [{"table": {"head": ["Odoo version", "..."], "rows": [
      ["18.0 and older", {"text": "Not available", "tone": "no"}]]}}]}],
  "answer_title": "Answer for the ticket (3. Functional Specification)",
  "answer": [{"p": "**HOW:** ..."}, {"steps": ["..."]}, {"img": "img/s1_form.jpg"}]
}
```

- `verdict.level`: `standard`, `studio`, `light_dev`, `dev`, `estimate`, `integration`, `questions`.
- `sections`: for the consultant (and the PDF), not copied: versions table, cases, estimate blocks, flow.
  Keep them short; for a feature, 2 sections are usually enough.
- `answer`: exactly what is pasted in the ticket. For `questions`, the answer is the list of questions and
  `answer_title` says where it goes ("Questions for sales (paste in the chatter)").

## Writing
- The salesperson reads it in 20 seconds: verdict first, then the steps. Short sentences, Odoo menu names as in
  the screens, no code paths in the answer.
- No recap of the ticket, no "great question", no conclusion paragraph.
- Steps are `steps` blocks (numbered paragraphs): safe in every editor. Continue a
  numbering after an image with `"start": n`.
- Images: JPEG from `shoot.py`, embedded in the page; 4 to 6 per answer at most.
- Language: English by default, French if the ticket is in French or the consultant asks (`"lang": "fr"`).

## Checked (23/12/2026)
Copy answer → paste in the ticket description → save → reload: text and images kept, on a saas-19.4 test
database and on a real presales ticket. 29/12/2026: styles, tables and list numbering kept too, on a saas-20.1 test
database (Chrome on both sides: the look travels in Odoo's own clipboard format).
