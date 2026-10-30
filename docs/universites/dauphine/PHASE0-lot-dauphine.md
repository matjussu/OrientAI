# Lot Dauphine : phase 0 (30/10)

Ordre 2026-10-30-0840 (Jarvis, plan validé par Matteo 13829, lancement 13830). Phase gratuite : 0 USD, aucun modèle,
aucune requête vers le site, aucune écriture dans une base. Branche `feat/dauphine-lot` (worktree `OrientIA-wt-dauphine`).
**Décisions rendues le 30/10 (section 2.0) : GO lot.**

## 0. En bref

- Contre la base de prod v2s (a54f69f9a042), Dauphine passe de **8 à 21 formations présentes**. Le « hors domaine »
  tombe de 13 à **0**, et les 13 formations qui avaient une clé de fiche sont toutes entrées avec P1 et P2.
- **142 formations restent absentes**, toutes « pour une autre raison » : 90 M2, 26 L2 ou L3, 23 M1 ou programmes sans
  ligne MonMaster, 3 diplômes d'établissement. **0 d'entre elles a une clé de fiche**, 117 n'ont qu'une clé de diplôme
  (InserSup) et 25 n'en ont aucune.
- **Le témoin tient sur la v2s** : pour « que faire après la L1 MIDO ? », la base seule donne 0 poursuite et 0 métier.
  Le contrôle positif, une licence nationale (psup:10001), donne 59 poursuites et 7 métiers. Avec le site : 22 formations
  atteintes en 4 sauts et 21 métiers « selon l'université ».
- Décisions (30/10) : U2 = C, U3 = A, U5 = C, U8 = A, U4 hors lot ; plafond de recette 16,50 USD accordé. Le critère du
  témoin est corrigé par Matteo : après une L1, on attend les poursuites (L2, L3, puis masters), pas des métiers
  (section 3.2).

## 1. Point de départ et re-rattachement

### 1.1 Branche

`feat/dauphine-lot` part de `origin/main` 7abafae2 (la v2s en prod), puis fusionne `docs/cartographie-dauphine`
7aeeee93 : commit de fusion 66aa08c2, annoncé à Jarvis avant le geste et accepté par lui. Le seul conflit portait sur
`docs/couverture/BACKLOG.md`, où les deux branches ajoutaient une section en fin de fichier ; les deux sections sont gardées.
Pourquoi une branche neuve plutôt que fusionner main dans la branche docs : la branche docs reste l'état figé du 22/10,
auquel le rapport de cartographie renvoie. Les 24 tests hors ligne de `tests/universites` passent après la fusion.

### 1.2 Ce qui a changé dans le code de mesure

- `dauphine_rattacher.py` : la liste des disciplines hors base était écrite en dur, telle que mesurée le 22/10 sur
  8f1827b322de. Elle se mesure désormais sur la base passée en `--base` : une discipline MonMaster est couverte si au
  moins une de ses lignes est dans la base. Sur la v2s, aucune discipline n'est hors base, et la liste figure dans
  `rattachement.json` (`reference.disciplines_monmaster_hors_base`). Une ligne Parcoursup absente n'est plus classée
  « hors domaine » par défaut, faute de discipline mesurable dans le CSV.
- `dauphine_question_type.py` : le témoin ne comptait que les liens `poursuite_possible`. Or la v2s porte ses poursuites
  surtout en `compatible_reglementaire` (3 465 liens, contre 49 `poursuite_possible`, mesuré le 30/10). Sur la v2s,
  l'ancien témoin aurait donné 0 même pour une licence qui a 59 suites. Il compte maintenant les deux natures.

### 1.3 Rejeu

Les sources nationales sont identiques au 22/10 (sha relus le 30/10) : Parcoursup 2025 5bb0e6604c7d, MonMaster 2025
1c82acd573e8, InserSup 4845bf468226. Ce sont aussi celles du manifeste de la v2s. Base :
`~/projets/.orientia-bases-ref/p2_finale_b276_a54f69f9a042.sqlite`, sha relu, ouverte en `mode=ro`. Chaque script a
pris moins de 5 s et au plus 130 Mo de mémoire. Rejeu à blanc du collecteur : 0 requête à faire.

### 1.4 Comptes (30/10, base a54f69f9a042)

| | 22/10 (8f1827b322de) | 30/10 (v2s) |
|---|---|---|
| Présentes | 8 (3 L1 Parcoursup, 5 M1 MonMaster) | **21** (6 fiches L1 pour 7 vœux Parcoursup, 15 fiches M1 pour 19 lignes MonMaster) |
| Absentes, hors domaine | 13 | **0** |
| Absentes, autre raison | 142 | **142** |
| Pages de mention (regroupement) | 26 | 26 |

Les 21 présentes, par voie : 6 par le g_ta_cod Parcoursup, 15 par l'intitulé MonMaster. Les 19 lignes MonMaster qui
citent Dauphine sont toutes appariées, et le vœu de Londres (25819, U9) est dans la base, mais toujours sans fiche sur
le site.

Les 142 absentes, par raison :

| Raison | Nombre |
|---|---|
| M2 (MonMaster recrute en M1) | 90 |
| L2 ou L3 (Parcoursup recrute en L1) | 26 |
| M1 ou programme sans ligne MonMaster, score inférieur à 0,6 | 23 |
| Magistère ou certificat d'établissement | 3 |

Les 23 M1 sans ligne MonMaster sont les diplômes de Dauphine valant grade de master : Finance, Journalisme, Marketing et
stratégie, Management et organisations, Économie et finance, etc. Contrôle : contre les 25 lignes MonMaster de PSL qui ne
citent pas Dauphine, le meilleur score est de 0,25, et aucune n'est appariable. InserSup les porte sous « DIPLOME DE
PARIS-DAUPHINE, MENTION ... ».

Clés des 142 absentes : **0 clé de fiche** (contre 13 le 22/10), 117 clés de diplôme seulement (ligne InserSup de la
mention) et 25 sans clé nationale. Pour les 90 M2 : 25 partagent une mention avec un M1 présent, 50 ont une mention sans
fiche présente et 15 n'ont pas de page de mention.

Métiers. La base porte maintenant 707 nœuds métier, contre 132 le 22/10.

| | 22/10 | 30/10 |
|---|---|---|
| Fiches métier du site (63) : nom exact dans la base | 5 | **13** |
| Fiches métier du site (63) : à relire | 2 | 7 |
| Fiches métier du site (63) : absentes | 56 | **43** |
| Métiers en texte libre (375) : exacts | 12 | 31 |
| Métiers en texte libre (375) : à relire | 10 | 39 |
| Métiers en texte libre (375) : absents | 353 | **305** |

Les sorties sont dans ce dossier : `rattachement.json`, `graphe_metiers.json`, `question_type_l1_mido.json` (inchangé
en chiffres) et `inventaire_dauphine.json`. Celles du 22/10 restent sur la branche `docs/cartographie-dauphine`.

## 2. Décisions pour Matteo

### 2.0 Décisions rendues (30/10)

| Sujet | Décision | Qui, référence |
|---|---|---|
| U2 | **C** : une fiche naît du site seulement si elle se rattache à une clé nationale. Le compte annoncé, 117, ne prenait que la clé InserSup ; avec le M1 de la mention, qui fait partie du texte de C, on arrive à **130** (13 M2 de plus), et **12** restent dehors (lecture (a), Jarvis, 30/10) | Matteo 13835 (« go reco », vocal transcrit, relayé par Jarvis) ; correction du compte le 30/10 |
| U3 | **A** : une ligne `source` par page, aucun changement de schéma | Jarvis, 30/10 |
| U4 | **Hors lot** | Jarvis, 30/10 |
| U5 | **C** : relier après relecture, sinon nœud « selon l'université ». Relecture des 63 fiches le 30/10 : **26 reliées, 37 « selon l'université »** (l'annonce était de 20 et 43, sur la foi d'une correspondance automatique fausse dans les deux sens) | Matteo 13835 ; relecture `lot/metiers_relus.csv` |
| U8 | **A** : même statut que les 9 sources établissement (`ouverte_info_publique`, `licence_etablie = 0`, SUPPOSÉ) ; la construction est autorisée, la prod reste gatée par son go | Matteo 13835 |
| Recette | Plafond total de **16,50 USD**, dont 11,00 hors rejeu conditionnel | Matteo 13835 |
| Témoin | Corrigé : voir la section 3.2 | Matteo 13835 |

Les options et les recommandations soumises suivent. Les chiffres viennent de la section 1.4.

### U2 : une fiche peut-elle naître du site seul ?

Toutes les formations qui avaient une clé nationale de fiche sont déjà dans la base. Le reste du site, soit 142
formations, n'a aucune clé de fiche, donc **sans U2, le lot n'ajoute aucune formation**. Il enrichit seulement les 21
présentes (UE, prérequis, capacités, poursuites vers des formations absentes, qui resteraient des noms sans fiche).

- **A. Non.** Le lot enrichit les 21 présentes, et les poursuites vers les 142 sont citées par leur nom et leur URL
  seulement. Coût faible. Mais la question type ne trouve que 2 des 22 suites de la L1 MIDO en tant que fiches.
- **B. Oui, toutes.** 142 fiches « selon l'université ». C'est la couverture maximale, mais 25 fiches n'ont aucune clé
  nationale (ni Parcoursup, ni MonMaster, ni InserSup), donc aucun chiffre national à leur côté.
- **C. Oui, si elle se rattache à une clé nationale** : la clé du M1 de la mention, ou la clé de diplôme InserSup. Cela
  donne 117 fiches qui naissent ; les 25 sans clé restent des noms cités. **Recommandation : C**, l'option intermédiaire
  déjà proposée le 22/10. Chaque nouvelle fiche porte une clé nationale relisible, et l'élève qui demande la suite de la
  L1 MIDO reçoit des fiches. Elle rejoint la Q6 du contrat éco-gestion.

### U3 : provenance par page

Matteo veut l'URL exacte de chaque donnée, soit environ 1 000 pages pour Dauphine. Aujourd'hui, la table `source` a
une ligne par document (34 lignes, avec URL, sha256, date de collecte et statut de licence), et chaque `valeur` pointe
vers une source par `source_id`.

- **A. Une source par page.** Environ 1 000 lignes dans `source`, avec un id par page, l'URL, le sha256 de la page en
  cache et la date de collecte. **Aucun changement de schéma** : les outils qui lisent déjà `source` donnent l'URL telle
  quelle.
- **B. Une colonne d'URL par valeur.** Il faut changer le schéma de `valeur` (1 164 627 lignes) et faire en sorte que
  chaque lecteur la lise.

**Recommandation : A.** Elle rend la même précision, une URL par donnée, sans toucher au schéma. Le coût est de
1 000 lignes de plus dans une table qui en a 34.

### U5 : métiers du site absents de la base

Sur les 63 fiches métier du site, 43 n'ont pas d'équivalent dans la base, et 7 sont à relire.

- **A. Nœuds métier « selon l'université ».** On crée 43 nœuds avec leur source par page, sans code ROME ni chiffre
  national, et l'élève lit « selon l'Université Paris Dauphine ».
- **B. Correspondance relue à la main** vers les 707 métiers de la base. On relie ce qui est relisible, et on écarte le
  reste.
- **C. Les deux** : B d'abord, puis A pour ce qui n'a pas de correspondance.

**Recommandation : C.** Les 13 fiches exactes et les 7 à relire se rattachent aux métiers existants (une relecture de
20 lignes), et les 43 restants deviennent des nœuds « selon l'université ». Sans eux, la question type perd la plupart de
ses 21 métiers. Les 375 métiers en texte libre restent hors du lot : on lit les fiches métier, pas les phrases des
onglets.

### U8 : licence des pages d'université

Dans la base, 9 sources « établissement » ont déjà le statut `ouverte_info_publique` SUPPOSÉ (information publique d'une
administration, CRPA, décision du 02/10, D3). Ce statut est dans `LICENCES_EXPOSEES`, donc il est déjà servi en prod.

- **A. Même statut** : `ouverte_info_publique`, `licence_etablie = 0`, avec le même motif SUPPOSÉ. C'est cohérent avec
  la prod actuelle.
- **B. Attendre une confirmation juridique** avant d'afficher quoi que ce soit du site. Le lot peut alors se construire,
  mais pas aller en prod.

**Recommandation : A pour construire.** La mise en prod reste gatée par son go, comme toujours, et la question
juridique se pose une fois pour toutes les universités (Dauphine est la première). Si Matteo veut B, le lot se construit
et attend.

### U4 : frais (seulement si Matteo les veut)

Aucune fiche ne porte de montant. 148 fiches renvoient à une page de tarifs, qui donne des tarifs par groupe de
programmes et des droits modulés selon les revenus. **Recommandation : hors lot.** La correspondance formation vers groupe
de tarifs est un chantier à part, et les droits modulés selon les revenus se lisent mal sans le revenu de l'élève.

## 3. Conception du lot (si U2 = C, U3 = A, U5 = C, U8 = A)

### 3.1 Ce qui entre dans la base

- **Sources** : une par page lue (U3 = A), id `site:dauphine:<sha8 de l'URL>`, niveau `etablissement`, licence selon U8.
- **Fiches neuves** (U2 = C) : espace `univ`, id `univ:dauphine:<segment d'URL>`. On y range les intitulés, l'année
  (L2, L3, M2, ou grade master), le diplôme national quand une clé le donne (`releve_de` vers `dn:master:...` par le RNCP,
  pour 38 fiches mesurées le 22/10), et la clé de rattachement (ifc du M1, ou ligne InserSup).
- **Valeurs** pour les 21 présentes et les fiches neuves : programme (liste des UE), prérequis, capacité, ECTS, langue,
  régime, stage et alternance. Chaque valeur a la portée « selon l'université » et la source de sa page. Une capacité
  qui contredit le chiffre national (MIAGE M1 : 80 sur le site, 72 sur MonMaster, U7) n'écrase rien : les deux
  coexistent, chacune avec sa source.
- **Liens** : nature neuve `poursuite_site` (fiche vers fiche, L1 vers L2 vers L3 vers M1 vers M2), lue sur l'onglet
  poursuite d'études. Les métiers passent par `accessible_avec` vers un nœud existant (U5, partie B), ou vers un nœud
  « selon l'université » (U5, partie A).
- **Contrat** : à écrire avant le code, sur le modèle des contrats de lot (champs, natures, portées, ce qui est refusé),
  dans le dossier du lot.

### 3.2 Ce que voit l'élève (témoin « que faire après la L1 MIDO ? », corrigé par Matteo 13835)

- Aujourd'hui, l'outil `suites` appelé avec l'id psup:25821 ne trouve aucun `releve_de` vers une licence nationale.
  La fiche est une « formation valant grade de licence » de type `autre`, et l'outil répond « aucune suite connue dans ma
  base » (lu dans `src/v2/outils.py`).
- **Ce qu'on attend** (correction de Matteo : « après une première année de licence on ne peut pas vraiment faire de
  métier ») : la réponse dit de se spécialiser en L2, puis de finir la licence en L3, et ensuite seulement de viser un
  master. Les intitulés sont ceux du site, relevés le 22/10 :
  - L2 : « Mathématiques-Informatique - 2e année de Licence » et « Mathématiques-Économie - 2e année de Licence » ;
  - L3 : « Informatique et Mathématiques pour la Décision et les Données », « MIAGE » et « Mathématiques appliquées » ;
  - puis les M1 : « Informatique, Décision, Données », « MIAGE » et le master « Mathématiques et applications ».

  Chaque suite est marquée « selon l'Université Paris Dauphine », avec l'URL de sa page.
- **Critère du témoin.** Avant le lot, `suites` sur psup:25821 rend 0 suite. Après le lot, il rend les 2 L2 et les
  3 L3 sous leurs intitulés exacts, dans l'ordre L2 puis L3 puis la suite. **Le nombre de métiers n'est pas un critère
  pour une L1.** Contrôle positif dans le même run : psup:10001 doit garder ses 59 suites.
- **À l'éclaireur (R1)** : la réponse à « que faire après la L1 MIDO ? » ne doit pas lister de métiers. La même question
  est posée sur une L1 nationale, comme témoin hors Dauphine (voir la section 3.4).

### 3.3 Effet sur les outils et le prompt

- `suites` et `lire_fiche` (`src/v2/outils.py`) : lire `poursuite_site` et les nouvelles valeurs. **C'est la zone de
  Claudette 2** (vitesse, `src/v2`) : j'annonce chaque fichier à Jarvis avant de l'éditer.
- `chercher_formations` et `trouver_formation` : indexer l'espace `univ`. Avant tout code, je fais le test d'accès
  gratuit (règle de couverture du 08/10) : chaque type neuf (L2, L3, M2, grade master), avec chaque outil d'accès et des
  formulations d'élève (nom complet, sigle IDD, MIDO, « c'est quoi », « ça mène où »). Une case rouge bloque le code.
- Prompt : une règle de formulation pour une donnée « selon l'université », qui ne doit pas se présenter comme un chiffre
  national. L'effet est à mesurer à l'éclaireur.

### 3.4 Constat : les outils mènent d'une L1 vers des masters et des métiers (signalé, sans correctif)

Demande de Matteo : vérifier que Claire ne répond pas « métiers » à une question de poursuite après une L1. Ce que j'ai
lu le 30/10, sans faire appeler aucun modèle :
- **Prompt v8** (`docs/cerveau/v2/prompt_conseiller_v8.txt`) : aucune règle ne pousse vers des métiers après une L1.
  La section « Métiers » ne déclenche `metiers` que sur une question de métier, ou sur les métiers qu'ouvre un diplôme.
  Mais aucune règle ne dit non plus qu'après une année intermédiaire (L1, L2, M1), la suite est l'année suivante.
- **Outil `suites`** (`src/v2/outils.py`, classes `Suites` et `SuitesCs`) : appelé sur une licence, il rend « les
  mentions de master compatibles ». Il saute donc la L2 et la L3. Une fiche Parcoursup de licence est une entrée en L1 :
  pour un élève en L1, l'outil de poursuite ne parle que de masters.
- **Outil `metiers`** : appelé sur l'id d'une fiche de licence, il rend les métiers du diplôme (78 pour psup:10001 par
  l'outil, témoin B324 du 30/10 ; 7 liens directs en SQL). Rien dans l'outil ne distingue une L1 d'un diplômé.
- **Conclusion** : aucune donnée de la base ne représente la L2 ni la L3 d'une licence nationale. Après une L1, les
  seules suites qu'un outil peut rendre sont des masters et des métiers. Le lot Dauphine comble ce manque pour Dauphine
  (`poursuite_site`), pas pour les licences nationales. **Ce que fait le modèle n'est pas mesuré** : l'éclaireur R1 le
  mesure (question Dauphine, plus la même question sur une L1 nationale). Pas de correctif dans ce lot : B325.

## 4. Plan de recette (plafond accordé : 16,50 USD, Matteo 13835)

| Étape | Contenu | Coût estimé | Plafond proposé |
|---|---|---|---|
| R0 test d'accès | Tableau type × outil × formulation, hors ligne | 0 | 0 |
| R1 éclaireur Dauphine | Environ 10 questions neuves (L1 MIDO, Talents, double licence IA, L3, M2 IDD, master Finance, M2 de droit, MIAGE en alternance, capacité, métiers), jouées une fois | 1,5 USD (0,15 par question, ordre de grandeur de la règle de couverture du 08/10) | 3,00 |
| R2 non-régression | Côté v2t seul, face à la référence v2s existante (recette du 29/10 : 222 tours en 5 bancs pour 10,24 USD, les deux côtés réunis) | Environ 5,2 USD de bancs, plus le juge (supposé environ 1,5, à relire dans le rapport P2) | 8,00 |
| R3 rejeu ciblé alterné | Seulement si les échéances font tomber un point dur (au 29/10 : 26 tours pour 5,20 USD) | 0 à 5,2 | 5,50 |

Plafond total proposé : **16,50 USD**, dont 11,00 hors rejeu conditionnel. Durée estimée : une demi-journée de bancs et
de juge, puis le rapport. Les chiffres de R2 sont à confirmer contre `results/multiversion/2026-10-29_recette_v2s/RAPPORT.md`
au moment de la règle de banc. Ici, ce sont des ordres de grandeur.

Un risque à nommer : comparer à une référence jouée un autre jour expose au débit de Scaleway. C'est pourquoi R3 existe,
et il ne se joue que sur un point dur tombé par une échéance.

## 5. Ce qui reste ouvert

- Le témoin au niveau de l'outil (`Outils.executer("suites", ...)` sur la v2s) n'est pas encore joué : il charge la base
  complète, donc il passe par le tour. Le témoin SQL et la lecture du code de `suites` le donnent à 0. Je le joue au
  début du lot, avant le code, comme témoin rouge.
- U6 (seuil d'appariement à 0,6) et U7 (capacité MIAGE) restent comme le 22/10. U9 est réglé côté base, puisque 25819
  y est, mais le vœu n'a toujours pas de fiche sur le site.
