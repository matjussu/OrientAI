# B733 : programmes homonymes d'une même école (rapport, 29/11/2026)

Ordre 2026-11-29-1626, Claudette 2. Mesure et proposition (temps 1) : `~/projets/clairiere/ref/b733-mesure-2026-11-29/PROPOSITION.md`,
validée par Jarvis le 29/11 (order-unblock, points a à d). Rien en prod, la base servie n'est pas remplacée.

## Ce qui change

- Base, étape C : deux colonnes dans `formation`, `etablissement_parcoursup` et `intitule_parcoursup`, copiées mot pour
  mot de la cartographie du catalogue lu (`etab_nom`, `nm`), blancs normés, vides hors catalogue
  (`session_catalogue.noms_parcoursup_par_gta`, `base_etape_c.poser_noms_parcoursup`, schéma `src/base_c/__init__.py`).
  L'intitulé ne change pas.
- Claire (`src/v2/outils.py`) : le regroupement des homonymes (`_grouper_homonymes`) compare aussi ces deux champs ; une
  ligne de liste d'un groupe homonyme reçoit « (sur Parcoursup : ...) » avec le ou les champs qui diffèrent dans le
  groupe (`marque_parcoursup`, seul endroit de la forme du rendu) ; `lire_fiche` dit toujours « Nom sur Parcoursup : ... ».
  Rien sur l'ordre des listes ni sur `src/base_c/outils.py` (terrain de B722). Une base sans les colonnes s'ouvre : ses
  fiches n'ont pas de nom Parcoursup.
- Levier `ORIENTIA_SABOTAGE_V2=homonyme_sans_parcoursup` : regroupement et ligne d'avant.
- Le texte mot pour mot est celui de la base ; la sortie d'outil remplace les tirets longs par des tirets simples, par la
  règle commune de toutes les sorties (`Outils.executer`, relecture du 18/11, point 7) : « Droit – Economie et gestion »
  sort « Droit - Economie et gestion ».

## La base neuve

`~/projets/clairiere/ref/b733-construction-2026-11-29/base_etape_c.sqlite`, fichier 9956b97769a3, empreinte canonique
fa27712ecab1, lecture seule. Construite par `docs/couverture/b733/construire.sh` sur le commit a22ed5a3, catalogue 2026.

- Corpus refait identique à l'octet à celui de la base servie : a f799e7273867, b1 707cde59f770, b2 4c4e1dd50528
  (contre `ref/v3b-construction-2026-11-19d/sha.txt`) ; manifeste du catalogue d1d1264f41d9, celui de la base servie.
  Fondement : entre 7ff1057d (code de la base servie) et main, la chaîne ne diffère que par deux fichiers qu'aucun de ses
  modules n'importe (mesure du 29/11).
- Étape C 344 s, pic 3,05 Go ; contrôles verts en 146 s, les deux mêmes alarmes que le 19/11.
- Deux arrêts en route, sans effet sur la base : B1 coupée par la garde mémoire (1 003 Mo disponibles sous le seuil de
  1 024, Mistral Vibe ouvert), relancée après sa fermeture par Jarvis sur accord de Matteo (16077), seuils inchangés ;
  quatre bruts du verrou absents du décor (SISE 2024-25, trois bruts métiers), retrouvés à la bonne empreinte et vérifiés
  par `chemin_verifie` avant la relance.

Comparaison avec la base servie 6c6761484548 (`docs/couverture/b733/comparer_bases.py`, sortie dans
`comparaison_6c6761484548.txt` à côté de la base ; instrument vérifié sur une copie jetable à une valeur changée : vue,
code 1) :
- 17 tables identiques ligne pour ligne, vues identiques ;
- `formation` : 35 049 lignes de chaque côté, identiques sur les colonnes d'avant ; les deux colonnes ajoutées sont
  remplies pour 25 329 fiches, toutes les `psup` (14 094) et `psup_app` (11 235), aucune `mm` ni `univ` ;
- `meta` : le compte neuf `noms_parcoursup_poses` (25 329) et les chemins du dossier de travail ; empreintes du corpus et
  de la table d'inclusion identiques.

## Comptes, avant et après (code de Claire, `comptes.py`, `comptes.txt` à côté de la base)

| | base servie | base neuve |
|---|---|---|
| groupes homonymes | 1 067 (2 564 fiches) | 870 (1 996 fiches) |
| dont « rien ici ne les distingue » | 1 052 | 858 |
| dont hors masters | 217 (601 fiches) | 23 (47 fiches) |
| lignes avec « (sur Parcoursup : ...) » | 0 | 576 |

Les 23 restants : 11 groupes de fiches d'université hors Parcoursup (B761) et 12 groupes Parcoursup dont le catalogue
donne le même nom aux fiches (dont 2 rangés à tort sous une seule commune, B762). Leur phrase ne change pas. Les 835
groupes de masters ne bougent pas (B760).

Témoin des 39 pages en cache des groupes eux-mêmes (`ref/b733-mesure-2026-11-29/temoin_39_pages.json`) : libellé de la
page égal à `nm` 39 sur 39 ; `etab_nom` d'un seul tenant dans le titre 37 sur 39, les 2 autres (EPITA 48340, 48341) ont
les mêmes mots, la page intercale « EPITA Bachelors » entre eux.

## Relecture par type (`relecture.txt` à côté de la base, outils ouverts comme la prod v2w)

- Ingénieur : CY Tech Cergy, cinq lignes distinctes, « option Physiques », « option Économie Finance », « Génie Civil »...
  Le nom d'établissement Parcoursup y est répété (« CY Tech - Cergy (95) ») parce qu'une des cinq le porte autrement
  (32077, « / ISAE-Supméca ») : long, exact, comme décidé. ESTIA Bidart « Prépa intégrée » contre « mention Espagnol » ;
  EFREI et SupBiotech à Villejuif.
- Licence : Aix « Histoire de l'art » contre « Archéologie ». Sciences Po double licence Histoire : toujours « rien ici
  ne les distingue », sans marque Parcoursup.
- École de commerce : EDC « French track », « International track », « Luxury Management Track » ; emlyon « Global BBA -
  Campus de Lyon » contre « Parcours Talents - (Distanciel) » ; Audencia Nantes et Saint-Ouen, parcours francophone et
  anglophone.
- `lire_fiche` : la ligne « Nom sur Parcoursup » sous l'en-tête, pour une fiche homonyme ou non ; absente d'un master.

## Tests

- `tests/test_b733_noms_parcoursup.py`, 8 tests : étape C (mot pour mot, fiches hors catalogue, schéma), rendu isolé,
  trois paires de l'ordre, levier, groupe non séparé, `lire_fiche`. Témoin positif : le test des trois paires ROUGIT sur
  la base servie (`B733_BASE` = 6c6761484548, « assert False »), avant la construction.
- `tests/test_relecture_prod_moteur.py`, R1 : deux témoins reposaient sur des groupes que le catalogue sépare désormais
  (Lannion, PSB, Lyon 2) ; remplacés par des groupes qu'il ne sépare pas (Sciences Po, BUT Carrières sociales de l'IUT de
  Paris), levier R1 compris.
- `tests/api/test_fiche_ecole_b.py` : un test neuf, l'alignement de la référence sur la base attendue (section plus bas).
- Suite complète : voir la section suivante.

## Suite complète

`docs/catalogue/v3b/construction/suite_locale.sh` (un fichier par processus, garde mémoire et disque), sous
`/tmp/clairiere-lourd.lock`, base 9956b97769a3, catalogue 2026 : **tête c87c9698, 342 fichiers, 6 896 tests verts,
0 échec, 71 sautés** (journal : `suite_finale.log` à côté de la base). Les 71 sautés tiennent au décor (bruts absents :
RNCP, corpus ROME et France compétences, base de C5) ou à une adhésion (`V3B_BASE_CONSTRUITE`), aucun à l'empreinte de
la base (raisons relues le 29/11). Commits après la suite : ce rapport seul.

Contrôles globaux de la base et leurs leviers (`tests/test_v3b_controles_globaux.py`, `V3B_BASE_CONSTRUITE` = base
neuve, copie jetable) : 7 verts en 8 min 30 (`temoins.log`).

Trois passes ont été nécessaires, chacune arrêtée au premier échec :
1. `test_metiers.py` : l'empreinte attendue de la v2w (`ATTENDU_V2W`, `docs/prod/empreintes_attendues.json`) n'était
   pas encore posée ; posée comme aux lots précédents (code relevé sur `git archive`, témoin sur main).
2. `test_relecture_v3b.py`, point 3 : ses témoins (les 8 licences CNAM INTEC, Lannion) sont désormais séparés par le
   catalogue ; reposés sur des groupes restés homonymes, levier compris. Le cas « N autres ont la même ligne que
   celle-ci » n'a plus d'exemple dans la base (les 12 groupes où la sélectivité ou le lieu diffèrent ont 2 fiches).
3. Passe verte, mais 40 tests de `tests/api/test_fiche_ecole_b.py` SAUTÉS : voir la section suivante.

## La fiche d'école s'éteignait avec la base neuve (trouvé par les sauts, corrigé)

`src/api/fiche_ecole_ref.json` et les vecteurs de son contrat (`docs/catalogue/v3b/fiche_ecole_b/vecteurs.json`)
portent l'empreinte de la base dont ils sont tirés (6c6761484548). `src/api/fiche_ecole.py` (`_entree`) n'en lit rien
quand la base servie a une autre empreinte : servie avec la base neuve, la fiche d'école du site passait en repli, sans
erreur, et ses tests sautaient. Les deux fichiers sont régénérés sur la base neuve (`python -m src.collect.fiche_ecole_ref`,
`extraire_vecteurs.py`) : 379 fiches et tous les vecteurs identiques, seule l'empreinte change ; `test_fiche_ecole_b.py`
42 sur 42. Nouveau test `test_reference_et_vecteurs_tires_de_la_base_attendue_par_le_code` : compare ces deux empreintes
à `ATTENDU["base_sha256"]` sans aucune base locale ; témoin, sur l'état d'avant la régénération il refuse.

Leçon : une base neuve se livre avec tout fichier servi qui porte son empreinte. Recherche faite le 29/11 dans `src`
(`.py`, `.json`) et `scripts/prod` : seul ce fichier en porte une qui commande un comportement ; les autres mentions de
6c6761484548 sont des commentaires.

## Ce qui n'est pas fait

- La recherche (`chercher_formations`, `trouver_formation`) ne lit pas les noms Parcoursup (les mots de recherche de
  `_indexer` sont inchangés), volontairement : pas de changement de sélection ni d'ordre, terrain de B722. Ce que cela
  coûte, mesuré le 29/11 (`recherche_global_bba.txt` à côté de la base) : « emlyon Global BBA » ne rend aucune fiche
  emlyon dans les 5 premiers, « EDC International track » ne rend pas psup:31981 dans les 15 premiers. Ouvert en B763.
- Aucun appel payant, aucun banc.

## Mise en prod : non faite, ce qu'elle demandera

Base, code et références vont ensemble. Merger cette PR met en prod un code qui exige la base 9956b97769a3
(`ATTENDU_V2W`, canary) et une référence de fiche d'école tirée d'elle. À merger avec l'envoi de la base sur le volume
et la variable `ORIENTIA_BASE_C_PATH`, jamais avant, sur go de Matteo. Après la mise en prod : `/health` doit porter
`src_v2_sha` 673597207c53, `base_sha_fichier` 9956b97769a3 et `fiche_ecole.actif` vrai ; puis `clairiere/moteur` remis
au commit déployé et sa base pointée vers la neuve (règle « moteur = prod »).
