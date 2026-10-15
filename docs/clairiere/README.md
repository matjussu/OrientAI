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

## M2 : `POST /v2/signalements` (contrat C3, décision de Matteo 12697 : option A, 12 mois)

`src/api/signalements.py`, route dans `src/api/server.py` (bearer comme les autres routes v2, 10 par minute et par
adresse). Une ligne JSON par signalement dans `signalements/signalements.jsonl` du volume (`/app/data/embeddings`,
relevé par `railway volume list` le 15/10 ; ou `ORIENTIA_SIGNALEMENTS_DIR`), hors des dossiers de la base C. Écrits :
`id`, `recu_le` et les sept champs du contrat, rien d'autre. Un tour signalé deux fois rend le même `id` (200) sans
seconde ligne. Les lignes de plus de 12 mois sont retirées à chaque écriture, le fichier réécrit d'un coup.

Preuves (`tests/api/test_signalements.py`, 17 tests) : vecteurs C3-02 à C3-05 rejoués par la route ; champs manquants et
plafonds refusés en 422 ; liste exacte des clés écrites (une clé en trop dans le corps n'est pas écrite) ; purge au jour
près (12 mois tout juste gardé, 12 mois et un jour retiré, 11 mois gardé ; 29 février). Leviers `ORIENTIA_SABOTAGE_PROD`
`cle_en_trop`, `doublon`, `purge_inerte` : chacun produit l'état que sa garantie interdit. Suite complète : 4 153
réussis, 745 ignorés.

Lecture des signalements : `railway ssh` puis le fichier ; pas d'export pour l'instant.

## Pas encore

- Déploiement Railway : seulement sur go de Matteo (M1 avant la bascule du site).
