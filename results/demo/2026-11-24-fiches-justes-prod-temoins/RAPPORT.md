# Lot fiches justes en prod (ordre 2026-11-24-0720), 24/11/2026, 17h44 à 17h51 Paris

Phrase de Matteo tapée dans le terminal de Claudette 1 (« J'autorise Claudette 1 à mettre en prod le lot fiches justes… »),
procédure `docs/couverture/fiches_justes/PROCEDURE-prod.md`. Gestes hors des minutes :15 à :35.

## 1. Gestes

| Étape | Fait |
|---|---|
| État au geste | `/health` : v2w, `src_v2_sha` 48e853905c25, base 6c6761484548, cerveau Mistral (secours Scaleway) ; ancre Railway 68cdc6c8 (SUCCESS du 24/11 11:03Z) ; aucune requête `/v2/answer/stream` dans les 3 minutes ; mains des deux dépôts ancêtres des têtes ; PR MERGEABLE, dépôts PRIVATE ; C: 11 973 Mo |
| Site | #196 prête puis fusionnée à sa tête vérifiée e4740d7 : fusion **5e0bf945** ; Vercel production success (déploiement GitHub 8034474999) ; ancre de retour du site : 8026146084 (5045ae81) |
| Moteur | #352 prête puis fusionnée à sa tête vérifiée 7e43e40a : fusion **839ad821** ; Railway a SAUTÉ le déploiement (abfe0a23 SKIPPED) ; `railway up` du commit de fusion (dossier `git archive` des chemins COPY du Dockerfile ; témoins avant envoi : `sha_src_v2` = 6a1d911a1be7, `src/api/fiche_ecole_ref.json` présent) ; déploiement **b1246b8c** SUCCESS à 16:48:31Z |

## 2. Témoins (gratuits)

| Témoin | Résultat |
|---|---|
| `/health` (`health.json`) | v2w, `src_v2_sha` **6a1d911a1be7**, base 6c6761484548 / 32ea3ed05ef4, corpus 1c66a8112920, prompt b76f2e49189e, `ok` true ; cerveau actif mistral, secours scaleway, anomalie et sabotage null ; `mistral_cle` actif, ok |
| `temoin_prod.py` sur les corps de prod (`fiches.json`, `health.json`, lus par `corps_prod.py` sous `railway run`, jeton jamais écrit) | **VERT, 10/10** (`temoin_prod.txt`) ; discriminance prouvée hors ligne le 24/11 : ROUGE sur les corps du code de main 4e391892 (8 sur 10) |
| Noms des fiches du gabarit vide (FJ-04) | psup:30821 et psup:39031 : « Bachelor d'une école d'ingénieurs, entrée après le bac, diplôme de niveau bac + 3 » dans `/v2/fiches` |
| Canary local (`scripts/prod/canary_health.py`) | **VERT**, empreintes conformes à `docs/prod/empreintes_attendues.json` de main |
| Site, clairiere.eu, 390 x 844, Chromium, flux simulé, fiches de la vraie route (`fiches-justes-prod.verif.mjs`, harness verify-kit) | **11/11** : HEC « MSc, délivré par l'École polytechnique » et « Lieu de la formation : École des Hautes Études Commerciales de Paris » (`delivre_par` reçu de la route) ; ISEN au titre lisible, aucun « Formation Bac + 3 » ; ESSEC sans ligne de lieu ; 0 erreur de page ni de console ; capture `prod-tel-univ-ebb1200083c.png` relue |

## 3. Pas de tour payant (décision de Jarvis, 24/11)

Aucun tour réel en prod : le rejeu de FJ-01 et FJ-02 a été joué le jour même sur df29296c, avec le même `src_v2_sha`
6a1d911a1be7 et le même cerveau (Mistral `zai-glm-5-3`) que la prod (`results/multiversion/2026-11-24_fiches_justes_rejeu/`,
FJ-01 et FJ-02 conformes). Les témoins gratuits prouvent que la prod sert exactement ce code et ces fiches ; un tour de
plus ne mesurerait que le tirage du modèle. Au surplus, FJ-01 avait coûté 0,138 USD (estimation du lanceur) au banc, au-
dessus du plafond de 0,10 de la phrase, et le lanceur de témoins du lot A juge un cerveau Scaleway (B721).

## 4. Retour arrière (non joué)

Railway a retiré l'ancre 68cdc6c8 après le succès. Moteur : `git revert -m 1 839ad821` sur `main` à jour, PR annoncée,
fusion sur go, `railway up` du commit de revert (témoin avant envoi : `sha_src_v2` = 48e853905c25), puis `temoin_prod.py`
ROUGE. Site : « Promote » du déploiement 8026146084 (5045ae81), sinon revert de 5e0bf945. Les deux retours sont
indépendants ; aucun ne touche la base ni une variable.

## 5. Ce que le lot a mis en prod

B654 (fiche de concours avec ses valeurs, sa portée « Littéraires » et son compte), B589 (jointure sans ponctuation,
renvoi vers la couche 1 en T3 et T5), B571 (diplôme délivré par une autre école, bloc `ecole` v3 et site), B570 (même
diplôme dans une liste), B572 (titre lisible du gabarit vide, coût de la base en vue courte), B698 et B699 (jamais le coût
d'une autre formation, ni d'une ligne Onisep partagée), FJ-04 (règle de titre dans la désignation et le nom du site).
Suite complète verte sur la tête testée (6 804 verts), banc ciblé 0,432 USD sur 1,20, relecture de l'affichage close.
