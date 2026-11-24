# B589, part réservée : mise en prod et témoins (24/11 au soir, 25/11 minuit)

Ordre 2026-11-24-1805, option A (Matteo 16015). Phrase de Matteo tapée dans le terminal de Claudette 1 : « J'autorise
Claudette 1 à mettre en prod B589 (part réservée) : passer la PR #355 en prête et la fusionner à sa tête vérifiée,
déployer le commit de la fusion avec la commande railway up de la procédure si Railway saute le déploiement, et jouer
les témoins jusqu'à 0,10 USD. » Procédure suivie : `docs/couverture/fiches_recherche/PROCEDURE-prod.md`.

## 1. Avant le geste (23:57 à 23:58, Paris)

| Fait | Valeur |
|---|---|
| Heure | 23:57:57, hors des minutes :15 à :35 |
| Tête de la PR | 9ed1c31e ; `main` ancêtre : oui ; PR MERGEABLE ; dépôt PRIVATE |
| `/health` | v2w, `src_v2_sha` 6a1d911a1be7, base 6c6761484548, cerveau Mistral (secours Scaleway), `ok` true |
| Ancre Railway | b1246b8c, SUCCESS (24/11 16:48Z) |
| Tours en cours | aucune ligne de tour dans les 300 dernières lignes du journal (22:58Z) |
| C: | 16 913 Mo |
| Preuves | suite complète VERTE sur 826afa7d, équivalence par l'AST jusqu'à la tête (`SUITE.md`) ; banc de Q08, 2 passages, « le lot sert Q08 » deux fois (`results/multiversion/2026-11-24_b589_q08_p1/LECTURE.md`) ; témoin hors ligne ROUGE sur main, VERT sur la branche |

## 2. Geste

1. `gh pr ready 355`, puis `gh pr merge 355 --merge --match-head-commit 9ed1c31efef4ab5db3090a2d5d055d9cd4f633e3` :
   MERGED à 23:58:34, fusion **005b667e**.
2. Déploiement Railway de la fusion 96cb1763 : WAITING, puis **SKIPPED** (23:59:09), comme du 12/11 au 24/11.
3. `railway up` du commit de fusion (dossier jetable `git archive` des chemins COPY du Dockerfile, 16 Mo ; témoin avant
   envoi : `sha_src_v2` du dossier = ce6cfdaf490a, égal à `ATTENDU_V2W`) : « Deploy complete » à 00:00:12, déploiement
   **c51888e4 SUCCESS**.

## 3. Témoins après le déploiement

- `/health` (00:00:27, HTTP 200) : v2w, `src_v2_sha` **ce6cfdaf490a**, base 6c6761484548, cerveau Mistral, secours
  Scaleway, `mistral_cle` ok ; `v2` avant `mistral_cle`. Un premier appel à 00:00:19 avait rendu un corps d'erreur
  (clés `status`, `code`, `message`), pendant la bascule ; relu 8 s plus tard, en 200.
- `temoin_prod.py` sur les corps réels de `/health` et de `GET /v2/recherche` (recherche de Q08, aucun modèle ;
  `corps_prod.py`, jeton par `railway run`, jamais affiché) : **VERT, 8 sur 8** (`temoin_prod.txt`) ; part réservée de 31
  fiches, 5 lignes avec leur valeur, Camondo au grade de master, Strate dans `meta.ecoles_liste`, en-tête de la liste
  nationale inchangé.
- Canary local (`scripts/prod/canary_health.py`) : VERT, empreintes conformes.
- **Tour réel de Q08 : NON joué.** La procédure (§3.3) le met sur go de Jarvis. Le banc a joué Q08 deux fois sur le même
  `src_v2_sha` (ce6cfdaf490a), et `/v2/recherche` prouve la part réservée en prod : un tour de plus ne mesurerait que le
  tirage du modèle (même raisonnement qu'au lot fiches justes, `results/demo/2026-11-24-fiches-justes-prod-temoins`).
  Proposé à Jarvis (coût attendu environ 0,04 à 0,05 USD, sous le plafond de 0,10 de la phrase). Dépensé en prod : 0 USD.

## 4. Retour arrière (non joué)

`git revert -m 1 005b667e` sur `main`, PR annoncée au peer, fusion sur go, puis `railway up` du commit de revert
(témoin avant envoi : `sha_src_v2` = 6a1d911a1be7). Témoins : SUCCESS ; `temoin_prod.py` redevient ROUGE ; `/health`
redonne 6a1d911a1be7. Aucune base ni variable à toucher.

## 5. Connu, au backlog

B725 (prix des blocs non déclarés au vérificateur, PRÉALABLE au mode actif ; servis tels quels en observation), B722
(liste nationale rangée par id, très important, Matteo 16023), B723 (index sémantique), B724, B726 (texte libre du modèle
sur Q08).
