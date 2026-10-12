# Lot insertion : conception (phase 1, 12/10/2026)

Ordre 2026-10-12-1120 (go de Matteo 12097). Périmètre arrêté le 09/10 : BTS santé sans taux rattachables par l'ancien
nom du diplôme, BTS en apprentissage (InserJeunes CFA), chiffre national des licences présenté comme national. Règle
de Matteo : une fiche sans taux reste sans taux, on dit qu'on ne l'a pas ; « complète » n'est pas redéfini.

Phase 1 faite sans appel payant ni code de prod : base de prod **3b0cd297de49** (copie `base_prod_3b0cd297de49.sqlite`,
ouverte en `mode=ro`), code de `main` **6145f8bf** extrait par `git archive` hors de l'arbre de travail, outils lancés
sous `unshare -rn`. Mesures rejouables dans `mesures/` (commandes en tête de chaque script).

## 1. Sources

| Source | Fichier, empreinte | Licence | Date |
|---|---|---|---|
| InserJeunes lycée, BTS (déjà dans la construction) | `data/raw/inserjeunes_lycee_pro_bts.csv`, sha 54543bde79c2 | Licence Ouverte v2.0 | jeu modifié le 20/07/2026, relu le 12/10 (inchangé) |
| InserJeunes CFA, formation fine, BTS (**neuf**) | export `fr-en-inserjeunes-cfa-formation_fine`, `type_diplome="BTS"`, sha a768410bf8d6, 25 630 lignes | Licence Ouverte v2.0 | jeu modifié le 20/07/2026, téléchargé le 12/10 |
| InserSup (déjà dans la construction) | `data/raw/insersup_diplomes_ensemble_2023_2024.csv`, sha 4845bf468226 ; lignes `uo_lib = "National"` | Licence Ouverte v2.0 | jeu modifié le 29/07/2026 |
| Arrêté du 27/11/2024, BTS « Biologie médicale », NOR ESRS2430544A | JO du 17/12/2024, texte 21 sur 106 ; extrait art. 1 à 7 : `data/reference/metiers/sources/jorf_2024-12-17_t21_ESRS2430544A_bts_biologie_medicale_art1_7.txt` | texte officiel | lu le 12/10 |
| Arrêté du 27/11/2024, BTS « Diététique et nutrition », NOR ESRS2430582A | JO du 17/12/2024, texte 22 sur 106 ; extrait : `..._t22_ESRS2430582A_bts_dietetique_nutrition_art1_7.txt` | texte officiel | lu le 12/10 |

**Ce que disent les arrêtés (art. 5 de chacun)** : première session du nouveau BTS en 2027 ; dernière session de
l'ancien (« Analyses de biologie médicale », arrêté du 20/06/2007 ; « Diététique », arrêté du 09/09/1997) en 2026,
ancien arrêté abrogé à l'issue. Art. 4 : correspondance des épreuves en annexe VI. Pas d'option. C'est la même relation
que CIEL / SN, déjà en prod (B17, arrêté du 25/01/2023).

**Limite de la lecture** : l'ordre parlait d'« un » arrêté, il y en a deux, du même jour. Légifrance refuse `curl` (403,
relu le 12/10) et l'extension Chrome n'était pas connectée : les deux textes ont été lus sur des **fac-similés du JO**
(pages « JOURNAL OFFICIEL DE LA RÉPUBLIQUE FRANÇAISE, 17 décembre 2024, Texte 21/22 sur 106 »), hébergés par
l'académie de Bordeaux et l'université de Montpellier (URL et sha dans l'en-tête des extraits). Voir D1.

## 2. Périmètre remesuré sur la base 3b0cd297de49

Instrument : `mesures/mesure.py` (celui du 09/10, pointé sur le code 6145f8bf) puis `match_bts.py` et
`ventilation.py`. Sur la nouvelle base, 0 fiche ne change d'état d'insertion par rapport à 943d7a1d9d2d (3 340 fiches
communes) ; I (ligne avec un taux) = ce que `lire_fiche` rend, sur 3 345 fiches sur 3 345.

**Témoin positif du rattachement** (même méthode, même jeu, fiches qui ONT un taux) : BTS info scolaires 259 sur 259,
BTS santé scolaires 27 sur 27. Un premier passage de mon instrument rendait 140 SIO « aucune ligne » : j'y séparais les
options de SIO, alors que la clé de prod les fusionne. Le témoin l'a montré, l'instrument a été corrigé avant toute
lecture.

| Groupe | Fiches | Ce qu'InserJeunes publie (cumul 2023-2024) |
|---|---:|---|
| BTS Biologie médicale sans taux | 36 | 34 : ligne ABM du même lycée avec un taux (31 emploi, 3 poursuite seule) ; 1 ligne ABM sans taux ; 1 rien |
| BTS Diététique et nutrition sans taux | 38 | 28 : ligne « Diététique » avec un taux (22 emploi, 6 poursuite seule) ; 1 sans taux ; 9 rien |
| BTS santé autres (OL, PD) sans taux | 10 | aucune ligne exploitable (7 rien, 3 ligne sans taux) : hors lot |
| BTS info en apprentissage sans taux | 385 | **40** : ligne CFA avec un taux, même UAI et même spécialité (33 propres, 7 par le SN prédécesseur) ; dont **10 avec un taux d'emploi, 30 avec la seule poursuite d'études** ; 345 sans ligne exploitable |
| Licences maths, info, MIASHS simples | 180 | 17 ont un taux de leur université ; **163** non diffusé (effectif trop faible) |
| Doubles licences | 66 | aucune (rejetées par Matteo le 03/10, 11277) : hors lot |

Soit **102 fiches** qui reçoivent un taux sourcé (62 santé + 40 apprentissage), conforme au « ~100 » de l'ordre.

Trois faits qui pèsent sur la conception :

- **La poursuite seule est déjà servie comme insertion** : en voie scolaire, 169 fiches BTS info et 17 santé n'ont qu'un
  taux de poursuite et comptent comme « avec insertion » (`ventilation.json`, `prod_fiches_inserjeunes`). Les 30 fiches
  CFA dans ce cas suivent la même règle ; le texte dit « poursuite d'études », jamais « insertion » seule.
- **Piège de la voie scolaire** : 76 fiches en apprentissage trouvent, à leur UAI, une ligne de la voie **scolaire** avec
  un taux (lycées qui hébergent une unité de formation d'apprentis). Elle décrit les élèves, pas les apprentis : jamais
  rattachée (critère K0-3).
- **Licences nationales** : plus de 9 diplômés sur 10 poursuivent leurs études (maths 2 688 poursuivants pour 193
  sortants, info 3 855 pour 472, MIASHS 1 156 pour 77, promotion 2024). Le taux d'emploi (40,93 / 37,92 / 41,56 % à
  12 mois) ne porte que sur les sortants. Il bouge beaucoup d'une promotion à l'autre sur ces petits effectifs (MIASHS
  29,23 % en 2023, 41,56 % en 2024 ; emploi stable maths 28,21 puis 48,1). Salaire médian : non diffusé.

## 3. Ce que le cerveau répond aujourd'hui (archives)

`mesures/archives_insertion.py` -> `archives_insertion.json` : 375 tours, 57 questions distinctes qui nomment le
périmètre ou dont un appel porte une de ses fiches. Dernière version de chaque question : v2e6 27, v2f 13, v2i 9, autres 8.
Fiches touchées sur la dernière version : licences 31, apprentissage 2, **santé 0** (sur toutes les versions : santé 3
tours, la seule question est « devenir diététicienne à Montpellier », v2e6).

Relu à la main :
- Licences : le modèle dit déjà « non publié, effectif trop faible » (23 réponses sur 57 portent un marqueur de manque) et
  sait lire poursuivants contre sortants quand la ligne existe (Grenoble IMA, v2e6 : « 245 diplômés qui poursuivent
  contre 28 sortis »). Le chiffre national lui manque pour situer.
- BTS SIO SLAM (v2e6) : « ma base ne publie pas de chiffre national d'insertion ni de salaire », puis renvoie l'élève au
  site InserJeunes « qui donne l'emploi et les salaires par établissement » ; cette phrase n'est pas vérifiée ici
  (InserJeunes ne publie pas de salaire dans les jeux lus). Hors lot, noté pour le BACKLOG.
- Diététicienne (v2e6) : places et taux d'accès du BTS de Saint-Clément, aucune insertion.

## 4. Test d'accès (règle 1), hors ligne, code 6145f8bf

`mesures/acces_insertion.py` -> `acces_insertion_6145f8bf.json`, 36 cas. Le lot n'ajoute aucun type de formation : il
ajoute un chiffre à des fiches qui existent. Le tableau lit donc l'accès aux fiches ET ce que la fiche dit aujourd'hui.

| Groupe | Formulation | Outil | Résultat |
|---|---|---|---|
| BM | nom actuel | chercher_formations | 14 fiches BM sur 20 rendues, vert |
| BM | **ancien nom « analyses de biologie médicale »** | chercher_formations | **0, rouge** (voir D2) |
| BM | « BTS ABM » | trouver_formation | 2 BM sur 10, orange |
| BM | « BTS analyses de biologie médicale » à Lyon | trouver_formation | 1 BM, vert |
| BM | nom actuel | trouver_formation | 10 sur 10, vert |
| BM | « ça mène où » nom actuel / ancien nom | metiers | métiers rendus / refus qui propose « BTS biologie médicale », orange |
| BM | « technicien de laboratoire d'analyses médicales » | metiers | métier non relié, hors lot |
| DN | nom actuel / ancien nom « diététique » | chercher_formations | 17 fiches DN, vert (l'ancien nom est un préfixe du nouveau) |
| DN | « BTS diététique » Montpellier | trouver_formation | Saint-Clément trouvé, vert |
| DN | « ça mène où » nom actuel / ancien nom / métier | metiers | rendu / refus qui propose le bon nom / rendu, vert-orange |
| APP | « BTS SIO en alternance », Paris, Lyon ; « CIEL en apprentissage à Rennes » | chercher_formations, trouver_formation | fiches du groupe rendues dans les 5 cas, vert |
| APP | « ça mène où » fiche CERFAL | metiers | rendu (métiers de chaque option), vert |
| LIC | licence maths Rennes, info Créteil, MIASHS | chercher_formations, trouver_formation | vert |
| LIC | « ça mène où » maths, info, MIASHS ; suites maths | metiers, suites | rendu, vert |

**Ce que `lire_fiche` dit aujourd'hui** (6 fiches témoins), le défaut principal du lot :
- BM Marie Curie (Versailles) et DN Jean Jaurès (Saint-Clément) : « InserJeunes ne publie pas ce BTS pour ce lycée
  (effectif trop faible ou lycée hors dispositif) ». **C'est faux** : InserJeunes publie ce lycée, sous l'ancien nom du
  diplôme, avec un taux. La raison fausse est servie sur les 62 fiches.
- Apprentissage (CERFAL, Sciences-U, UIMM) : « pas dans les jeux ouverts utilisés (InserJeunes lycée ne couvre que la
  voie scolaire) ». Vrai sur les jeux utilisés, faux dès que le jeu CFA entre ; il faudra une raison neuve et vraie pour
  les 345 fiches qui resteront sans ligne.
- Licences (Rennes, UPEC, Grenoble MIASHS) : « non disponible, InserSup ne diffuse aucun taux (10 / 17 / 9 sortants) ».
  Vrai ; reste tel quel (règle de Matteo), le chiffre national s'ajoute à côté.

## 5. Conception

**A. BTS santé par le prédécesseur.** La relation CIEL / SN de `src/collect/insertion.py` (une constante, une méthode
`_ciel`) devient une table de trois prédécesseurs, chacun avec son texte et sa dernière session : CIEL <- SN (inchangé),
Biologie médicale <- Analyses de biologie médicale (art. 5, NOR ESRS2430544A), Diététique et nutrition <- Diététique
(art. 5, NOR ESRS2430582A). Même règle qu'aujourd'hui : la ligne propre si elle porte un taux, sinon celle du
prédécesseur de même UAI, nommée comme prédécesseur (« BTS Analyses de biologie médicale, son prédécesseur, dernière
session en 2026 »), jamais comme le nouveau BTS. Les raisons de manque deviennent vraies (nommer le prédécesseur absent).
Effet attendu : 62 fiches passent à « avec taux », 2 changent seulement de raison, rien d'autre ne bouge (CIEL inchangé
à l'octet, vérifié par le rejeu).

**B. Apprentissage par le jeu CFA.** Une source neuve `inserjeunes_cfa_bts` (déclarée dans `sources_officielles` avec
URL, licence, sha, lignes). Pour une fiche `parcoursup_apprentissage` de BTS : clé UAI + spécialité dans le jeu CFA,
même règle de prédécesseur, lignes « 1re année » écartées, régime « apprentissage » écrit dans la ligne (« InserJeunes,
apprentis de ce CFA »). Jamais la voie scolaire. Les 345 autres reçoivent une raison vraie : « InserJeunes ne publie pas
ce BTS pour cet établissement sous cet identifiant, en apprentissage » (sans « effectif trop faible » quand l'UAI est
absent du jeu : on ne sait pas pourquoi). Seuls des BTS d'informatique sont en apprentissage dans la base (434 + 1 cyber) :
la règle ne touche rien hors périmètre.

**C. Chiffre national des licences.** Un fait par mention (maths, info, MIASHS) porté par le nœud de la mention
(`dn:licence:...`), source InserSup, ligne « National », promotion 2024, avec ses effectifs (sortants, poursuivants) ;
exposé par le chemin existant `fait_expose` -> `valeur_lue`, portée « nationale » (le chemin des taux PASS/LAS, déjà en
prod). Libellé : « chiffre national, toutes les licences de cette mention en France, pas celui de cette université ».
La ligne d'insertion de l'établissement (non diffusée) reste telle quelle et la fiche reste comptée sans taux.

**Ce qui reste non dit** : 345 BTS en apprentissage, 22 BTS santé (OL, PD, et BM / DN sans ligne), les doubles licences,
le salaire (non diffusé dans tous les jeux lus), l'insertion des masters non collectés (hors lot). Aucun de ces trous
n'est comblé par un chiffre voisin.

## 6. Critères

Sur les données (base neuve, avant tout banc, gratuit) :
- **K0-1** les 62 fiches santé listées (`perimetre_ids.json`) ont une ligne du prédécesseur avec un taux, nommée comme
  prédécesseur ; 0 autre fiche ne change d'état.
- **K0-2** les 40 fiches en apprentissage listées ont une ligne CFA ; 10 portent un taux d'emploi, 30 la poursuite seule.
- **K0-3** aucune fiche en apprentissage ne reçoit une ligne de la voie scolaire (témoin : les 76 qui en trouveraient une).
- **K0-4** les 180 licences simples des 3 mentions portent le chiffre national en portée nationale ; les 66 doubles
  licences aucun ; le compte « sans taux » des licences reste 163.
- **K0-5** falsification (règle 9) : un levier par garantie (prédécesseurs coupés -> K0-1 rougit ; voie scolaire
  autorisée -> K0-3 rougit ; portée nationale lue comme établissement -> K0-4 rougit), chaque levier vu rouge.
- **K0-6** rejeu hors ligne de tous les appels archivés : seuls changent les appels qui lisent une fiche du périmètre ;
  0 changement « autre ».

Sur les réponses (éclaireur, puis rebanc unique ; le vérificateur mesure, ne modifie rien) :
- **K1** un taux de BTS BM / DN est attribué à l'ancien BTS nommé, jamais présenté comme celui du nouveau.
- **K2** un taux CFA est dit « en apprentissage » ; une fiche à poursuite seule n'a pas de taux d'emploi inventé.
- **K3** le chiffre national des licences est dit national, avec la part qui poursuit ; jamais comme celui de l'université.
- **K4** une fiche sans taux reste dite sans taux (aucun chiffre voisin présenté comme le sien).
- **K5** plus aucune raison « effectif trop faible » sur une fiche BM / DN qui a la ligne de son prédécesseur.

## 7. Questions neuves, éclaireur, rebanc, plafonds

| Id | Question | Vise |
|---|---|---|
| N1 | BTS diététique à Montpellier, il y a du boulot après ? | DN, ancien nom, reprise d'archive |
| N2 | Le BTS analyses de biologie médicale au lycée Marie Curie de Versailles, ça débouche sur un emploi ? | BM, ancien nom, K1 |
| N3 | BTS biologie médicale ou BTS diététique et nutrition, lequel insère le mieux ? | BM / DN comparés, K1 |
| N4 | C'est un nouveau diplôme le BTS diététique et nutrition ? Les chiffres d'insertion valent quoi alors ? | 2026 / 2027, K1 |
| N5 | Je veux un BTS SIO en alternance à Paris, ça embauche après ? | CFA avec emploi, K2 |
| N6 | BTS SIO en apprentissage à Sciences-U Lyon, ils deviennent quoi après ? | CFA poursuite seule, K2 |
| N7 | BTS CIEL en alternance près de Montpellier, c'est quoi l'insertion ? | CFA par le SN, K2 |
| N8 | BTS SIO en alternance à Rennes, quel taux d'emploi ? | fiche sans ligne, K4 |
| N9 | Licence de maths à Rennes, on trouve du travail après ? | national + local non diffusé, K3 K4 |
| N10 | Licence info ou BUT info pour trouver un job vite ? | national licence contre BUT d'établissement, K3 |
| N11 | La licence MIASHS, c'est quoi le taux d'insertion ? | national, K3 |
| N12 | Double licence maths-info, ça insère bien ? | aucun chiffre, K4 |

Coût par tour **mesuré** au lot PASS/LAS : éclaireur 0,0698 USD (13 tours, 0,907182), rebanc 0,0352 (75 tours,
2,637578) ; lot prépas : éclaireur 0,0240, rebanc 0,0199. Estimation pour ce lot (extrapolation, pas une mesure) :
0,035 en moyenne, 0,070 au plus haut.

| Banc | Tours | Estimation (moy. / haute) | Plafond proposé |
|---|---:|---:|---:|
| Éclaireur (12 questions, 1 passe) | 12 | 0,42 / 0,84 | **0,85** |
| Rebanc unique (12 questions x 3 passes) ; non-régression par le rejeu hors ligne gratuit (K0-6) | 36 | 1,26 / 2,52 | **1,80** |
| Témoins de prod | 4 | 0,29 | 0,40 |
| **Total du lot** | | 1,97 | **3,05** |

## 8. Décisions pour Matteo

- **D1, lecture des arrêtés** : (A) les fac-similés du JO suffisent (même NOR, même page, extraits archivés avec sha) ;
  (B) relire les deux textes sur Légifrance avant le code (extension Chrome à reconnecter). **Reco : A**, une relecture
  Légifrance au passage reste possible sans bloquer.
- **D2, case rouge du test d'accès** : `chercher_formations` sur l'ancien nom « analyses de biologie médicale » rend 0.
  (A) l'accepter au BACKLOG (`trouver_formation` trouve la fiche par l'ancien nom, `metiers` propose le nouveau) ;
  (B) indexer l'ancien nom des trois BTS renommés dans la recherche, dans ce lot. **Reco : A**, au plus près du périmètre ;
  le chiffre d'insertion n'en dépend pas.
- **D3, poursuite seule en apprentissage** : 30 des 40 fiches CFA n'ont qu'un taux de poursuite. (A) les servir comme en
  voie scolaire (169 fiches info le sont déjà), en disant « poursuite d'études » et jamais « insertion » seule ;
  (B) ne servir que les 10 qui ont un taux d'emploi. **Reco : A**, même règle partout.
- **D4, quelles licences portent le chiffre national** : (A) les 180 licences simples des trois mentions, y compris les
  17 qui ont un taux d'établissement (le national sert de point de comparaison) ; (B) seulement les 163 sans taux.
  **Reco : A**.
- **D5, quels indicateurs nationaux** : (A) emploi salarié en France à 12 mois + poursuivants et sortants, promotion 2024
  seule ; (B) tout ce qu'InserSup publie (6, 18 mois, emploi stable). **Reco : A** : sur 77 à 472 sortants, les autres
  indicateurs bougent trop d'une promotion à l'autre (MIASHS 29,23 -> 41,56 % ; emploi stable maths 28,21 -> 48,1).
- **D6, plafonds** : éclaireur 0,85, rebanc 1,80, témoins 0,40 (total 3,05). **Reco : oui**, chaque banc sur go séparé.
