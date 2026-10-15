# Refonte Clairière du site : ajouts M1 à la trame `done`

Ordre 2026-10-15-1840 (Jarvis), lot 1, moteur M1. Contrats écrits côté site (dépôt OrientAI_Platform,
`docs/refonte-clairiere/contrats/`, C1 à C4) ; ce dossier garde la copie à l'octet de leurs vecteurs (`vecteurs/`).
Code : `src/api/clairiere.py`, branché dans `src/api/v2.py` (fonction `flux`). Rien dans `src/v2/` : le cerveau et
`src_v2_sha` ne changent pas, la version reste v2l.

## Ce qui s'ajoute à `done`

| Contrat | Clé | Quand |
|---|---|---|
| C1 | `crise` : introduction, titre, 6 numéros (le 15 en tête), fin, mention | routage `urgent` seulement ; absente sinon (hors sujet, salutation, identité) |
| C2 | dans `aide` : `titre`, `intro`, `numeros`, `autour` | encart complet ; `aide` doux ou nul inchangé |
| C3 | `tour_id` (le `request_id` du tour) | toujours |
| C4 | dans `verification` : `fiches_lues`, `pages`, `recherches_vides` | dès que la base est lue (sans base, doublure : absentes) |

Le `token` reste à l'octet ; aucune clé existante n'est modifiée ni retirée.

## Ce qui le prouve (15/10)

- `tests/api/test_clairiere.py` (22 tests) : les vecteurs partagés rejoués `entree -> trame`, empreintes épinglées
  (mêmes valeurs que `docs/refonte-clairiere/contrats/vecteurs/empreintes.json` du site) ; le texte et le champ `aide`
  actuels du routeur rejoués contre les vecteurs C2. Leviers `CLAIRIERE_SABOTAGE_TEST=texte|vecteur` : chacun rougit le
  test C1 et lui seul.
- `tests/api/test_forme_route.py` : les vecteurs SSE existants V12 à V14 et V16, V17 rejoués à l'octet une fois retirées
  les seules clés ajoutées (ni valeur, ni ordre, ni format ne bougent) ; témoin positif : un ajout qui modifie aussi
  `verification.fiches` rougit. Une panne injectée dans `clairiere.champs` rend le flux d'avant à l'octet : l'ajout ne
  coupe jamais un tour (trouvé en écrivant ce test : sur une base sans table `valeur`, la session levait une erreur et
  le tour finissait en 500 ; corrigé, et la route entoure l'ajout d'un repli).
- Suite complète, worktree neuf : 4 136 réussis, 745 ignorés ; `origin/main` dans les mêmes conditions (git archive) :
  4 112 réussis et les mêmes 745 ignorés (liste comparée par `diff`), soit les 24 tests ajoutés.
- Site de prod fb1ca08 contre le moteur modifié : `src/lib/clairiere/temoin-prod-fb1ca08.test.ts` côté site. Le client
  de flux et ses schémas sont ceux de fb1ca08 (diff : un message d'erreur de délai). Chaque vecteur SSE existant enrichi
  de toutes les clés M1 donne les mêmes événements, une fois retirées les trois listes que le schéma `verification`
  (`passthrough`) garde ; aucun code de fb1ca08 ne les lit (`git grep` vide). Levier `temoin_existant` (un champ que le
  client lit, modifié) : 6 vecteurs rouges ; schéma `done` strict : le `done` enrichi est perdu.

## Pas encore

- C3 côté moteur (`POST /v2/signalements`, stockage JSONL sur le volume, purge à 12 mois) : M2, PR suivante.
- Déploiement Railway : seulement sur go de Matteo.
