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

### Écriture mesurée : bloc `signalements_ecriture` de `/health`

Un fichier témoin écrit, relu puis supprimé dans le dossier des signalements, au démarrage puis au plus toutes les
5 minutes : `{"ok": true, "mesure_le": ...}`, ou `{"ok": false, "raison": ..., "mesure_le": ...}`. Dernière clé de
`/health` : l'ordre de `v2` et `mistral_cle`, que les moniteurs externes cherchent, ne bouge pas. Le canary
(`scripts/prod/canary_health.py`) rougit si le bloc dit l'écriture impossible, et s'il manque alors que le fichier
d'empreintes porte `"exige_signalements_ecriture": true`. **Ce drapeau est à lever une fois ce moteur déployé** :
avant, la prod n'a pas le bloc. Preuves : `tests/api/test_signalements.py` (dossier passé en lecture seule dans le même
test : vert puis rouge, raison `PermissionError`), `tests/test_canary_health.py`.

## C5 : fiche formation visuelle (contrat C5-fiche du site, sections 2, 2 bis et 3)

Ajouts seulement, dans `src/api/fiches.py` et `src/api/forme.py` ; `src/v2` n'est pas touché.
- `GET /v2/fiches`, chaque fiche : `selectivite`, `prepa_integree`, `lieu` (avec le nom de département le plus fréquent
  de la base pour son code), `rubriques.taux_acces_serie` (2 sessions visibles au moins), `rubriques.boursiers`,
  `rubriques.academie`, et `insertion` au niveau de l'établissement seulement (C5-bis, décision de Matteo 12803 : la
  ligne de rang 1 de `insertion_lue`, chiffres non nuls ; jamais le national). Une clé absente vaut « on ne sait pas ».
- Trame `formations`, chaque formation : `selectivite`, `prepa_integree`, `cout` (le même que `rubriques.cout` de la
  route). Une panne de ces ajouts est journalisée, jamais fatale : la trame d'avant C5 est rendue.

Couverture sur la base de prod 8f1827b322de (3 945 fiches, 16/10) : sélectivité 3 465, prépa intégrée 11, lieu 3 927,
série du taux 2 817, boursiers et académie 2 939, insertion 942 (973 formations ont une ligne ; 31 n'ont aucun des
chiffres retenus pour leur dispositif, la clé est absente).

Vecteurs : `docs/clairiere/vecteurs/C5-fiche.json`, copie à l'octet de celle du site (empreinte épinglée dans
`tests/api/test_fiches_c5_base.py` et `empreintes-C5.json`). Garanties (contrat, section 6) :

| Garantie | Test | Levier |
|---|---|---|
| G-C5-1 champs existants inchangés | route sur les 3 945 formations, clés de C5 retirées, identique à celle du code de `fb5bf25d` rejoué dans un processus à part sur une copie extraite du commit ; trames des vecteurs SSE identiques à l'octet hors ajouts | `fiches_c5_modifie_existant` |
| G-C5-2 jamais le national (remplace G-P5) | aucun `insertion_nationale_*` dans la sortie, sur la miniature et sur les 3 945 formations ; insertion égale à la ligne de rang 1 | `fiches_insertion_nationale` |
| G-C5-3 valeurs des vecteurs | les 10 vecteurs à formation rejoués : fiche et ajouts de la trame identiques | `fiche_chiffre_invente` (étendu aux chiffres de C5) |
| G-C5-4 `src/v2` intact | `git diff --quiet fb5bf25d -- src/v2` | structurelle |

Les tests sur la vraie base lisent `C5_BASE` et sont sautés, avec la raison, si elle manque ou n'est pas celle des
vecteurs (la CI ne l'a pas).

## Pas encore

- Déploiement Railway : seulement sur go de Matteo (M1 avant la bascule du site).
