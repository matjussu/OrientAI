# Critères du lot PASS/LAS, écrits avant le code (avenant 2026-10-10-0815, go de Matteo 12041)

Décisions : D1 A, D2, D3, D4 a seulement, D5 précisé, D6, D7, D8 B, D9 (`CONCEPTION-lot-pass-las.md`, section 9 ;
validation de Matteo 12041 relayée par Jarvis le 10/10).

**D5 précisé par Jarvis (10/10, message du 06:54Z, arbitrage technique sans effet sur ce que l'élève entend)** :
écart à la lettre de D5. Les annexes SIES 2, 3 et 6 (nationales) vont dans un JSON à plat sous `src/v2`, sous
`src_v2_sha`, construit par script depuis le tableur brut (sha256 vérifié au test), rendu par la chaîne (`suites`,
`metiers`) et **pas** par `lire_fiche`. Raison : dans la base, un fait SIES n'existe qu'attaché à une fiche
(`graphe_debouches.sante`) et `lire_fiche` le rend sur chaque fiche ; ces constantes nationales s'y répéteraient sur
287 ou 513 fiches. La base neuve porte le PAR FICHE seulement : bloc Parcoursup (720 fiches), B31, C1, rentrée corrigée.

## 0. Témoin de construction (fait avant le code)

Sur `git archive 2dfc1f78`, réseau coupé, sorties dans le scratchpad (les sorties par défaut écrivent dans
`data/processed/`, lien vers le dépôt principal) : corpus B-2 `61b1a3f137de` (égal au manifeste de prod), base
canonique **`f6caa8588d94`** (égale à la prod ; sha du fichier `dd6a05f474db`, non reproductible, déjà connu). Le code du
lot devra redonner, à règles du lot neutralisées par leurs leviers, ce même canonique (sinon une différence vient
d'ailleurs que du lot).

## 1. Base neuve (construction)

- **B-1, B31** : la règle de typage lue sur l'intitulé (« CUPGE - » -> `cupge`, « BTS - » -> `bts`) ne s'applique qu'aux
  fiches que les autres règles rangent en `autre`. Changements de type attendus, mesurés avant le code
  (`mesures/b31_changements_attendus.py` -> `.json`) : **11**, 9 `autre -> cupge` et 2 `autre -> bts`
  (`psup_app:45640`, `psup_app:45918`). Contrôle de construction : la liste des changements de type entre la base de prod
  et la base neuve est **égale** à cette liste ; levier `b31_prefixe_partout` (la règle s'applique sans la condition :
  798 PASS et LAS deviennent `licence`), le contrôle rougit.
- **B-2, bloc « Accès santé »** : pour chaque fiche PASS ou LAS, deux valeurs neuves lues dans la page en cache (source
  `page_publique_parcoursup`, relevé du 25/09/2026) : filières candidatables, lien de la page des places. Contrôle :
  720 fiches avec bloc (271 PASS, 449 LAS), 80 sans, comptés indépendamment par `mesures/bloc_acces_sante.py` ; titre
  lu en h3 ET en h4 (témoin : 0 page sans bloc qui contient la chaîne). Levier `sante_bloc_h4_seul` : 64 pages perdues,
  le contrôle rougit.
- **B-3, C1** : plus aucune raison « faculté partenaire non identifiée » ; une fiche hors du panel dit « hors du panel »
  (le lien de la fiche porte le reste). Contrôle : 0 occurrence.
- **B-4, rentrée corrigée (D4)** : chaque capacité porte l'entrée en 2e année qu'elle vise, relue dans le document :
  Bordeaux « rentrée universitaire 2026/27 : capacité d'accueil en vue d'admission en 2e ou 3e année » -> septembre
  2026 ; Lille « pour la rentrée universitaire 2026 » -> septembre 2026 ; Lyon 1 (lecture visuelle « 2026-2027 », CA du
  23/09/2025) -> septembre 2026 ; Montpellier « DFGS2 en 2026-2027 », « inscrits en 2025-2026 » -> septembre 2026 ;
  Nantes (CAC du 19/09/2025, « 2026-2027 », lecture visuelle) -> septembre 2026 ; Paris Cité « Pour la rentrée
  universitaire en filière en 2026-2027 » -> septembre 2026 ; Sorbonne Paris Nord « pour l'année 2026-2027 (étudiants
  inscrits en accès santé en 2025-2026) » -> septembre 2026 ; Aix-Marseille « pour la rentrée 2024 » -> septembre 2024
  (dit périmé) ; Toulouse « NUMERUS APERTUS PASS-LAS 2025/2026 », document du 21/07/2025 -> **non précisé par le
  document**, dit tel quel. Aucune autre capacité n'est ajoutée (D4 a).
- **B-5, neutralité** : hors des fiches PASS et LAS et des 11 fiches de B31, aucune valeur, aucun fait, aucun lien ne
  change (comparaison table par table avec la base de prod, liste des écarts commitée).

## 2. Données nationales à plat (`src/v2`, sous `src_v2_sha`)

- **N-1** : `sante_national.json` porte les annexes 2, 3 et 6 du tableur SIES NF 2025-31 (sha256 `9b7597b93fcd...`
  vérifié par le constructeur), et pour chaque bloc sa portée **dans la donnée** : « national, néo-bacheliers inscrits
  en 2022, session 2024 », la source et son lien. Test : chaque nombre du JSON est relu cellule par cellule dans le
  tableur brut (ouvert par le test) ; un chiffre qui diverge fait rougir ; levier `sante_national_altere` (un chiffre
  changé dans la donnée chargée) : le test rougit.
- **N-2** : les règles nationales (R631-1, R631-1-1, arrêté du 4/11/2019 art. 3 et 6, arrêté IFMK art. 2) sont des
  phrases recopiées des copies sous `data/raw/pass_las/global/`, dont le sha256 est noté dans le JSON et vérifié au test
  quand la copie est présente.

## 3. Sorties d'outils (hors ligne, gratuits, testés avant l'éclaireur)

- **K0, accès** : `mesures/acces_pass_las.py` rejoué sur le code et la base du lot. A1 à A7 et C1 passent au vert ;
  aucune case verte ne devient rouge ; cases ajoutées : « PACES », « LAS 2 », « terminale en 2027 », `suites` et
  `metiers` sur les 5 métiers. A8 (repli lexical) est relu, pas compté.
- **K-outil-1** : `metiers` sur un PASS ou une LAS (fiche ou mention) ne rend **aucun** métier : phrase fixe puis chaîne,
  produite par la même fonction que `suites`. Levier `sante_metiers` : la liste de métiers revient, le test rougit.
- **K-outil-2** : pour les 800 fiches, les filières candidatables rendues égalent celles du bloc (compte indépendant
  relu dans les pages) ; 80 fiches : « non indiqué sur la fiche Parcoursup ». Levier `sante_filiere_en_trop`.
- **K-outil-3** : toute sortie PASS/LAS porte le maillon « pour qui » (rentrée 2027 annoncée, aucun texte au JO, date du
  relevé). Levier `sante_sans_pour_qui`.
- **K-outil-4** : la chaîne porte les deux candidatures, « PASS épuise une chance », pas de redoublement en PASS, la
  poursuite dans la mention suivie, l'accès aux formations d'auxiliaire médical sauf kiné. Levier `sante_sans_regles`.
- **K-outil-5** : tout taux est national avec voie, cohorte et session (portés par la donnée) ; « 2 ans » est dit
  « PASS puis LAS 2 ou L2 » ; aucune sortie ne contient « mène à », « débouche sur », « permet d'intégrer » avec une
  filière ou un métier pour objet ; l'annexe 6 n'est rendue que sur demande explicite (paramètre ou métier demandé par
  profil). Levier `sante_deux_ans_redoublement`.
- **K-outil-6** : B31 (section 1, B-1).
- **K-outil-7, Strasbourg (D7)** : les 11 fiches de l'Université de Strasbourg portent la note sourcée (L1 Sciences pour
  la santé ; une LAS ou un PASS validé ailleurs n'ouvre pas la 2e année à Strasbourg), et elles seules.
- **K-outil-8, métier vers voie (D3)** : `metiers` sur médecin, pharmacien, chirurgien-dentiste, sage-femme,
  masseur-kinésithérapeute rend la chaîne à l'envers ; les noms de diplômes viennent d'un texte relu (référence dans la
  donnée).

## 4. Non-régression

- **R-1** : rejeu hors ligne à l'octet de tous les appels d'outils archivés, sur le code ET la base du lot (exigence de
  Jarvis : la base change aussi des types hors PASS/LAS). Chaque appel qui change est classé ; un changement hors liste
  attendue (PASS/LAS, A3 à A5, les 11 fiches de B31) est une régression à expliquer avant l'éclaireur.
- **R-2** : suite hors ligne entière, réseau coupé, verte (hors canary de prod) ; tests adaptés aux changements voulus
  listés un par un dans le commit.

## 5. Réponses (éclaireur, puis rebanc unique) : K1 à K7 de la conception, section 7, inchangés.
