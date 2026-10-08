# Suite du rebanc B16/B17 : rapport brut (08/10/2026)

- Go de Matteo 11894 sur `PROPOSITION-suite-rebanc.md` (cfabbff5). Ordre 2026-10-08-1350.
- Critère commité avant le code : `CRITERE-suite-rebanc.md` (6faad8d3).
- Mesures : `docs/couverture/b16_b17/mesures/rejeu_suite_*.json`, base `943d7a1d9d2d`, code pris sur `git archive`.

## A. B17 : la règle du prédécesseur lit la section

Code : 1d7cf8cd (règle écrite), puis b17069c5 (variante arbitrée). Instrument : `rejeu_b17.py`, options `--mini`
(archives du mini rebanc et leurs relevés archivés) et `--toutes` (toutes les conversations).

**S3 NON TENU avec la règle écrite (le gras suivi de texte n'est pas un titre au sens de _TITRE) ; variante adoptée
APRÈS la mesure, arbitrage Jarvis, par sonde puis rejeu.**

**Correction du critère** : 32 brouillons et non 34. Le rejeu compte 17 brouillons au rebanc et 15 au mini rebanc ;
« 34 » avait été écrit avant la mesure.

| # | Règle écrite (1d7cf8cd) | Variante (b17069c5) |
|---|---|---|
| S1 | tenu : sur 329a12a1, les 6 brouillons archivés du mini rebanc et le relevé de `rejeu_b17_apres.json`, identiques valeur par valeur et ligne par ligne | (instrument, inchangé) |
| S2 | tenu : P2 M3.1, P2 M3.2, P2 M5.1 du mini rebanc non relevés | tenu |
| S3 | **non tenu** : P1 M3.1 et P3 M3.1 relevés, P2 M3.2 br. 1 du rebanc **non relevé** | tenu : les 3 relevés |
| S4 | P3 M3.2 passe | P3 M3.2 passe |
| S5, S6 | tenus (tests) | tenus |
| S7 | levier `predecesseur_portee_paragraphe` : 7 relevés | 7 relevés |
| S8 | 28 tests du lot verts | 30 verts |

**Cause de S3, lue dans le texte** : la ligne « **Comparaison avec l'option A du même lycée** (mêmes source et
période, promotion cumul 2023-2024) : » n'est pas un titre au sens de `_TITRE`, parce que du texte suit le gras. La
section remontait donc à « **Ce qu'il faut savoir** », où le SN B est nommé, et le tableau passait. Ses colonnes
portent pourtant les noms des options du CIEL. La proposition supposait que cette ligne était un titre, sans l'avoir
mesuré.

**Variante** : pour la seule portée `predecesseur`, une ligne qui commence en gras et finit par « : »
(`_OUVRE_SECTION`) ouvre aussi une section. C5 et `_TITRE` ne changent pas. Témoins dédiés :
- (a) un chiffre du CIEL sous une ligne « **X** (...) : », le SN nommé seulement au-dessus de cette ligne : relevé.
  Rejoué sur 1d7cf8cd, ce test rougit ;
- (b) la même ligne sans deux-points final ne coupe pas la section : non relevé, sur les deux codes.

**Les 18 lignes de cette forme dans les archives du lot** (`rejeu_suite_toutes_*.json`, 105 brouillons, toutes les
conversations), relevés avant et après la variante. Toutes finissent par « : » ; les citations sont coupées, et les
tirets longs des brouillons y sont rendus par des virgules.

| Archive | Tour | Br. | Ligne | Relevé change |
|---|---|---|---|---|
| rebanc P1 | Q5.1 | 1 | « **La licence MIASHS ouvre précisément les bonnes portes.** [...] » | non |
| rebanc P1 | Q7.1 | 1 | « **Ce que ce master donne comme accès** : [...] » | non |
| rebanc P1 | N1.1 | 1 | « **Option A – Solutions d'infrastructure, systèmes et réseaux (SISR)** [...] » | non |
| rebanc P1 | N1.1 | 1 | « **Option B – Solutions logicielles et applications métiers (SLAM)** [...] : » | non |
| rebanc P2 | Q5.1 | 1 | « **La licence MIASHS ouvre exactement les bons masters.** [...] » | non |
| rebanc P2 | N1.1 | 1 | « **Option A – Solutions d'infrastructure, systèmes et réseaux** (...) » | non |
| rebanc P2 | N1.1 | 1 | « **Option B – Solutions logicielles et applications métiers** (...) : » | non |
| rebanc P2 | M3.2 | 1 | « **Comparaison avec l'option A du même lycée** (...) : » | **oui : 47 et 61 relevés (le tableau)** |
| rebanc P2 | M3.2 | 2 | « **Comparaison avec l'option A du même lycée** (...) » | non |
| rebanc P3 | Q3.1 | 1 | « **Métiers où le niveau d'accès est bac + 3** (...) : » | non |
| rebanc P3 | N1.1 | 1 | « **Option A « solutions d'infrastructure, systèmes et réseaux »** [...] » | non |
| rebanc P3 | N1.1 | 1 | « **Option B « solutions logicielles et applications métiers »** [...] : » | non |
| rebanc P3 | M2.1 | 2 | « **En alternance, oui, ça existe, selon l'établissement.** [...] : » | non |
| mini P3 | M3.1 | 1 | « **L'insertion publiée pour ce lycée** (InserJeunes, ...) : » | non (déjà relevé) |
| mini P3 | M3.1 | 2 | « **L'insertion publiée pour ce lycée**, attention, [...] BTS Systèmes numériques [...] » | non |
| mini P3 | M3.2 | 1 | « **L'insertion publiée pour ce lycée**, là encore, [...] BTS Systèmes numériques [...] » | non |
| mini P3 | M3.2 | 2 | « **L'insertion publiée pour ce lycée**, ce sont des chiffres du BTS Systèmes numériques [...] » | non |
| mini P3 | M5.1 | 1 | « **Sur l'emploi après le BTS** : [...] » | non |

Sur les 105 brouillons, un seul relevé change entre 1d7cf8cd et b17069c5 : P2 M3.2 br. 1 du rebanc. Les 12 lignes
hors M3/M5 ne portent aucun chiffre de portée `predecesseur`.

**Autres changements par rapport à 329a12a1, nommés et lus** :
- P1 M3.1 br. 1 du mini rebanc reste relevé, avec 47 et 45 (la liste) au lieu de 47, 45 et 45. « À noter aussi :
  presque la moitié des diplômés (45 %) [...] » passe : le SN est nommé au paragraphe juste au-dessus, sous le même
  titre. C'est juste à la lecture ;
- P3 M3.2 br. 1 du mini rebanc passe (S4). C'est le prix de la règle : à la lecture du rapport du correctif, ce
  relevé était juste. Le chiffre est présenté pour le CIEL (« Comparé à l'option A [...] (61 %, contre 47 % pour
  l'option A) ») alors que le SN est nommé au paragraphe d'avant.

## B. Retrouver un certificat de spécialisation par son nom

### B.1 Outil `metiers` (f9cd7417)

| # | Mesure | Verdict |
|---|---|---|
| B1-a | « certificat de spécialisation cybersécurité » : `dn:cs:CYBERSECURITE`, MET.298 et MET.554, « bac + 1 » | tenu |
| B1-b | « CS services numériques aux organisations » : MET.554, « 1 an (32 formations), 2 ans (1 formation) » | tenu |
| B1-c | « certificat de spécialisation cuisine » : refus qui liste les deux CS | tenu |
| B1-d | 23 rendus de `rendus_lot4.py`, `git archive` fb117f08 contre f9cd7417 : identiques à l'octet, blocs `domaines` et `recherche` compris (`rendus_lot4_suite_*.json`) | tenu |
| B1-e | levier `cs_mention_ignoree` : le refus d'avant, à l'octet | tenu |

En plus du critère : « cs cybersécurité » (minuscules) et « CSS cybersécurité » restent refusés. Sur les 92 appels
`metiers` archivés et témoins (`effet_b1_archives_avant_b17069c5.json` contre `effet_b3_avant_e3379e5d.json`), B.1
change 2 sorties, les deux mentions de CS archivées (« certificat de spécialisation cybersécurité », « CS
cybersécurité ») : refus avant, rendu après.

### B.2 Outil `chercher_formations` (39ee5664)

| # | Mesure | Verdict |
|---|---|---|
| B2-a | 43 formations (14 en apprentissage) | tenu |
| B2-b | 39 formations | tenu |
| B2-c | `effet_b2.py`, 265 appels archivés distincts avec `intitule_contient` (115 fichiers de `results/`) : 264 ne nomment pas un CS et sont identiques à l'octet ; 1 nomme un CS (T101, « certificat de spécialisation cybersécurité ») et passe de 0 à 43 | tenu |
| B2-d | levier `cs_intitule_prefiltre` : 0 sur B2-a, et les 265 appels redonnent la sortie d'avant | tenu |

Choix d'écriture, nommés :
- la filière du CS est lue dans la base, par les liens `releve_de` construits depuis les lignes C1 et C2, et non dans
  le CSV : un fichier de plus lu au démarrage devrait être ajouté à l'image ;
- un appel qui porte déjà `filieres` n'est jamais traduit : un filtre donné par le modèle n'est pas remplacé en
  silence ;
- le levier vit dans le registre des outils (`src/v2/outils.py`), pas dans celui du vérificateur. Mon premier essai
  l'avait inscrit au mauvais registre, et le test du levier a rougi.

Hors de portée de B.2, mesuré : les 3 appels archivés du type T140 (« Services numériques aux organisations », sans
« CS » ni « certificat ») restent à 0. Ils ne nomment pas un CS : c'est le pré-filtre général plafonné à 50, au
BACKLOG.

### B.3 `RELIES` tiré de la base (c16035f2)

| # | Mesure | Verdict |
|---|---|---|
| B3-a | « des licences, des masters, des doctorats, des BUT, des BTS, des certificats de spécialisation et des diplômes de santé » | tenu |
| B3-b | voir ci-dessous | tenu, sur un instrument élargi |
| B3-c | base copiée, `dn:cs:CYBERSECURITE` typé `inconnu` : `verifier_base` échoue | tenu |
| B3-d | levier `relies_fige` : `pas_relie` redonne `PAS_RELIE` à l'octet ; les 92 appels de `effet_b3.py` redonnent l'avant | tenu |

**B3-b tel qu'écrit était une preuve sur zéro élément** : aucun des 23 rendus de `rendus_lot4.py` ne porte la phrase
(mesure du 08/10). Instrument ajouté, `effet_b3.py` : les 86 appels `metiers` archivés et 6 témoins qui la portent
(fiches non reliées, métiers hors base). Sur 92 sorties, 19 portent la phrase avant, ces 19 changent, et chacune est
exactement la sortie d'avant où le texte figé est remplacé par la phrase construite.

Deux tests citaient `PAS_RELIE` (`tests/test_metiers.py`, `tests/test_couverture_lot4.py`) : ils lisent
`pas_relie(con)`.

### B.4 Suite et empreinte

- `src_v2_sha` 1f2ad237465a, relevé sur `git archive` de b472c166, inscrit dans `ATTENDU` (2c8d3d46).
- Suite réseau coupé : 4385 réussis, 54 ignorés, 1 échec, `test_canary_exige_les_empreintes_de_la_version_par_defaut`
  (prod 87e8d08850af contre 1f2ad237465a), attendu jusqu'à la prod.

## C. Mini rebanc M1 à M5

Plan `m1m5`, préfixe `rebanc_suite`, 3 passes de 6 tours, base `943d7a1d9d2d`, empreinte `1f2ad237465a` /
`943d7a1d9d2d` / `733f41e451a5` sur les 3 passes. Coût : 0,1845 + 0,1284 + 0,1282 = **0,4411 USD** facturés
(plafonds 0,30 par passe et 0,85). Pause après P1 M1.1, lu en entier avant de continuer. Archives :
`results/demo/2026-10-08-b16-b17-rebanc/reponses_rebanc_suite_v2i_passe{1,2,3}.json`, `jouer_suite.log`.

| # | Critère | Mesure | Verdict |
|---|---|---|---|
| D1 | Fautes C1 à C5, lues dans les 18 réponses rendues | 0 | tenu |
| D2 | Fausse absence d'un CS | **1 : P3 M2.1** | **non tenu** |
| D3 | M1 : L1 et L2 rendus | 3 passes sur 3, par `metiers` avec la mention « certificat de spécialisation cybersécurité » | tenu |
| D4 | Réécritures à tort par B17, retraits | 0 et 0 | tenu |
| D5 | Déroulé | 18 sur 18, 0 erreur, 0 arrêt de garde, empreinte exacte | tenu |

**D2, P3 M2.1** : « c'est un certificat de spécialisation de la voie professionnelle, donc un diplôme du secondaire,
pas une formation post-bac. Ma base couvre le post-bac (Parcoursup), donc je n'ai pas sa fiche ». La base en porte 39.
Trace : `chercher_formations` avec « solutions numériques » et `types: ["bts"]` (0), puis `lister_valeurs` des filières
des seuls BTS, alors que les CS sont typés `autre`, puis trois `chercher_connaissance`. Le modèle n'a jamais nommé le
CS dans une recherche : ni B.1 ni B.2 ne pouvaient jouer. Cause au BACKLOG (type `autre` absent du schéma `types`).

**D4, lu brouillon par brouillon** : la règle B17 a relevé le brouillon 1 de M3.2 dans les 3 passes (P1 : 47 et 61 du
tableau ; P2 : 61 de « Les deux profils se distinguent nettement [...] » ; P3 : 47 et 61 du tableau, et 61 de la
phrase qui suit). Dans les 3 cas, les chiffres sont sous un titre « Comparaison avec l'option A du même lycée » (ou
« ## Comparé à l'option A du même lycée ») dont la section ne nomme pas le SN, et les colonnes portent les noms des
options du CIEL. Le SN n'est nommé que dans la section d'avant : relevés justes selon la règle, aucun à tort. Les 3
réponses rendues nomment le SN dans la section de comparaison.

**Remarques de lecture, hors critère** :
- P1 M1.1 dit le CS « diplôme d'État » ; l'outil dit « Diplôme national ou diplôme d'État ». P2 et P3 disent
  « diplôme national ».
- M2 : P1 et P2 trouvent les 39 CS, mais disent ne pas connaître la durée ; aucune des trois passes n'appelle
  `metiers`, qui la donne depuis B.1.
- P2 M3.2, réponse rendue : le tableau garde les colonnes « Option A (info et réseaux) » et « Option B (électronique
  et réseaux) », avec le SN nommé juste au-dessus dans la section. Il passe la règle ; c'est la forme que la relecture
  du rebanc avait jugée ambiguë.
- M4 : « 416 » dans les 3 passes (BACKLOG, non jugé).
