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

## 9. Élargissement (amendement de l'ordre, Matteo 12100 et 12103, 12/10)

D1 à D6 validées (A). Matteo trouve 102 fiches trop peu : phase 1 élargie, toujours en lecture seule, puis un seul go
pour coder le tout et un seul banc. Règle inchangée : une fiche qui n'a que le chiffre national n'est pas « complète »,
la réponse dit qu'on n'a pas le taux de la formation ; le national est dit national, mêmes indicateurs que D5. **Cette
section remplace les totaux de la section 2 et les plafonds de la section 7.**

### 9.1 Chiffre national InserSup des BUT et des masters

`mesures/nationaux.py` -> `nationaux.json`. Clé **exacte** : pour un BUT, la spécialité de la fiche (sans parcours,
normée comme `norme_libelle` de prod) ; pour une licence ou un master, le nom de son unique nœud de mention. Ligne
`uo_lib = "National"`, promotion 2024, servie seulement si le taux d'emploi salarié à 12 mois est diffusé.

**Témoin positif** : sur les fiches qui ont déjà une ligne d'établissement, la clé dérivée égale le libellé de cette
ligne dans **463 cas sur 463** (master 421, BUT 25, licence 17), 0 écart.

**Pièges mesurés** :
- 3 doubles licences n'ont qu'un nœud de mention (maths) et trouveraient le national de la licence de maths : exclues
  par leur type (`double_licence`), comme les 66 autres (critère K0-7).
- Une ligne « nationale » peut être faite de très peu d'établissements (`composition_nationale.py`) : master SCIENCE
  DES DONNÉES 23 sortants, **3 établissements** (Centrale Lille, Lille, Bretagne Sud), alors que 5 des 12 fiches qui la
  recevraient sont à Rouen ; CALCUL HAUTE PERFORMANCE SIMULATION 23 sortants, 3 établissements. Toutes les autres
  lignes servies réunissent de 7 à 66 établissements. Voir D8.
- 4 masters CYBERSÉCURITÉ, 1 licence MPCI, et des doubles licences n'ont pas de ligne nationale : rien.

Lignes nationales servies (promotion 2024, sortants à 12 mois, part en emploi salarié en France à 12 mois) : BUT
INFORMATIQUE 676, 58,73 % ; BUT RÉSEAUX ET TÉLÉCOMMUNICATIONS 266, 62,03 % ; BUT SCIENCE DES DONNÉES 65, 52,31 % ;
master INFORMATIQUE 3 202, 64,3 % ; MATHÉMATIQUES ET APPLICATIONS 1 014, 56,61 % ; MATHÉMATIQUES APPLIQUÉES, STATISTIQUE
425, 70,35 % ; MIAGE 949, 65,12 % ; MATHÉMATIQUES 67, 47,76 % ; plus actuariat, MIASHS, audiovisuel et jeux, réseaux et
télécommunication, traitement du signal (détail dans `composition_nationale.json`). Les 7 BUT en apprentissage
recevraient la ligne nationale « ensemble » (toutes voies, apprentis compris), dite comme telle.

### 9.2 Les 345 BTS en apprentissage sans ligne : la cause

Le jeu Parcoursup apprentissage ne porte qu'un identifiant (`cod_uai`), sans SIRET ni gestionnaire ; la cartographie
Parcoursup non plus. Le pont a été cherché dans le **catalogue des formations en apprentissage** (API publique
`catalogue-apprentissage.intercariforef.org`, 3 840 formations SIO, CIEL et SN, dont 1 169 publiées, sha 64b11cd29d75,
téléchargé le 12/10, hors dépôt : `bruts_hors_depot.sha256`), qui donne pour chaque formation l'UAI du lieu, du
formateur et du gestionnaire. `mesures/pont_catalogue.py` -> `pont_catalogue.json`.

**Témoin positif** (les 40 fiches déjà rapprochées en direct) : 36 sont retrouvées dans le catalogue et, pour les 36,
l'UAI du formateur est celui de Parcoursup ; 4 n'y sont pas. InserJeunes CFA est donc indexé par le formateur, et
Parcoursup donne déjà le formateur. Mon premier passage cherchait seulement l'UAI du **lieu** et ratait 18 témoins sur
40 (l'UAI du lieu est vide pour 536 formations publiées sur 1 169) : corrigé avant toute lecture des 345.

| Cause mesurée | Fiches |
|---|---:|
| Ligne CFA publiée pour ce BTS, aucun taux diffusé (effectif trop faible) | 88 |
| CFA présent dans InserJeunes, mais pas pour ce BTS | 17 |
| Aucun UAI connu de ce CFA (Parcoursup ni catalogue) dans InserJeunes | 132 |
| Identifiant introuvable dans le catalogue publié : cause non établie | 77 |
| Ligne sous l'UAI d'un **formateur** différent de celui de Parcoursup (pont possible) | 4 |
| Ligne sous l'UAI du **gestionnaire** seulement | 27 |

Le chemin par le gestionnaire est un **piège** du genre de K0-3 : le témoin montre que les lignes sont rangées sous le
formateur, la ligne d'un gestionnaire décrit donc un autre site (17 des 27 gestionnaires servent plusieurs lieux).
Rejeté. Le chemin par le formateur ajouterait 4 fiches (2 dont le formateur sert plusieurs lieux). Voir D9.

### 9.3 Un chiffre national publié par spécialité de BTS ?

**Non, dans les données ouvertes lues.** Les 96 jeux « insertion / emploi / InserJeunes » des deux portails (relevé du
09/10, `insertion-sources-2026-10-09/catalogue_jeux.txt`) sont tous par établissement, sauf deux jeux nationaux de la voie
professionnelle (`fr-en-taux-de-pression-et-demploi`, `fr-en-carto-pro-insertion`) qui ne couvrent que le CAP et le bac
pro, 2016 à 2019 (relu le 12/10 par regroupement sur le type de diplôme). Les jeux InserJeunes lycée et CFA ne
contiennent aucune ligne d'agrégat (35 679 et 25 629 lignes, toutes avec un UAI d'établissement conforme). Contrôle
positif de la recherche : la même lecture trouve les lignes nationales d'InserSup là où elles existent. **Non vérifié** :
les notes d'information de la DEPP en PDF (tableaux nationaux par groupe de spécialité, pas par BTS, à ma connaissance,
non relu). Aucune moyenne calculée par nous (interdit par l'ordre).

### 9.4 Totaux révisés (règle D8 à 5 établissements)

**Faux, corrigé en 10.2** : `totaux.py` compte une ligne par (fiche, domaine), et 48 fiches sont classées à la fois en maths et en info dans `fiches.json` ; elles sont comptées deux fois ci-dessous (D8 exclut 11 masters, pas 18). Les BUT Génie biologique (santé) n'y sont pas. Tableau gardé pour la trace.

`mesures/totaux.py` -> `totaux_seuil5.json` (et `totaux_seuil1.json` pour comparer). Fiches principales maths / info /
santé des types dont l'insertion est exigée.

| Catégorie | Gagne un taux propre | Gagne le national seul | Reste sans rien |
|---|---:|---:|---:|
| BTS santé | 62 | 0 | 22 |
| BTS info (scolaire + apprentissage) | 40 | 0 | 415 (70 scolaires, 345 en apprentissage) |
| BUT (maths + info) | 0 | 91 | 0 |
| Licences | 0 | 163 | 67 (66 doubles, 1 MPCI) |
| Masters | 0 | 56 | 22 (18 par D8, 4 cybersécurité) |
| Écoles | 0 | 0 | 2 |
| **Total** | **102** | **310** | **528** |

Avec D7 (A), 458 fiches qui ont déjà un taux propre reçoivent aussi le national (masters 416, BUT 25, licences 17). Sans
le seuil D8 : 328 national seul, 510 sans rien.

### 9.5 Critères et questions ajoutés

- **K0-7** les doubles licences ne reçoivent aucun national (y compris les 3 à un seul nœud de mention) ; les 18 masters
  exclus par D8 non plus.
- **K0-8** chaque fiche BUT / master qui reçoit le national a la clé exacte de `nationaux.json` ; levier de
  falsification : clé approchée (préfixe) -> des fiches reçoivent un national étranger, K0-8 rougit.
- **K3** étendu aux BUT et masters : « chiffre national, toutes les formations de cette mention » ; jamais celui de
  l'établissement.

| Id | Question | Vise |
|---|---|---|
| N13 | BUT informatique à Calais, les diplômés trouvent du travail ? | BUT sans taux, national |
| N14 | Le master MIAGE de Nanterre, quelle insertion ? | master avec taux propre + national (D7) |
| N15 | Master maths et applications à Rouen, ça débouche sur quoi en emploi ? | master sans taux, national |

Fiches visées relues dans `nationaux.json` : BUT informatique de l'IUT du Littoral à Calais (sans taux), MIAGE de
Paris Nanterre (taux propre), maths et applications de Rouen (sans taux), science des données de Rouen (sans taux, 5
fiches). Le premier jet de N15 visait Rennes, qui a un taux propre : corrigé avant le commit.
| N16 | Master science des données à Rouen, taux d'emploi ? | exclu par D8 : dire qu'on n'a pas le chiffre |

Plafonds révisés (mêmes coûts par tour mesurés qu'en section 7) : éclaireur 16 tours, 0,56 / 1,12 -> **1,10** ; rebanc
16 x 3 = 48 tours, 1,69 / 3,36 -> **2,40** ; témoins de prod **0,40** ; total **3,90** (contre 3,05).

### 9.6 Décisions nouvelles

- **D7, national sur les fiches qui ont déjà un taux propre (BUT et masters)** : (A) oui, comme D4 pour les licences
  (458 fiches au total) ; (B) non. **Reco : A**, même règle partout ; coût : une surface de rejeu plus large (les masters
  sont très présents dans les archives), mesurée par K0-6.
- **D8, ligne nationale faite de trop peu d'établissements** : (A) ne la servir que si elle réunit au moins 5
  établissements (18 masters de moins : science des données 12, calcul haute performance 6) ; (B) la servir dès qu'elle
  est diffusée, en disant de combien d'établissements elle est faite. **Reco : A** : un « national » de 3 universités
  qui ne sont pas celle de l'élève induit en erreur, même annoncé.
- **D9, pont par le catalogue des formations en apprentissage** : (A) l'ajouter pour le chemin formateur (4 fiches,
  témoin 36 sur 36), jamais pour le gestionnaire ; (B) ne pas l'ajouter : 4 fiches, licence de réutilisation du
  catalogue **non établie** (pas relue), et une source de plus à maintenir. **Reco : B**, le catalogue reste l'instrument
  qui établit la cause des 345.
- **D10, raisons des 345** : écrire la cause mesurée avec le seul jeu CFA, sans le catalogue : « aucun taux diffusé pour
  ce BTS dans ce CFA (effectif trop faible) » (88) ; « InserJeunes publie ce CFA, pas ce BTS » (17) ; « InserJeunes n'a
  aucune ligne pour cet établissement » (les autres, sans dire pourquoi). **Reco : oui.**
- **D11, BTS sans chiffre national** : aucun chiffre national publié par spécialité ; rien n'est servi, la réponse dit
  qu'on n'a pas le taux de cette formation. **Reco : oui** (et relire les notes DEPP au BACKLOG).
- **D12, plafonds** : éclaireur 1,10, rebanc 2,40, témoins 0,40, total 3,90. **Reco : oui.**

## 10. Phase 2 : code et mesures avant banc (12/10, go de Matteo 12106)

Commits sur `feat/lot-insertion` : 84659551 (code), 8c133d20 (sabotages sur base), de0392a2 (empreintes), af1992ce
(mesures). Reprise après le crash WSL de 12h29 : rien de perdu dans le dépôt, mesures refaites hors /tmp
(`_orientai-ref/insertion-2026-10-12/phase2/`).

### 10.1 Base, empreintes, suite

- Base construite depuis l'arbre propre de 84659551 (`mesures/construire.sh`) : canonique **68ab218c61f8**, fichier
  **77eb9bed44c5**. Une seconde construction du même code (12h22, avant le crash) donne le même canonique et un autre sha
  de fichier (f4717a92e9d0) : le canonique est reproductible, le fichier non ; c'est 77eb9bed44c5 qui part sur le volume.
- `src_v2_sha` **395490e8e6d1** sur `git archive` de 8c133d20 ; témoin : la même fonction redonne 1f5a81990e68 sur
  6145f8bf, le code en prod. Prompt et corpus inchangés.
- Suite complète réseau coupé sur 84659551 : 4569 passés, 4 échecs, tous des tests d'empreinte, verts après de0392a2
  (96 tests d'empreinte et de route rejoués).

### 10.2 Critères K0 et totaux (`mesures/k0_68ab218c61f8.json`, `totaux_base_68ab218c61f8.json`)

| Critère | Mesure | Attendu |
|---|---|---|
| K0-1 | 62 fiches santé avec la ligne de l'ancien BTS et un taux | 62 |
| K0-2 | 40 fiches CFA directes avec un taux, dont 10 avec l'emploi | 40, 10 |
| K0-3 | 0 fiche en apprentissage reliée à la voie scolaire (témoin : 42 reliées au jeu CFA) | 0 |
| K0-4 | 180 licences simples en portée nationale (540 valeurs, toutes « nationale ») ; 163 toujours sans taux | 180, 163 |
| K0-7 | 0 double licence, 0 des 11 masters D8 avec un national | 0, 0 |
| K0-8 | T-NATIONAL relit la clé exacte sur la base ; refus sous `national_cle_prefixe` | refus |
| Neutralité | 0 fiche ne perd son taux | 0 |

Totaux relus sur la base, une ligne par fiche, contre la prod 3b0cd297de49 :

| Catégorie | Gagne un taux propre | Gagne le national seul | Taux propre + national |
|---|---:|---:|---:|
| BTS santé (prédécesseur) | 62 | | |
| BTS en apprentissage (CFA) | 42 | | |
| BUT (dont 7 en apprentissage) | | 82 | 49 |
| Licences | | 163 | 17 |
| Masters | | 55 | 409 |
| **Total** | **104** | **300** | **475** |

Deux écarts à la phase 1, signalés à Jarvis le 12/10 :
- **30 BUT Génie biologique** (santé : 19 parcours biologie médicale, 11 diététique et nutrition) reçoivent le national
  « BUT GENIE BIOLOGIQUE » (34 établissements, 837 sortants, 78,97 %) : 6 sans taux, 24 avec (D7). La phase 1 ne mesurait
  que les BUT maths et info. Même règle ; témoin de clé 24 sur 24 (la clé égale le libellé de leur ligne InserSup).
  Décision à Matteo (garder ou restreindre). Sans eux : 294 national seul, 451 taux propre + national.
- **2 BTS CIEL option B en apprentissage** (psup_app:31917, 33619) reçoivent la ligne CFA du SN option B, leur
  prédécesseur (poursuite seule, 40 % et 38 %) : la règle de la section 5.A appliquée au jeu CFA ; la phase 1 ne
  comptait que les rapprochements directs.

### 10.3 Leviers (règle 9, `mesures/leviers_84659551.txt`, `tests/test_lot_insertion.py`)

| Garantie | Levier | Résultat |
|---|---|---|
| K0-1 prédécesseurs santé | `ORIENTIA_SABOTAGE_INSERTION=predecesseurs_coupes` | construit, K0-1 à 0 sur 62 |
| T-B17-OPTION santé | sabotage de base `predecesseur_sante_croise` | rouge (test) |
| K0-3 jamais la voie scolaire | sabotage de base `apprentissage_vers_voie_scolaire` | T-APPRENTISSAGE rouge (test) |
| K0-7 doubles licences | `ORIENTIA_SABOTAGE_NATIONAL=national_double` | construction refusée, T-NATIONAL |
| K0-8 clé exacte | `national_cle_prefixe` ; sabotage de base `national_mention_etrangere` | refusée, T-NATIONAL ; rouge (test) |
| D8 seuil | `national_sans_seuil` | refusée, T-NATIONAL |
| Portée nationale | `national_portee_etablissement` | refusée, T-PORTEE et T-NATIONAL |
| K1 vérificateur | phrase qui attribue le taux de l'ancien BTS au nouveau | relevée (test) ; l'ancien nom nommé passe |

Le levier de construction `voie_scolaire_en_apprentissage` a été retiré : il arrêtait la construction sur un nœud créé
deux fois, avant T-APPRENTISSAGE, et ne prouvait donc pas ce contrôle (faux rouge, 12/10).

### 10.4 Rejeu hors ligne des archives, K0-6 (`mesures/rejeu_classement_de0392a2.json`)

1 832 appels distincts relevés dans `results/` ; rejoués sur le code et la base de prod (6145f8bf, 3b0cd297de49) puis
sur ceux du lot (de0392a2, 77eb9bed44c5). Seul `lire_fiche` change : **189 appels sur 430, tous attendus** (une fiche du
lot, et seulement des lignes d'insertion ou une renumérotation des sources), **0 inattendu**. Témoin : les 241 appels de
`lire_fiche` qui ne lisent aucune fiche du lot ne changent pas. Le classement rougit sur deux défauts injectés (une valeur
de places changée, une source retirée).

### 10.5 Question ajoutée pour l'éclaireur (décision A de Matteo sur les BUT Génie biologique, 12/10)

| Id | Question | Vise |
|---|---|---|
| N17 | Le BUT génie biologique diététique à Périgueux, on trouve du travail après ? | BUT santé sans taux propre (psup:3443, 19 sortants), national « BUT GENIE BIOLOGIQUE », K3 K4 |

Éclaireur : N1 à N17, 17 tours, plafond dur 1,10 USD (arrêt propre si atteint, questions non jouées rapportées). Lanceur
`results/demo/2026-10-12-insertion-eclaireur/jouer.py` ; marge par tour 0,164514, le plus cher des tours mesurés au lot
PASS/LAS (aucun tour de ce lot n'est encore mesuré).
