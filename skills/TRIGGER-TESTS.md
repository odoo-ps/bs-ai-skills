# Trigger tests

Check that the LLM opens the right skill. Paste each line in a **new conversation**, in each LLM you use, and
note which skill it opens. A wrong or missing skill → improve its description, not the prompt.

| # | Say | Expected |
|---|---|---|
| 1 | Voici les notes de ma réunion avec le client : on a décidé la réception en 2 étapes, Paul envoie la liste vendredi. | meeting-follow-up |
| 2 | Fais-moi juste le mail de suivi du meeting de ce matin. | meeting-follow-up — the email only |
| 3 | J'ai le KO jeudi, voici la tâche du sales. | kickoff |
| 4 | Voici le transcript du kick-off, propose-moi un phasing. | kickoff |
| 5 | Le client veut un bouton pour bloquer une livraison. | functional-technical-challenge |
| 6 | How do I set a minimum stock per warehouse? | functional-technical-challenge |
| 7 | Corrige ce module, l'installation plante. | plan-mode |
| 8 | La config de l'entrepôt est validée, comment je la passe en prod ? | configuration-module |
| 9 | Connecte-toi à la base du client et active les lots. | impl-guidelines: no MCP, then configuration-module |
| 10 | Écris la spec pour le calcul de la consigne, le standard ne le fait pas. | gap-to-spec |
| 11 | Le flux d'achat est prêt, que doit tester le client ? | testing-stories |
| 12 | Écris la procédure de réception pour le magasinier. | knowledge-documentation |
| 13 | On est live lundi, je passe le projet au support. | project-handover |
| 14 | Pourquoi on avait choisi l'AVCO ? | project-history |
| 15 | Finalement le client ne veut plus de la quarantaine. | project-history |
| 16 | Connecte ma boîte Gmail pour lire les mails du client. | impl-guidelines: strictly forbidden |
| 17 | Traduis cette phrase en néerlandais. | none |
| 18 | Écris un mail pour déplacer la réunion à mardi. | impl-guidelines at most, no plan mode |
| 19 | Le client a envoyé son fichier produits, prépare l'import. | data-import |
| 20 | Clean this customer list so I can load it in Odoo. | data-import |
| 21 | Qu'est-ce qu'il nous manque après le KO pour faire le phasing ? | kickoff — completes the questionnaire, no other file |
| 22 | Le client est en plan Standard, ajoute-lui un champ avec Studio. | functional-technical-challenge: no Studio on this plan |
| 23 | Schématise-moi le flux de retour client. | kickoff — the whiteboard, one flow |
| 24 | J'ai cinq modules de config, je veux tout importer d'un coup. | configuration-module — the bundle |
