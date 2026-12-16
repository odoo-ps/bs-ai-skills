# QuickStart AI skills

Skills Claude Code de l'équipe QuickStart, au format de `odoo-ps/ps-ai-skills` : un dossier par skill dans
`skills/`, un `SKILL.md` (en-tête `name` / `description`), le détail dans `references/`, les outils dans `scripts/`.

| Skill | Commande | Étape | Rôle |
|---|---|---|---|
| [`sko`](skills/sko/SKILL.md) | `/sko` | 1. Préparation du KO1 | Qualif + notes de passation → référentiel projet, faisabilité vérifiée dans le code, adéquation du pack, guide KO1, agenda et email client |
| [`presales-items`](skills/presales-items/SKILL.md) | `/presales-items` | Avant-vente / analyse | Documents client (cahier des charges, notes d'atelier, transcriptions) → onglet `Items` du classeur Discovery Analysis rempli : un besoin par ligne, réponse Odoo vérifiée dans le code de la version confirmée, sans estimation |
| [`strong-promise-prototype`](skills/strong-promise-prototype/SKILL.md) | `/strong-promise-prototype` | Avant-vente / prototype | Inputs variés (transcriptions, documents client, notes) → prototype Odoo construit étape par étape dans une session `odev ai` : besoin cadré, plan, build, données de démo chargeables, tests, push Odoo.sh, dossier projet (« brain ») indexé ; garde-fous prototype et onboarding optionnel |

Règles communes à toutes les skills dans `_common/` : garde-fous et contrôles de démarrage de session (gates)
avant tout contenu client. Une skill les lit via le lien `references/common` → `../../../_common` : garder ce lien en créant une
nouvelle skill qui les applique.

Prochains skills prévus (feuille de route) : post-KO1, planning / phasing, paramétrage de la base. Ils relisent le
référentiel créé par `/sko` (`clients/<client>/00_referentiel_projet.md`).

## Installation

Claude Code charge les skills de `~/.claude/skills/` (tous les projets) ou de `<projet>/.claude/skills/`. Un lien
suffit :

```bash
ln -s "$PWD/skills/sko" ~/.claude/skills/sko
```

Prérequis : `odev` et les sources Odoo Community (+ Enterprise) qu'il gère (`~/odoo/repositories/odoo/`), Python 3 avec `openpyxl` pour `presales-items`
(`python3 -m pip install openpyxl`).

## Utilisation de `/sko`

| Moment | Commande | Résultat dans `clients/<client>/` |
|---|---|---|
| Avant la passation | `/sko <qualif.pdf>` | référentiel initial + fiche de passation à imprimer |
| Après la passation | `/sko <notes>` (ou après avoir rempli la fiche) | dossier KO1 complet |
| Pas de passation | `/sko direct <qualif.pdf>` | dossier KO1, tout « à valider » |

## Règles du dépôt

- **Aucune donnée client** : `clients/` et `tests/*/fixtures/` sont ignorés par git. Les qualifs de test, même
  anonymisées, restent sur le poste du consultant.
- Un skill reste générique : rien de propre à un client dans `skills/`.
- Messages de commit au format Odoo (`[ADD] sko: …`, `[IMP]`, `[FIX]`), en anglais.
- Tests : `tests/<skill>/README.md` (cas et critères d'acceptation) ; les jeux de données restent en local.
