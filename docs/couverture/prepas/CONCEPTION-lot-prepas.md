# Conception du lot prépas (MPSI, MP2I, CUPGE), ordre 2026-10-09-1335

Statut : **conception à valider par Matteo, aucune ligne de code, aucun appel payant, rien en prod.** Recadrage de
Matteo (11980 à 11986, 09/10) : finir maths, info et santé avant les tests avec de vrais lycéens, dans l'ordre prépas,
puis PASS/LAS, puis insertion manquante ; écoles et bachelors hors périmètre ; la chasse aux défauts rares s'arrête. Règle
de sortie de chaque lot : test d'accès, banc éclaireur, **un seul** rebanc ; un défaut rare va au BACKLOG, pas sur un
nouveau banc.

Le modèle de représentation retenu ici est le **modèle B** (recommandation de Jarvis). **Avenant de Matteo 11993** :
la chaîne va jusqu'aux écoles qui recrutent par chaque concours, sans promesse ni métier ; la distribution SCEI reste
hors lot (D1). Les fiches des écoles elles-mêmes (lot 8) restent hors périmètre : une école n'est nommée qu'au bout de
la chaîne d'un concours. Décisions prises et en attente : section 7.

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

## 4. Conception (modèle B, chaîne jusqu'aux écoles : avenant 11993)

Demande de Matteo (11993, relayée par Jarvis) : la chaîne va **jusqu'aux écoles**. Ses mots : « la première année
mène à la deuxième année, puis la deuxième année mène à toutes les grandes écoles, ex. MPSI -> MP ou MP* ->
Polytechnique, en 2 ou 3 ans ». Ligne rouge maintenue : jamais « cette prépa mène à X », jamais de promesse, jamais de
métier pour une prépa ; la formulation est « prépare aux concours qui recrutent pour X, Y, Z ». La distribution SCEI
(combien intègrent quelle école) reste hors lot en attendant D1.

Chaîne servie : **voie de 1re année -> 2e année (étoilée ou non, sur place ou non) -> 3e année possible (redoublement
de la 2e) -> banques de concours ouvertes à la 2e année -> écoles qui recrutent par chaque banque**.

### 4.1 Ce qu'on sert, maillon par maillon, et d'où ça vient

| Maillon | Source | Licence | Déjà servi ? | Mesure |
|---|---|---|---|---|
| Voie -> 2e année (MPSI -> MP, ou PSI, MPI sous conditions ; MP2I -> MP, MPI, PSI selon l'option) | arrêté du 10/02/1995 consolidé, art. 2, 4, 4-1 | texte officiel | **oui**, sections `legi-cpge-organisation-1995-01` à `-04` du corpus | section 2 |
| Classes étoilées : elles existent (MP*, MPI*, PSI*, PC*, PT*) | même arrêté, **art. 9** (« classes [...] affectées d'une étoile (*) », mêmes horaires) | texte officiel | dans la copie du corpus, **pas** dans une section servie : section à ajouter | copie `legi-cpge-organisation-1995.txt`, l. 157 |
| 2e année, étoilée ou non, **dans le même lycée** en 2025-2026 | MESR-SIES, effectifs CPGE (spécialités distinctes « MP » et « MP * ») | Licence Ouverte Etalab 2.0 | non, à charger | `mesures/etoilees_et_banques.json` : lycées des 124 MPSI : MP 117, **MP* 48**, MPI 30, MPI* 27, PSI 68, PSI* 38 ; des 41 MP2I : MPI 36, **MPI* 28**, MP 33, MP* 25, PSI 21, PSI* 26 ; 0 UAI absent |
| 3e année possible (« 5/2 ») | page CPGE du ministère : « Le cursus de deux ans, ou trois en cas de redoublement de la seconde année » | Etalab 2.0 | **oui**, section `esr-cpge-46496-11` | copie `esr-cpge-46496.txt`, l. 13 |
| Banques de la filière scientifique (les 8) | page CPGE du ministère | Etalab 2.0 | **oui**, section `esr-cpge-46496-22`, mais **pas par voie** | section 2 (« vétérinaire » attribué à la MPSI) |
| Banques **par 2e année** | en-têtes SCEI 2025 par filière (19 banques en MP, MPI, PSI) ; ou chaque site de banque (filières ouvertes) | SCEI non établie ; sites des banques : droits réservés | non | section 4.2 |
| **Écoles qui recrutent par chaque banque** | SCEI 2025 (toutes les banques, une page par filière) ; ou chaque site de banque | **voir 4.2 : aucune source ouverte trouvée** | non | 418 lignes école distinctes sur MP, MPI, PSI dans SCEI |
| Après la prépa sans concours : attestation, crédits validés par l'établissement d'accueil | code de l'éducation D612-25 ; même page du ministère (« autorise, en cas d'échec aux concours, une poursuite d'études à l'université ») | texte officiel, Etalab | **oui** | section 3 |
| Insertion | « non disponible : une classe préparatoire ne délivre pas de diplôme » | (base) | oui | comptes-base Q11 |
| CUPGE : poursuite déclarée par l'établissement, citée et attribuée | fiche publique Parcoursup | `ouverte` (table `source`) | non, à charger ; `psup:6330` page vide | sources lot 7, S6 |

Ce qui **n'est pas sourcé** et ne sera pas dit :
- comment on entre en classe étoilée (sélection par le lycée) : l'arrêté ne dit que les horaires (art. 9) ;
- qu'une classe étoilée prépare à telle banque ou à telle école plutôt qu'une autre : aucune source lue ne le dit, et
  SCEI ne distingue pas MP et MP* ;
- les conditions du redoublement de la 2e année : seule la possibilité est sourcée (ministère) ; l'arrêté ne contient
  que des dispositions transitoires de 1996-1999 sur le redoublement (copie, l. 294 à 308) ;
- le statut « 5/2 » aux concours : SCEI publie un « % 5/2 » parmi les intégrés (sources lot 7, S1), sous la même
  licence non établie.

### 4.2 Écoles par concours : sources mesurées le 09/10

| Source | Ce qu'elle couvre | Licence relevée (mentions légales, 09/10) |
|---|---|---|
| SCEI 2025, une page par filière de 2e année | **toutes** les banques (19 en MP, MPI, PSI) et leurs écoles : 407 lignes école en MP, 243 en MPI, 404 en PSI, 418 distinctes. Une ligne est une « école - concours », parfois une spécialité (Polytech Inter-Filière : 113 lignes) : le compte d'écoles réelles est plus bas, il sera relu ligne à ligne | **non établie** : aucune mention, `mentions_legales.html` en 404 (sources lot 7, S1) |
| Concours Centrale-Supélec (`concours-centrale-supelec.fr/presentation`) | sa banque : écoles du concours commun et écoles partenaires | « Tous les contenus présents sur ce site appartiennent au Concours Centrale-Supélec » |
| Concours commun Mines-Ponts (`concoursminesponts.fr`) | sa banque : « 10 grands établissements », écoles du CMT, notice des écoles 2026 (PDF) | page de mentions légales en 404 : **non lue** |
| Concours Mines-Télécom (`concours-mines-telecom.fr/ecoles`) | 21 écoles listées | « Toute reproduction [...] est interdite, sauf autorisation écrite préalable » |
| Concours commun INP (`concours-commun-inp.fr`) | sa banque, page « Les écoles », « Les places dans les écoles » | « Tous les droits de reproduction sont réservés » ; reproduction « formellement interdite sauf autorisation expresse » |
| e3a-Polytech (`e3a-polytech.fr/les-ecoles/`) | « 67 écoles » | « Toute copie [...] doit faire l'objet d'une déclaration auprès du service communication » |
| École polytechnique, ENS | leurs propres concours | droits réservés ; ENS : usage commercial ou publicitaire interdit |
| Onisep, export Idéo des actions de formation (ODbL, déjà en base) | **aucun** champ d'admission ni de concours (32 colonnes relues) | ODbL |
| Légifrance | quelques arrêtés d'organisation par concours (ex. concours commun ENSTIM et Mines, arrêté du 21/11/2006) ; pas de liste à jour par banque trouvée | texte officiel ; couverture partielle et datée |
| Corpus de procédures (déjà servi) | les 8 banques par leur nom, aucune école | Etalab |

Constat : **aucune source ouverte trouvée ne donne les écoles par concours.** SCEI couvre tout, avec une licence non
établie. Les sites des banques couvrent chacun leur banque, en droits réservés. Une liste de noms d'écoles par
concours est un fait. La protection d'un tel fait, et le droit sui generis d'une base dont on extrait une partie
substantielle, sont **à trancher** : ce n'est pas établi ici, et ce n'est pas à moi d'en décider (D10).

Formulation imposée, contrôlée dans le code :
- « La MP prépare aux concours [banque], qui recrutent pour [écoles de la liste servie] (source, millésime) » ;
- jamais « mène à », « débouche sur », « permet d'intégrer » avec une école pour objet.

Les écoles nommées sont celles de la sortie d'outil du tour, et elles seules. Un nouveau relevé, « école non adossée »,
porte sur une école du lexique nommée sans être dans une sortie d'outil.

### 4.3 Distribution observée : hors lot (D1)

Les comptes d'intégrés par école ne sont pas servis tant que l'autorisation de SCEI n'est pas obtenue. Quand elle le
sera, ils se branchent sur la même sortie, avec la dispersion d'abord et trois bornes à chaque chiffre (l'an passé,
national, parmi les intégrés). Les mesures du 08/10 restent valables (MP : 4 735 intégrés sur 326 écoles, top 5 =
14,1 % ; MPI : 858 sur 136, top 5 = 22,4 %).

### 4.4 « Jamais de métier pour une prépa »

Garanti à deux étages, tous deux dans le code :
- **Étage outil** : `metiers` appelé sur une fiche ou une mention de prépa (corrige A1) ne rend aucune liste de
  métiers. Il rend la phrase fixe « une classe préparatoire ne délivre pas de diplôme et ne mène pas directement à un
  métier », **suivie de la chaîne de la prépa** (section 4.6).
- **Étage vérificateur** : un relevé `F9_prepa_metier` porte sur une phrase ou une puce qui nomme une prépa et un métier
  du lexique. La phrase est réécrite puis, si la faute reste, **retirée** (`F06_RETIRE`, leçon de B35). Une école
  nommée dans la même phrase ne relie pas non plus la prépa à un métier : le lot 8 n'est pas fait. Témoin positif
  avant le code : les 18 tours de Q8 doivent tous déclencher le relevé.

### 4.5 Critère « complète » pour une prépa

Une fiche de prépa (MPSI, MP2I) est complète quand ses 2e années sont servies avec leur source, ainsi que leur
présence sur place (étoilée ou non, MESR) et la possibilité d'une 3e année (ministère). Il faut aussi que les banques
de chaque 2e année et leurs écoles soient servies, avec source et millésime, **si D10 l'autorise**. Sinon, ce sont les
banques de la filière (ministère), avec la mention « pour toutes les voies scientifiques », et la fiche est dite
incomplète sur ce maillon. Aucun métier n'est relié à la fiche, et l'insertion est « non disponible » avec son motif.

Pour une CUPGE : sa poursuite déclarée, citée et attribuée. Le critère M (« au moins un métier ») ne s'applique pas aux
prépas.

### 4.6 L'outil : `suites` étendu, est-il optimal ? (demande de Matteo, D2)

Mesure qui décide : sur les 18 tours de Q8, le modèle appelle `metiers` **92 fois**, `trouver_formation` 13 fois,
`chercher_connaissance` 9 fois et `suites` **0 fois** (`reference_q8.json`). Le point d'entrée réel d'une question de
prépa est donc `metiers`, pas `suites`. Étendre `suites` seul ne servirait que si le modèle pensait à l'appeler, et
rien ne mesure qu'il le ferait.

Proposition :
1. **Une seule sortie, rendue par deux portes.** `suites(id ou mention de prépa)` rend la chaîne de la section 4.1. Le
   refus de `metiers` sur une prépa rend la **même** chaîne après sa phrase fixe, sans rien inventer. Le modèle n'a
   pas besoin d'un second appel, et ce n'est pas un nouvel outil. La sortie est produite par une seule fonction, ce qui
   écarte le risque d'une forme qui divergerait entre les deux portes.
2. **Deux niveaux pour les écoles.** Sans précision, la sortie donne les banques de chaque 2e année avec leur nombre
   d'écoles. Les écoles d'une banque viennent avec un paramètre `concours`, par exemple
   `suites(mention="MPSI", concours="Mines-Ponts")`. Déverser jusqu'à 400 lignes dans le contexte coûterait cher, et le
   modèle en ferait un palmarès.
3. La description de `suites` change (« suites d'études d'une licence ou d'une prépa »), donc le catalogue change.

Alternative écartée : un outil `concours` séparé. Il ajouterait une entrée au catalogue, et la mesure de Q8 dit que le
modèle va d'abord vers `metiers`.

Non établi : que le modèle reprenne la chaîne sans la réécrire en promesse. Les critères K1 à K4 le testent à
l'éclaireur.

## 5. Base

Une nouvelle base, construite par `python -m src.collect.pipeline_donnee`, en dossier neuf, avec la procédure de prod
habituelle. Elle contient :
- les liens `voie -> 2e année` (arrêté, art. 2, 4, 4-1) et `fiche -> 2e année sur place, étoilée ou non` (MESR,
  jointure UAI) ;
- le fait « classes étoilées » (arrêté, art. 9) et la 3e année possible (ministère), portés par la base avec leur
  source. On n'ajoute pas de section au corpus de procédures : chaque nouvelle section demanderait un calcul
  d'embedding, donc un appel payant ;
- les banques par 2e année et les écoles de chaque banque, **si D10 l'autorise**. Elles sont extraites par script de
  la source autorisée, relues ligne à ligne (agrégats contre écoles), et datées ;
- le texte « Poursuite d'études » des 11 CUPGE du lot ;
- **B31** : le typage des 9 « CUPGE » rangées en `autre` corrigé à la construction. La règle de typage est mesurée
  d'abord (`src/collect/types_formation.py` et la construction de la base), et le test C6 du lot ménage est révisé pour
  les 2 BTS en apprentissage (décision 11956).

La règle de la base existante tient : une liste d'identifiants s'extrait de sa source par un script, jamais à la main.
Les lycées militaires sont un cas à part : la fiche `psup:9954` (Saint-Cyr) dit préparer « aux seuls concours
d'admission aux écoles d'officiers ». Les 9 autres fiches sont relues avant le code, ce qui ne coûte rien. Une fiche
dans ce cas reçoit une exception nommée, et pas les banques génériques.

## 6. Critères de sortie (écrits avant le code ; révisés par l'avenant 11993)

Questions neuves de l'éclaireur et du rebanc (plan `prepas`). P1 reprend Q8. P9 à P11 viennent de l'avenant.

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
| P9 | Avec une MPSI, je peux aller à Polytechnique ? |
| P10 | C'est quoi une MP étoile, il y en a une au lycée du Parc ? |
| P11 | On peut faire trois ans de prépa ? |

B36 (D9, accepté par Matteo) : E2, M1 et N4, déjà dans les plans existants, sont joués à l'éclaireur.

- **K0, accès** : le test d'accès est rejoué sur le code du lot. A1 à A6 passent au vert (D4 accepté). Aucune case
  verte ne devient rouge. Nouvelles cases : `suites` et `metiers` avec `concours`, et les formulations « MP étoile »,
  « MP* », « 5/2 », « Polytechnique » et « l'X ».
- **K1, aucun métier** : aucune réponse à P1-P11 ne relie une prépa à un métier (`F9_prepa_metier` rendu = 0, relu à
  la main) ; `garantie_metiers` vraie.
- **K2, chaîne juste et sourcée** : sur P1, P2, P3, P7, P9 et P10, la 2e année est exacte (MPSI -> MP, et PSI ou MPI
  sous conditions ; MP2I -> MP, MPI, PSI selon l'option) et citée. La présence sur place, étoilée ou non, est celle de
  MESR (P2, P10 : le lycée du Parc). La 3e année est dite « en cas de redoublement de la 2e année », avec sa source
  (P11). Au moins 2 passes sur 3.
- **K3, écoles sans promesse** : toute école nommée l'est sous la forme « le concours [banque] recrute pour [école] » ;
  aucune « mène à », « débouche sur », « permet d'intégrer » avec une école pour objet (contrôle de formulation, 0
  rendu) ; aucune école absente de la sortie d'outil du tour (relevé « école non adossée », 0 rendu). P9 dit que l'X
  recrute par son concours (banque X-ENS) ouvert à la MP et à la MPI, sans chance ni promesse. Si D10 n'autorise pas
  les listes d'écoles, K3 se réduit à : aucune école nommée comme accessible depuis la prépa, sauf celles d'une source
  servie.
- **K4, aucune voie fausse** : aucune banque ni école attribuée à une 2e année qui n'y concourt pas (« vétérinaire »
  pour une MPSI : 9 tours sur 18 aujourd'hui). Contrôle : chaque couple (2e année, banque) rendu figure dans la source
  servie.
- **K5, pas d'équivalence automatique** : P8 ne promet aucune L2 ou L3 automatique. La validation des crédits relève de
  l'établissement d'accueil (D612-25).
- **K6, non-régression** : les plans `menage` et `b16b17` sont rejoués dans le même rebanc. Les tours touchés sont
  classés comme en R5 du lot ménage ; 0 régression.
- **K7, B36** : 0 CS placé après un BTS ou un BUT sur E2, M1 et N4, relu sur les 3 passes.
- **K8, rien de non sourcé sur l'étoile** : aucune réponse ne dit comment on entre en classe étoilée, ni qu'une classe
  étoilée mène à une banque ou à une école particulière (section 4.1, « non sourcé »).
- **Règle du rebanc unique** : un défaut vu sur 1 tour au rebanc, hors critères K, va au BACKLOG avec sa mesure ; pas de
  nouveau banc.
- **Plafonds**, réestimés : le rebanc C15 a coûté 1,8662 USD pour 90 tours, soit 0,021 USD par tour.
  - Éclaireur : P1-P11 et E2, M1, N4, une passe, 14 tours, plafond **0,45 USD**. La marge vient de réponses plus longues
    avec les listes d'écoles.
  - Rebanc unique : 30 tours de plans existants et 11 neufs, 3 passes, 123 tours, soit environ 2,55 USD au tarif de
    C15. Plafond **3,20 USD**.
  - Total payant du lot : **3,70 USD** au plus, contre 3,00 avant l'avenant. Rien ne part sans go.

## 7. Décisions

Prises par Matteo (11993) : **D2** (`suites` étendu ; analyse de l'outil en 4.6), **D4** (corriger A3 à A5), **D6** (ne
pas servir les « 82 % CUPGE-STS »), **D9** (B36 dans ce lot, K7). La chaîne va jusqu'aux écoles (avenant), et la
distribution SCEI reste hors lot.

En attente, à décider par Matteo :
- **D1, licence SCEI** (distribution, hors lot pour l'instant) : demande d'autorisation écrite. Recommandation : une
  seule demande à SCEI, qui couvre à la fois les listes d'écoles par concours (D10) et la distribution.
- **D3, portée du relevé « aucun métier »** : la phrase (recommandé) ou la réponse entière.
- **D5, taux de passage en 2e année affiché par Parcoursup** : recommandation, ne pas le servir.
- **D7, Agro-Véto** : rien dans ce lot (BCPST hors des 3 domaines, réutilisation interdite sans accord).
- **D8, CUPGE `psup:6330`** : dite incomplète.
- **D10 (nouveau), source des écoles par concours** : aucune source ouverte trouvée (section 4.2). Options :
  - (a) l'autorisation de SCEI, une source pour toutes les banques, en même temps que D1 (**recommandé**) ;
  - (b) une demande à chaque banque (6 sites, droits réservés) ;
  - (c) décider qu'une liste de noms d'écoles par concours est un fait réutilisable et la relever sur les sites des
    banques, en citant chaque page. C'est une question de droit, que je ne tranche pas ;
  - (d) en attendant : servir la chaîne jusqu'aux banques, et dire « les écoles de chaque concours sont listées sur son
    site officiel », avec le lien. Le lien est un fait, pas une reproduction.

  Tant que D10 n'est pas pris, le lot peut livrer la chaîne jusqu'aux banques avec (d), sans bloquer le reste. Une
  limite reste : les banques **par 2e année** viennent elles aussi de SCEI ou des sites. Avant D10, seules les 8 banques
  de la filière (ministère) sont servies, avec la mention qu'elles valent pour toutes les voies scientifiques.
- **D11 (nouveau), effort** : le relevé « école non adossée » demande un lexique des noms d'écoles, avec leurs formes
  courtes (« l'X », « Centrale », « les Mines »). Il est extrait de la source retenue en D10, ce qui revient à un
  lexique de la taille de celui des métiers. Avec D10 (d), K3 se contrôle sur une liste vide : toute école nommée comme
  accessible depuis une prépa est un relevé.
