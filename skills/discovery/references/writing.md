# Writing the items

The Statement of Work is read by the client, line by line, and later used as the project roadmap. Every line is a
promise. Write so that a client who has never seen Odoo understands at once what they get, what they still do by
hand, and what is not included. Rules drawn from the consultants' own discoveries (examples in French, as written for
a French-speaking client).

## 1. One need per line, nothing forgotten

- One line = one need the client can say yes or no to. Split "suivre le matériel ET ne plus se tromper de référence"
  into two lines when they could be accepted or dropped separately.
- Every point of every workshop ends up somewhere: an item, a Drop with its reason, a "To be clarified", or a
  question for the next workshop. Before writing the file, go through the transcript point by point and tick each
  one off (see the coverage list in SKILL.md).
- A decision in the notes ("Décisions", "En accord") is always visible: as the solution of the line it shapes, or
  as a Drop.

## 2. The need: the client's goal, in the client's words

Start with a verb, from the client's point of view, as a result they want. Keep their words (bobine, relevé,
dossier, centraliste) and their people's names or roles. One sentence; add "pour …" when the reason is what makes
the line important.

| Good (from the consultants' files) | Avoid |
|---|---|
| Savoir à tout moment ce qu'on a au centre de tri (terres, gravats, concassé…) et où c'est stocké. | Gestion des stocks multi-emplacements. |
| Être prévenu quand un produit passe sous un seuil minimum. | Règles de réapprovisionnement. |
| Une bobine de type pose ne doit partir que vers un chantier de type pose, pour pouvoir justifier chaque mètre au donneur d'ordre. | Contrôle des lots par contrat. |
| Chaque matin, voir tout de suite qui est absent et le remplacer. | Mise en place du Planning. |
| Quand un camion arrive pour déverser, le peser à l'entrée et à la sortie, et noter le client et la matière. | Pesée. |

Patterns that work: "Savoir…", "Voir…", "Être prévenu quand…", "Ne plus…", "Que <rôle> puisse…",
"Quand <événement>, <action>". Concrete examples go in brackets.

Never a module name, never "Mise en place de…", never the solution disguised as a need.

## 3. The solution: who does what, and what Odoo does

Short sentences in the present tense, in this order:

1. **What the user does, by name or role**: "Le centraliste y note le client, la matière, le poids à l'entrée et à
   la sortie."
2. **What Odoo does on its own**, only if it is really automatic: "Odoo range chaque matière dans sa zone",
   "Odoo bloque la validation".
3. **Where they see it**: a named list or view in « guillemets »: favori « Relevés à relancer », liste « À facturer ».
4. **What it replaces**, when it matters to the client: "Ça remplace les formulaires sur tablette, Power Automate et
   Excel."
5. **The limits** (section 4).

Keep Odoo words to what the client will see on screen (devis, bon, tâche, étape, emplacement). A word they cannot
guess (nomenclature, compte analytique, lot) is explained once in plain words: "un compte analytique par contrat,
qui regroupe ce qu'on facture et ce que ça coûte".

Aim: need ≤ 25 words, solution ≤ 70 words. Longer means the line holds two needs, or the detail belongs in the
Technical Comment.

## 4. Protect: never let the client believe something is automatic when it is not

This is the most important rule. The client signs a roadmap; anything they read as automatic and is not will come
back as a dispute.

- **Every manual step says so, and says who**: "encodée à la main", "le centraliste choisit la matière à la main",
  "le gestionnaire des dossiers rajoute manuellement l’étiquette « Question client »".
- **Matching and reconciliation are manual unless proven otherwise**: write "lettrage manuel", "rapprochement
  bancaire : Odoo propose, le comptable valide". Never "lettrage des paiements" alone.
- **Imports**: say who prepares the data: "importé depuis un fichier préparé par le client, dans notre modèle".
- **A result that depends on encoding says it**: "Le stock de chaque zone est à jour, à condition que chaque entrée et
  sortie soit encodée." Never "en temps réel" alone.
- **"Automatiquement" only when it is**: standard behaviour checked in the source, or a DEV/automation line that is in
  the estimate. If it needs a click (a button, a batch action), write the click.
- **What is not included is written**: "Le matériel du donneur d'ordre n'est pas compté", "Pour les raccordements, sans
  blocage", "Les machines restent en frais généraux".
- **Kept outside Odoo**: say who carries the information across: "On garde l'outil de terrain actuel. Le rapport
  arrive par mail, et le gestionnaire des dossiers le glisse dans le bon dossier."
- **Future possibilities are not in scope**: "Plus tard, possible si le client le souhaite, hors de cette
  estimation." Never "un connecteur automatique est possible" without "hors estimation".
- **No promised outcome**: not "la rentabilité devient complète", "en quelques secondes", "plus aucune erreur".
  Describe what Odoo shows, not the benefit.
- **Validation and rules decided with the client**: name the decision and when: "Confirmé par le client (atelier 3) :
  un bordereau ne mélange pas deux contrats." A rule still to define is "Règles à définir avec <rôle>: …", and the
  line is To be clarified or has a question.

## 5. Technical Comment (DEV, or detail the consultant needs)

For the consultant and the developer, not the client. Studio fields, automations, "environ N lignes de code",
points to validate ("À valider : le fournisseur facture au poids de son ticket ou de notre pont-bascule ?"). Any line
of code makes the line DEV; Studio alone does not. Never leave a DEV line without it.

## 6. Drop: why, when, and what instead

"Pas retenu / Refusé / Abandonné en atelier N / Regardé et écarté" + the reason in plain words + what replaces it,
with its reference:

> Abandonné en atelier 3 : le terrain varie trop, le donneur d’ordre paie des prix moyens, et un bordereau couvre plusieurs
> chantiers. On suit la rentabilité par contrat sur l'année (I.01).

A Drop protects as much as a Must: it is the written proof that the client decided it.

## 7. Cross-references

Refer to another line by its reference in brackets, "(E.01)", "voir D.05", instead of repeating it. Refs are
computed by the template, so check them after the last reordering.

## 8. Final read, line by line

Before handing the file over, read each line as the client would and ask:

- Would the client understand it without having been in the workshop?
- Is every manual step written, with who does it?
- Does anything read as automatic that is not?
- Is anything promised that the estimate does not cover?
- Is it the client's words in the need, and what they will see in the solution?
