# L0 : mesures de départ, côté moteur (05/11/2026)

Ordre 2026-11-05-0135. Aucun appel payant, aucune écriture en prod. Chaque ligne dit ce qui la prouve ; ce qui n'a pas pu être mesuré le dit.

| Question | Résultat | Mesure |
|---|---|---|
| Quelle version sert la prod ? | v2v, `src_v2_sha e9f4e54923d4`, cerveau Scaleway, échéance 210 s | `GET /health` public, 05/11 vers 1h50 Paris |
| `origin/main` a-t-il bougé depuis l'étude ? | Moteur non : `fd17205a`. Site oui : `3c78744` (#123, dates Parcoursup) contre `dafafff` | `git fetch`, 05/11 |
| Offre Vercel | **Hobby** | `vercel api /v2/teams/team_VXtwbKximn6Tw01hdeMKjims`, `billing.plan`, 05/11. Tranche le « supposé » de l'étude du 03/11, section 3 |
| Variables du site | `MISTRAL_API_KEY` (prod, préversion), `ORIENTIA_API_KEY`, `ORIENTIA_API_URL` (**prod seulement**), `ORIENTIA_BACKEND_VERSION`. Noms seulement | `scripts/prod/noms_variables.py vercel`, 05/11. Une préversion n'a pas `ORIENTIA_API_URL` : à poser pour jouer le chantier en préversion |
| Le filtre en panne | Sans regex : `in_scope`, `via = fallback_in_scope`. Avec regex de mal-être : crise seule (`repli_mal_etre`). Réponse illisible : `in_scope`, `via = llm`, raison vide | Lu dans `routeur.py`, joué par `tests/api/test_comptes_l1.py` avec le vrai routeur et un client qui lève |
| Le vrai filtre dans la garde | 10 messages de test, 10 conformes en `quota` et en `pause`. Aucune raison vide, aucune panne détectée à tort. **6 appels réels, 0,001908 USD**, aucun appel au cerveau | `docs/comptes/mesures/filtre_reel.py`, `filtre-reel-2026-11-05.json`, 05/11, annoncé à Jarvis |

## Non mesuré, et pourquoi

| Question | État | Ce qu'il faudrait |
|---|---|---|
| **B368** : quota partagé par tous les élèves ? | **Non mesuré** : aucune clé de quota au journal, et le mesurer en prod demanderait d'envoyer une rafale au moteur de prod. Lecture du code seulement | Sans objet une fois le billet en service : le quota compte par sujet (B368 au backlog) |
| Plafond Scaleway par clé et son code d'erreur | **Non mesuré.** Il demande de régler un budget en console et de le dépasser (1 appel réel). Risque connu : `STATUTS_BASCULE` contient 429 et 403, un refus de budget rejouerait l'appel chez Mistral (`cerveau.py:57`). **Le plafond du moteur reste donc le seul plafond établi** | Matteo : poser un budget par clé en console. Moi : 1 appel réel, sur le budget de 5 USD, annoncé à Jarvis |
| Espace de travail Mistral : prod et bancs partagés ? | **Non mesuré** : visible seulement dans la console | Matteo, ou Jarvis par le navigateur connecté. Décision déjà prise : deux espaces séparés |
| Quota de `glm-5.3` chez Scaleway | **Non mesuré** : absent de la doc relue en octobre, console seulement | Console Scaleway |
| Région Railway | Non remesurée : `railway status` non lié sur ce poste, et `railway link` n'est pas nécessaire pour L1. Dernière mesure : `europe-west4`, 28/09 | À relever à la mise en prod |
