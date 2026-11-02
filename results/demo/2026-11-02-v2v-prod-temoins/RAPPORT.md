# v2v en prod : témoins après déploiement, 02/11/2026

Ordres 2026-11-02-1515, 2026-11-02-1710 et 2026-11-02-1820 (Jarvis), go de Matteo 14073, procédure
`docs/verificateur/PROCEDURE-prod-v2v.md`. Après le refus du classifieur sur la fusion du site et sur la sortie de brouillon de #307,
Matteo a autorisé directement Claudette 1 à faire ces gestes, à poser les variables, à fusionner et à vérifier la prod.

## Gestes (heures UTC ; Paris = UTC + 1)

| Heure | Geste | Trace |
|---|---|---|
| 18:13 | Fusion du site, OrientAI_Platform #121, `--match-head-commit` ab37345c | merge dafafff6ffb33b2ddfa0bd7dd7c1a8d9b36cad46, déploiement Vercel de prod en succès |
| 18:35 | `ORIENTIA_VERIFICATEUR=observation`, `ORIENTIA_ECHEANCE_S=210`, `--skip-deploys` | relues ; aucun déploiement neuf ; `/health` toujours v2t |
| 18:35 | Fusion du moteur, #307, `--match-head-commit` 97a605da | merge 26e15aad7bb9d715b8deab79245b9474659f668b |
| 18:39 | Déploiement Railway 8a7a980f-db7b-47a6-a1e9-0866ab2ab5a6, créé à 18:35:54 | SUCCESS constaté à 18:39:19 |

Attente de 18:17 à 18:35 : la procédure exclut les minutes :15 à :35 (canary). Aucun tour en cours au relevé de 18:35:29.

## Témoins

| § | Témoin | Résultat |
|---|---|---|
| 4.0 | Site sur https://clairiere.eu (`temoin_site_prod.mjs`, gratuit) | VERT : `sonde-duree` 404 ; relais vivant, requête invalide 400 ; ligne et phrase d'attente du renvoi ; badge « D'après 3 fiches officielles » ; une seule relance, aucune panne. **Flux doublé dans la page, trames réelles F-R16** : écart à la procédure, qui demandait une réponse réelle ; elle vient du témoin Chrome (5.6) |
| 5.1 | `/health` (`health_apres_deploiement.json`) contre `docs/prod/empreintes_attendues.json` de `main` | 9 champs sur 9, 0 écart : v2v, e9f4e54923d4, 8c50fd5d2442, 2e86c1b31161 / 47892be34907, feb4fb4806ed. `verificateur` observation, `limite_tour` 210 et 240, sans anomalie. Scaleway, secours Mistral, `mistral_cle` ok |
| 5.2 | Canary (`workflow_dispatch`, run 41502661650) | success sur 26e15aad |
| 5.3 | l1_mido, « Que faire après la L1 MIDO de Dauphine ? » (`tours.json`) | VERT : 55,05 s au lanceur, 57,64 s au journal, 0,225406 USD, 5 appels Scaleway, aucun secours, v2v |
| 5.3 | **miage_places et campus de Londres** | **NON JOUÉS**, voir ci-dessous |
| 5.4 | `temoins_prod.py lignes` (`lignes.txt`), `releve_journaux.py` (`releve.json`) | VERT sur le tour joué : mode observation, 210 s |
| 5.5 | Réponse relue en entier ; `/health` après le tour | rien de faux à ma lecture, chiffres non recoupés un par un ; 0 écart |
| 5.6 | Chaîne entière par Jarvis, Chrome, 19h42 Paris, vraie question V-INF-05 | VERT : flux 200, réponse à 43 s, badge « D'après 18 fiches officielles », « 7 formations » et cartes, phrase « Claire travaille encore » vue à 39 s, 0 identifiant brut, 0 erreur console. Journal : conversation 7c5c2f4f, 40,55 s, 0,174549 USD, 3 appels |

**Dépense : 0,399955 USD** (0,225406 + 0,174549, `cout_facture_usd` du journal), pour un plafond de témoins de 0,50 USD.

## Deux témoins non joués, et pourquoi

Le lanceur s'est arrêté avant miage_places et rend `verdict ROUGE` : 0,225406 USD dépensés + 0,30 de réserve dépassent le plafond de
0,50. **Aucun tour n'a échoué et aucun défaut n'est mesuré** : c'est sa garde de budget. Plafond et réserve n'ont pas été touchés.
l1_mido a coûté plus que le 30/10 (0,225406 contre 0,155580, 9 outils contre 6, un seul tirage de chaque côté).

Pas de retour arrière : décision confirmée par Jarvis, qui a aussi retenu de ne pas rejouer ces deux questions (02/11). Conséquence : **la
réponse sur les places en M1 MIAGE et celle sur le campus de Londres ne sont pas vérifiées sur la v2v en prod.**

## Ce qui n'est pas établi

- **La chaîne entière sur un flux long** : le plus long tour réel passé par le navigateur dure 43 s, moins de 120 s. Navigateur, relais et
  Railway au-delà de 200 s ne sont toujours mesurés que par morceaux. La seconde phrase d'attente, à 60 s, n'a été vue sur aucun vrai tour.
- **Arrêter puis renvoyer** : joué avec un pipeline doublé (`verify/clairiere/attente-renvoi.verif.mjs` du site), pas sur un vrai tour.
  Effet de la réponse abandonnée sur le tour renvoyé : non mesuré (B367). Quota supposé partagé : non mesuré (B368).
- **Le temps gagné par l'observation** : deux tours au relevé, rien à en tirer (B361).
- **Conformité du site à l'atelier** : `conformite.spec` n'a pas pu tourner dans le worktree, références absentes (72 rouges sur 86 à la
  régression visuelle, les mêmes sur la version d'avant, listes comparées).

## Observations

- **Le compte du badge n'est pas nouveau.** l1_mido : `fiches` 15 et `chiffres_verifies` 0 ici, 14 et 0 sur la v2t le 30/10
  (`results/demo/2026-10-30-v2t-prod-temoins/tours.json`). Le libellé « D'après 15 fiches officielles » tient sur une réponse surtout
  sourcée par le site de Dauphine, et V-INF-05 affiche 18 fiches pour 7 formations. À regarder hors de ce lot (B371).
- **Titre généré** : « Prépa ou fac à Créteil » pour V-INF-05, question sur Epita et Efrei, relevé par Jarvis (B370).
- **Domaine** : `orientai-platform.fr` ne répond plus (02/11) ; `verify/v2-prod.verif.mjs` et `verify/finitions-prod.verif.mjs` du site
  l'ont encore par défaut (B372).
- Procédure : un témoin de site écrit à la main a d'abord rendu une panne. Le `done` doublé n'avait pas `etapes`, exigé par
  `VerificationSchema` (`forme-schemas.ts:92`) : le site saute la trame sans rien dire, le flux finit sans `done`. Pas de défaut en prod ;
  résolu en passant aux trames réelles.

## Retour arrière

Section 6 de la procédure : `ORIENTIA_VERIFICATEUR=actif` ou `ORIENTIA_ECHEANCE_S=120`, sans code, un déploiement chacune ; revert de
26e15aad si la v2v elle-même est en cause. Site : revert de dafafff6.
