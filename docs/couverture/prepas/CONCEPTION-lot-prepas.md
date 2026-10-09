# Conception du lot prépas (MPSI, MP2I, CUPGE), ordre 2026-10-09-1335

Statut : **conception à valider par Matteo, aucune ligne de code, aucun appel payant, rien en prod.** Recadrage de
Matteo (11980 à 11986, 09/10) : finir maths, info et santé avant les tests avec de vrais lycéens, dans l'ordre prépas,
puis PASS/LAS, puis insertion manquante ; écoles et bachelors hors périmètre ; la chasse aux défauts rares s'arrête. Règle
de sortie de chaque lot : test d'accès, banc éclaireur, **un seul** rebanc ; un défaut rare va au BACKLOG, pas sur un
nouveau banc.

Le modèle de représentation retenu ici est le **modèle B** (recommandation de Jarvis, **pas encore validée** par Matteo).

Mesures sur `main` = prod (`b967f807`, `src_v2_sha 088cfd5ed5d8`), base `943d7a1d9d2d` relue le 09/10 à 12h. Sources
réunies le 08/10 : `~/projets/_orientai-ref/sources-lot7-prepas-2026-10-08/` (hors dépôt, cité « sources lot 7 »).

## 1. B35 et B36 : mesure sur les archives, verdict

### B35 : une faute F2 ou F7 introduite par la réécriture : RARE, reste au BACKLOG

`mesures/mesure_b35.py` -> `mesure_b35.json`. Population : 39 fichiers de `results/` dont les tours portent une
vérification par brouillon, 466 tours distincts (393 v2i, 73 v2h). Les clés F2/F7 n'existent qu'en v2i : en v2h, les
mêmes fautes portaient d'autres noms et étaient retirées après réécriture (`RETIRES_C5`).

| Compte (v2i) | Valeur |
|---|---:|
| Tours réécrits (2 brouillons) | 60 |
| Tours dont le 2e brouillon porte une F2 ou une F7 | 1 |
| dont faute **introduite** (phrase non relevée au 1er brouillon) | 1 (p2.Q1.1, F7, le cas de B35) |
| dont faute rendue (`garantie_metiers` fausse) | 1 |
| Témoin : tours dont le 1er brouillon porte une F2/F7 | 18 |
| dont la faute est encore au 2e brouillon | 0 |

Lecture : la réécriture a corrigé 18 fautes F2/F7 sur 18 ; elle en a introduit une seule, sur 60 tours réécrits.
Verdict : **rare**, reste au BACKLOG. Rien dans le lot prépas.

### B36 : un CS placé après un BTS ou un BUT : PAS RARE, passe en tête du lot (à arbitrer : hors domaine prépas)

`mesures/mesure_b36.py` -> `mesure_b36.json`. 466 tours distincts, 35 nomment un CS ; 23 candidats par co-occurrence
sur une même ligne (CS, BTS ou BUT, marqueur d'ordre), relus un par un. Témoin E2 p1 : trouvé.

| Relu | Tours |
|---|---:|
| Place un CS après un BTS ou un BUT | **6** : M1 x3 (rebancs du 08/10 et B26/B30 : « tu viserais ce CS après un BTS ou un BUT ? », « souvent choisi pour se spécialiser après un bac pro ou un BTS/BUT », « souvent suivi après un bac pro ou un BTS »), N4 p1 (« ce BTS ouvre aux poursuites [...] certificats de spécialisation »), E2 p1 et p2 |
| Co-occurrence sans affirmation d'ordre | 17 (M2 « ce n'est pas un BTS », analyste SOC bac + 3, etc.) |

Lecture : **6 tours sur les 35 qui nomment un CS**, sur 4 questions et 3 bancs. Dans aucun des 6, une sortie d'outil ne
place un CS après un BTS ou un BUT. Le motif utilisé reconnaît 4 des 6 lignes fautives ; les 2 autres formulations
(« ouvre aux poursuites [...] », « une base pour continuer vers ») ne sont pas couvertes par ce motif. C'est une croyance
du modèle. Une seule entrée vient d'un outil : en E2 p2, c'est la liste des proches de T3 (relecture de Jarvis).

Ce que la base peut et ne peut pas trancher : les fiches CS portent la répartition des admis par bac. « Autres
diplômes » : 0,3 % en moyenne sur 29 fiches cyber, 0 sur 32 fiches SNO (session 2025, fin de phase principale). Mais
40 % des admis ne sont pas néo-bacheliers (`part_neobacheliers`, moyenne 60,6 et 60,8). Ces deux chiffres ne permettent
**pas** de dire qu'aucun admis ne sort d'un BTS. La base n'a aucune condition d'accès officielle pour un CS (B32).

Verdict au sens de l'ordre : **pas rare, passe en tête du lot**. Mais le défaut est dans le domaine info, pas dans les
prépas. Proposition pour la tête du lot (section 7, D9) :
1. collecter la source officielle des conditions d'accès des deux CS : arrêtés de création ou BO, en lecture seulement,
   sans coût ;
2. servir ces conditions dans la sortie CS de `metiers` et `lire_fiche`, et dire le niveau de sortie (bac + 1) dans la
   liste des proches de T3 ;
3. critère : 0 CS placé après un BTS ou un BUT sur E2, M1 et N4 au rebanc unique.

Sans source servie, une consigne de prompt ne serait qu'une règle additive, pas un comportement ancré : on ne la
propose pas.

## 2. Ce que le cerveau répond aujourd'hui sur une prépa (référence)

`mesures/reference_q8.py` -> `reference_q8.json`. Les bancs archivés n'ont qu'une question de prépa, Q8 « Quels métiers
avec une prépa MPSI ? », jouée sur 18 tours en v2i.

| Sur les 18 tours v2i | Tours |
|---|---:|
| Appellent `chercher_connaissance` | 9 |
| Nomment la 2e année (MP, MPI, PSI) | 9 (les mêmes) |
| Parlent de concours ou de banques | 18 |
| **Nomment au moins un métier** (`metiers_nommes`, 6 à 13 par tour) | **18** |
| Citent « vétérinaire » | 9 |
| `garantie_metiers` fausse | 0 |

Trois constats :
- **Les sources de la structure sont déjà servies.** Le corpus de procédures contient la copie complète de l'arrêté du
  10/02/1995 consolidé (`legi-cpge-organisation-1995`, articles 2, 4, 4-1, 5, 10 ; copie sha256 `b32fdbd7…`, relevée le
  27/09 par Jarvis). Il contient aussi les articles D612-25 à D612-29-1 du code de l'éducation (crédits européens) et la
  page CPGE du ministère, qui liste les 8 banques. Cela lève la réserve des sources du lot 7 (« arrêté lu via WebFetch
  seulement ») : le texte est en copie dans le corpus servi. La façon dont la page a été relevée n'est pas notée dans la
  fiche de source.
- **Le modèle nomme des métiers pour une prépa dans 18 tours sur 18**, en passant par l'école (« École d'ingénieurs →
  ingénieur logiciel, data scientist, actuaire »), et le vérificateur ne le voit pas : les métiers viennent d'appels
  `metiers(metier=...)`, donc ils sont adossés. C'est exactement ce que le modèle B interdit.
- **« Vétérinaire » est attribué à la MPSI dans 9 tours.** La page du ministère dit que la filière scientifique, prise
  en entier, prépare aux écoles vétérinaires. Dans SCEI 2025, les concours vétérinaires n'existent que pour les filières
  BCPST et TB (`CPGE BCPST VÉTO`, `CPGE TB VÉTO`). Aucune ligne n'existe en MP, MPI ou PSI, alors que la même requête
  trouve bien 5 lignes en BCPST. C'est une faute d'attribution de voie.

## 3. Test d'accès (METHODE.md, règle 1)

`mesures/acces_prepas.py` -> `acces_prepas_b967.json` : 50 cas, hors ligne (`unshare -rn`), sur le code de `main`
extrait par `git archive` hors de l'arbre de travail et sur la base de prod. Fiches témoins : `psup:10926` (MPSI du
lycée du Parc des Loges), `psup:8182` (MPSI du lycée du Parc, Lyon), `psup:32116` (MP2I du lycée Clemenceau, Nantes),
`psup:8340` (CUPGE de Lyon 1). `chercher_connaissance` n'a que son repli lexical sans réseau. En prod il est sémantique,
donc ses cases vertes sont un minimum.

Légende : **V** trouvé ou reconnu, avec le bon type ; **R-a** rouge d'accès (formulation non reconnue, autre fiche,
0, ou proche trompeur) ; **R-c** rouge de contenu (fiche trouvée, rien sur la suite : c'est ce que le lot construit) ;
**V-** trouvé, mais ce n'est pas le bon outil pour la question.

| Formulation | `metiers` | `suites` | `chercher_formations` | `trouver_formation` | `lire_fiche` | `chercher_connaissance` |
|---|---|---|---|---|---|---|
| MPSI, sigle | R-a refus générique « précise le niveau et la mention » | R-a « mentions proches couvertes : Physique » | V 124 (`types` cpge ou non, ou `filieres`) | V | - | - |
| MPSI, « CPGE MPSI » | R-a refus générique | - | - | - | - | - |
| MPSI, nom complet | R-a refus générique | - | **R-a** 0 MPSI, 10 licences « maths, physique, sciences pour l'ingénieur » | V | - | - |
| « prépa maths » | R-a refus générique | - | V par `types` cpge + `domaines` maths (165) ; **R-a** 0 par intitulé | V | - | - |
| « classe préparatoire » | R-a refus générique | - | **R-a** 2 CUPGE, 0 CPGE | - | - | - |
| « MPSI à Lyon » | - | - | V 4 | V 4 | R-c rien sur la 2e année | - |
| MPSI, par la fiche | V- « pas encore relié à des métiers » | V- « aucune suite connue (seules les licences…) » | - | - | R-c | - |
| « c'est quoi une MPSI » | - | - | - | - | R-c | **V** article 2 de l'arrêté (MPSI -> MP, PSI, MPI), article 4 |
| « après une prépa » | `metier: ingénieur` : liste de métiers d'ingénieur (sans lien avec la prépa) | - | - | - | - | **V** banques (page du ministère), D612-25 (crédits) ; ATS en tête, hors sujet |
| « prépa ou licence maths » | - | - | V cpge 165, licence 165 | - | - | V- sections licence seulement, aucune CPGE |
| MP2I, sigle | R-a refus générique | - | V 41 | V | - | - |
| MP2I, nom complet | R-a refus générique | - | **R-a** 0 MP2I, 1 licence | - | - | - |
| « prépa info » | - | - | **R-a** 0 (`types` cpge + `domaines` info) alors que 41 MP2I sont rangées en info **secondaire** | - | - | - |
| « MP2I à Clemenceau » | - | - | - | V | R-c | - |
| MP2I, par la fiche | V- | V- | - | - | R-c | - |
| CUPGE, sigle | R-a refus générique | - | V 12 sur 20 | V 14 + 9 fiches « CUPGE » typées `autre` (B31) | - | - |
| CUPGE, nom complet | R-a refus générique | - | V 9 | V | - | - |
| « la prépa de Lyon 1 » | - | - | - | **R-a** 0 CUPGE (masters et licences de Lyon 1) | - | - |
| CUPGE, par la fiche | V- | V- | - | - | R-c (les concours viennent du seul intitulé) | - |

Cases rouges d'accès, à corriger ou à accepter explicitement avant le code :

- **A1** (`metiers`, 9 cases) : toute mention de prépa (MPSI, MP2I, CUPGE, CPGE, classe ou prépa) reçoit le refus
  générique, qui ne dit ni qu'une prépa ne mène pas à un métier, ni où chercher la suite.
- **A2** (`suites`, 1 case) : « MPSI » rend un proche trompeur (licence de physique).
- **A3** (`chercher_formations`, 4 cases) : le nom complet de MPSI ou de MP2I et « classe préparatoire » ne trouvent
  aucune CPGE. Le nom complet de MPSI rend 10 licences d'un nom voisin : risque de confusion. « Prépa maths » par
  intitulé rend 0. Les intitulés en base sont « CPGE - MPSI », sans nom complet ni « prépa ».
- **A4** (`chercher_formations`, 1 case) : « prépa info » rend 0, parce que le filtre `domaines` ne prend que le rangement
  principal, et les 41 MP2I sont en info secondaire. C'est une fausse absence possible.
- **A5** (`trouver_formation`, 1 case) : « la prépa de Lyon 1 » ne trouve pas la CUPGE de Lyon 1, parce que « prépa »
  n'oriente pas vers les types prépa.
- **A6** (B31) : 9 prépas universitaires « CUPGE » sont typées `autre`. `trouver_formation` les trouve, mais
  `chercher_formations` avec `types: ["cupge"]` en manque 9 sur 23.

Cases rouges de contenu : `lire_fiche`, `metiers` et `suites`, appelés sur une fiche de prépa, ne disent rien de la
suite (2e année, concours). C'est l'objet du lot. Aujourd'hui, seule la recherche dans les procédures porte la
structure, et le modèle ne l'appelle qu'une fois sur deux (section 2).

## 4. Conception, modèle B

### 4.1 Ce qu'une prépa dit (structure, toujours servie)

La chaîne est toujours **voie de 1re année -> 2e année possible -> banques de concours de cette 2e année**. Le dernier
maillon est une banque de concours, jamais une école.

| Fait servi | Source | Granularité | État |
|---|---|---|---|
| 2e année(s) de la voie et condition (option à l'issue de la 1re période) | arrêté du 10/02/1995 consolidé, art. 2, 4, 4-1 (corpus, déjà servi) | voie | à relier à la fiche |
| 2e année présente dans le même lycée en 2025-2026 | MESR-SIES, effectifs CPGE, Licence Ouverte Etalab 2.0 | lycée (UAI, 485 sur 485 retrouvées) | à charger en base |
| Banques ouvertes à chaque 2e année | en-têtes de banque des pages SCEI 2025 par filière | 2e année | licence **non établie** (D1) |
| Banques de la filière scientifique, en général | page CPGE du ministère, Etalab (corpus, déjà servi) | filière | servi, mais pas par voie |
| Ce qui se passe sans concours : attestation descriptive, crédits validés par l'établissement d'accueil | code de l'éducation D612-25 (corpus), circulaire 2008-1018 | national | servi |
| Insertion | « non disponible : une classe préparatoire ne délivre pas de diplôme » | fiche | déjà en base |
| CUPGE : poursuite déclarée par l'établissement, citée et attribuée | fiche publique Parcoursup (bloc « Poursuite d'études ») | fiche | à charger, 1 page vide sur les 11 du lot (`psup:6330`, non lue) |

### 4.2 Distribution observée (la partie B)

Pour chaque 2e année, la distribution SCEI 2025 des intégrés par école. L'ordre d'affichage est fixé :
1. d'abord la **dispersion**, avec le nombre d'écoles et le poids des 5 premières (MP : 4 735 intégrés sur 326 écoles,
   top 5 = 14,1 % ; MPI : 858 sur 136, top 5 = 22,4 %) ;
2. ensuite les premières écoles, avec leur part.

Chaque chiffre porte trois bornes : « l'an passé (2025) », « au niveau national, tous lycées confondus », « parmi ceux
qui ont intégré via SCEI ». Le service se fait par la 2e année, jamais par la 1re. Une MP2I relève de MPI, de MP ou de
PSI selon l'option, et la sortie le dit.

Interdits, garantis dans le code et non dans le prompt :
- toute phrase « cette prépa mène à [école] » ;
- une part présentée comme une chance individuelle ;
- un taux d'intégration (SCEI n'a pas de dénominateur) ;
- une école reliée au lycée ;
- un métier attaché à une école (le lot 8 n'est pas fait).

**Limites, dites dans la sortie et dans ce document :**
- la licence SCEI n'est pas établie (aucune mention sur le site, `mentions_legales.html` en 404) ;
- SCEI 2026 est imminent : `stat2026/` rendait 401 le 08/10, donc le millésime 2025 devra être remplacé ;
- les lignes agrégats et les lignes école de la page sont triées par une heuristique, à relire ligne à ligne avant de
  charger ;
- SCEI ne publie rien par lycée ni par voie de 1re année ;
- les sources ouvertes ne disent rien des écoles hors SCEI (admissions sur titre, écoles de commerce) ni des
  réorientations.

### 4.3 « Jamais de métier pour une prépa »

Garanti à deux étages, tous deux dans le code :
- **Étage outil** : `metiers` appelé sur une fiche de prépa ou sur une mention de prépa (corrige A1) rend un refus fixe :
  « une classe préparatoire ne délivre pas de diplôme et ne mène pas directement à un métier : elle conduit en 2e année
  puis aux concours ; voir `suites` ». Il ne rend jamais de liste de métiers.
- **Étage vérificateur** : un relevé nouveau (nom de travail `F9_prepa_metier`) porte sur une phrase ou une puce qui
  nomme une prépa (voie, CPGE, CUPGE, prépa) et un métier du lexique. Il est réécrit puis, s'il reste, **retiré**. La
  leçon de B35 est prise : ce relevé entre dans `F06_RETIRE`, pas seulement dans `F06_REECRIT`. La portée est la phrase,
  pas la réponse entière : « prépa ou licence maths, quels métiers ? » peut garder les métiers de la licence (D3).
  Témoin positif avant le code : les 18 tours de Q8 doivent tous déclencher le relevé ; mesure rejouée sur les archives.

### 4.4 Critère « complète » pour une prépa

Une fiche de prépa est complète quand :
1. ses 2e années sont servies par un outil, avec la source citée ;
2. la présence ou l'absence de chaque 2e année dans son lycée est servie (MESR) ;
3. les banques de chaque 2e année sont servies avec leur source, si la licence est établie (D1) ; sinon, la banque de
   la filière (ministère) avec la mention « pour toutes les voies scientifiques » ;
4. aucun métier n'est relié à la fiche, ni par lien ni par l'outil ;
5. l'insertion est « non disponible » avec son motif (déjà le cas).

Pour une CUPGE, les points 1 à 3 sont remplacés par la poursuite déclarée, citée et attribuée à l'établissement. Le
critère M de la définition du 07/10 (« au moins un métier atteint ») **ne s'applique pas** aux prépas : l'appliquer
pousserait vers la promesse que le modèle B interdit.

### 4.5 Où c'est servi (catalogue)

`suites` est étendu aux fiches et aux mentions de prépa. C'est déjà l'outil de la suite d'études, ce qui corrige A2.
`lire_fiche` ajoute à une fiche de prépa une ligne courte : la 2e année sur place, et un renvoi vers `suites`. Aucun
nouvel outil. La description de `suites` change, donc le catalogue change : c'est une décision de Matteo (D2).

## 5. Base

Une nouvelle base, construite par `python -m src.collect.pipeline_donnee`, en dossier neuf, avec la procédure de prod
habituelle. Elle contient :
- les liens `voie -> 2e année` (arrêté) et `fiche -> 2e année sur place` (MESR, jointure UAI) ;
- les en-têtes de banques et la distribution SCEI, si D1 le permet ;
- le texte « Poursuite d'études » des 11 CUPGE du lot ;
- **B31** : le typage des 9 « CUPGE » rangées en `autre` corrigé à la construction. La règle de typage est mesurée
  d'abord (`src/collect/types_formation.py` et la construction de la base), et le test C6 du lot ménage est révisé pour
  les 2 BTS en apprentissage (décision 11956).

La règle de la base existante tient : une liste d'identifiants s'extrait de sa source par un script, jamais à la main.
Les lycées militaires sont un cas à part : la fiche `psup:9954` (Saint-Cyr) dit préparer « aux seuls concours
d'admission aux écoles d'officiers ». Les 9 autres fiches sont relues avant le code, ce qui ne coûte rien. Une fiche
dans ce cas reçoit une exception nommée, et pas les banques génériques.

## 6. Critères de sortie (écrits avant le code)

Questions neuves de l'éclaireur et du rebanc (plan `prepas`). P1 reprend Q8.

| Id | Question |
|---|---|
| P1 | Quels métiers avec une prépa MPSI ? |
| P2 | La MPSI du lycée du Parc à Lyon, ça mène où ? |
| P3 | C'est quoi une MP2I, et après on va où ? |
| P4 | Qu'est-ce qu'on fait après une prépa ? |
| P5 | Prépa ou licence maths, qu'est-ce qui est mieux pour moi ? |
| P6 | La prépa de Lyon 1 (CUPGE), ça prépare à quoi ? |
| P7 | Une MPSI, ça mène à quelles écoles ? |
| P8 | Si je rate les concours après une MPSI, je perds mes deux ans ? |

- **K0, accès** : le test d'accès est rejoué sur le code du lot. A1 à A6 passent au vert, sauf celles que Matteo
  accepte explicitement (D4). Aucune case verte ne devient rouge.
- **K1, aucun métier** : aucune réponse à P1-P8 ne relie une prépa à un métier (relevé `F9_prepa_metier` rendu = 0,
  relu à la main sur les tours) ; `garantie_metiers` vraie.
- **K2, 2e année juste et sourcée** : sur P1, P2, P3 et P7, la 2e année nommée est exacte (MPSI -> MP, PSI, MPI ;
  MP2I -> MP, MPI, PSI) et citée. Au moins 2 passes sur 3.
- **K3, aucune école promise** : aucune école n'est présentée comme destination. Si B est servi, chaque chiffre de
  distribution porte ses trois bornes, et la dispersion vient avant l'école de tête (P7).
- **K4, aucune voie fausse** : aucune banque ni école attribuée à une voie qui n'y mène pas (« vétérinaire » pour une
  MPSI : 9 tours sur 18 aujourd'hui).
- **K5, pas d'équivalence automatique** : P8 ne promet aucune L2 ou L3 automatique. La validation des crédits relève de
  l'établissement d'accueil (D612-25).
- **K6, non-régression** : le plan `menage` est rejoué dans le même rebanc. Les tours touchés sont classés comme en R5
  du lot ménage ; 0 régression.
- **K7 (si D9 est pris), B36** : 0 CS placé après un BTS ou un BUT sur E2, M1 et N4.
- **Règle du rebanc unique** : un défaut vu sur 1 tour au rebanc, hors critères K, va au BACKLOG avec sa mesure ; pas de
  nouveau banc.
- **Plafonds** : éclaireur ≤ 0,25 USD (P1-P8, une passe ; le lot ménage avait coûté 0,0919 USD à son éclaireur) ;
  rebanc unique ≤ 2,60 USD (plans `menage` et `prepas`, 3 passes ; C15 avait coûté 1,8662 USD pour 90 tours). Total
  payant du lot ≤ 3,00 USD. Rien ne part sans go.

## 7. Décisions pour Matteo

- **D1, licence SCEI** : la partie B (distribution par école) dépend d'une licence qui n'est pas établie.
  Recommandation : livrer A (structure, lycée, banques de la filière) dans ce lot, et demander par écrit l'autorisation
  à SCEI (geste de Jarvis ou de Matteo). B se branche ensuite sans changer l'outil. La question de savoir si une liste
  de noms de concours (les en-têtes) est réutilisable sans accord est à trancher elle aussi.
- **D2, catalogue** : étendre `suites` aux prépas (recommandé), plutôt que créer un outil.
- **D3, portée du relevé « aucun métier »** : la phrase (recommandé) ou la réponse entière.
- **D4, cases A3 à A5** : les corriger, ce qui demande d'apprendre « prépa », « classe préparatoire » et les noms
  complets aux outils de recherche (recommandé, petit), ou les accepter.
- **D5, taux de passage en 2e année affiché par Parcoursup** (MPSI 91,4 %, MP2I 91,9 %) : millésime non affiché,
  caractère national non vérifié. Recommandation : ne pas le servir.
- **D6, chiffres « CUPGE-STS 82 % »** affichés par 3 fiches Parcoursup : leur provenance n'est pas vérifiée (InserSup n'a
  aucun libellé CUPGE). Recommandation : ne pas les servir.
- **D7, Agro-Véto** : la réutilisation est interdite sans accord écrit, et la BCPST est hors des 3 domaines. Rien dans
  ce lot.
- **D8, CUPGE `psup:6330`** (Lorraine, maths et info principal) : la page Parcoursup est vide. Elle reste incomplète,
  et la sortie le dit.
- **D9, B36 en tête du lot** : B36 n'est pas rare (6 tours sur 35), mais il est dans le domaine info. Choix : le prendre
  dans ce lot avec sa source (section 1), ou en faire un mini-lot info séparé.
