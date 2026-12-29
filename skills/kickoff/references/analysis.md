# The KO1 analysis

After the meeting the consultant pastes or drops the notes: a Gemini transcript, minutes, or the filled "Kick off 1"
task. The analysis says what is still needed before a phasing can be built, and is updated with every new answer.

## 1. Read the notes question by question

Number the guide's questions `<section>.<question>` from 1 (`render.py guide` prints them in that order). For each,
decide its status from the notes:
- `answered`: the notes give an answer good enough to configure or to plan, even if it came out of order;
- `missing`: no answer, or one too vague to plan from;
- `skipped`: the consultant set it aside ("not important", "not relevant"). Only the consultant skips.

Transcripts are noisy: fix Odoo words silently; a figure, a date or a name that is unclear is `missing` and quoted.

## 2. Sort what is left

- **Blocking**: without it, the phases, the hours or the go-live cannot be planned honestly (a legal rule, an
  irreversible setting, a deadline without a year). Each item gets a short `topic` (it
  shows on a provisional phasing), the `text`, `who` answers, and `q` when it comes from a guide question.
- **Missing, not blocking**: needed to configure, not to plan. Same fields, no topic.
- **App not in the quote**: never blocking, adding an Odoo app is easy. It is a suggestion; only a need that no app
  covers can block.
- **Tricky to set up**: what the notes reveal that is borderline or can turn into dev (two features that do not work
  together, a provider the version does not support, a rule the standard handles only partly). Check in the code
  when the point presumes a feature (`../sko/scripts/odoo_source.py`); say the standard way out in plain words.
- **Documents to prepare**: the files the client must send, concrete and counted ("the 15 recipe sheets", "the list
  of the 80 customers with their prices"). No email: the consultant writes it.

New answers later: update the statuses and the lists, never start over. A blocking point answered or set aside
leaves the list; when none is left, `render.py status` says `final` and the phasing comes next.

## 3. `.ko1.json`

```json
{
  "language": "fr",
  "sources": ["ko1_transcript.md"],
  "answers": {"1.1": "answered", "3.5": "missing", "8.2": "skipped"},
  "blocking": [{"topic": "règle de l'accise", "q": "7.2", "who": "comptable",
                "text": "**Règle de l'accise** : le calcul exact n'est pas connu, le comptable doit l'envoyer."}],
  "missing": [{"who": "client", "text": "**Retour des fûts** : remboursés en argent, ou déduits de la facture ?"}],
  "touchy": ["**Terminal SumUp** : non pris en charge dans votre version, changer de fournisseur ou saisie manuelle."],
  "documents": ["Les 15 fiches recettes, avec les quantités par brassin"]
}
```

Every guide question needs a status, and only guide questions: the renderer refuses otherwise and computes the
coverage itself. Only `**bold**` is interpreted in texts.
