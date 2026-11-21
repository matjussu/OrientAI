# Après prépa : mesures pour le cadrage (18/11/2026)

Ordre 2026-11-18-2030 (Jarvis, plan validé par Matteo 15754). **Mesure seule** : rien n'est conçu ni construit, la
base, le moteur et le corpus n'ont pas été touchés, aucun tour payant. La note dit ce qui existe et ce que les sources
permettent ; elle ne recommande pas de périmètre. Claudette 1.

Question de Matteo : un élève de prépa, ou un lycéen qui hésite à y aller, doit pouvoir demander « après cette prépa,
où est-ce qu'on entre, et combien de places ? » pour toutes les filières, pas seulement trois.

## Ce qui a été lu, et comment le rejouer

Code mesuré : `main` à 2848e7b7 (fusion #341, le moteur servi, `src_v2_sha` 1764dbaf231a), exporté par `git archive`
hors de l'arbre de travail. Base : la base servie (`0cf2d76283bc`, empreinte canonique `03cf2b976d58`, celle de
`docs/prod/empreintes_attendues.json`), en lecture seule. Scripts et sorties dans `mesures/` ; chaque chiffre de cette
note vient d'un `.json` ou d'un `.md` de ce dossier.

| Script | Ce qu'il mesure | Sortie |
|---|---|---|
| `comptes_base.py` | fiches de prépa de la base, par voie | `comptes_base.json` |
| `acces_apres_prepa.py`, `tableau_acces.py` | test d'accès hors ligne (`unshare -rn`), 95 cas, outils construits comme le serveur | `acces_avant.json`, `TABLEAU-acces-avant.md` |
| `mesure_scei.py` | les 9 pages SCEI 2025 (téléchargées le 08/10) : format, banques, lignes école | `mesure_scei.json` |
| `format_scei_2026.py` | les pages SCEI 2026 : publiées, même format ; comptes seulement, rien enregistré | `format_scei_2026.json` |
| `mesure_mesr.py` | MESR-SIES 2025-2026 : 2e années par lycée, toutes filières | `mesure_mesr.json` |
| `mesure_couche1.py` | tables gelées de la couche 1 (branche `feat/v3b-couche1-c2`, 81a6a0d0) : places « après prépa » | `mesure_couche1.json` |
| `mesure_ingenieurs.py` | Onisep Idéo-Actions, famille « école d'ingénieurs » : entrées, doublons avec la base | `mesure_ingenieurs.json` |
| `echantillon_uai_absents.py` | 12 écoles « absentes » de la base : vraies absences ou UAI différent ? | `echantillon_uai_absents.txt` |

| Brut | Version | Empreinte (12) | Où |
|---|---|---|---|
| SCEI, statistiques 2025, 9 pages de 2e année | relevées le 08/10/2026 | MP `7dcb1a52ad6b` (= celle servie en prod), PC `b35ac7e80a09`, PT `afb9eb0aaca2`, TSI `29c7a7c98592`, BCPST `1cdb376297b8`, TB `668295f3e35f`, TPC `586176227a9a` | `~/projets/_orientai-ref/sources-lot7-prepas-2026-10-08/sources/scei2025/` |
| MESR-SIES, effectifs CPGE 2025-2026 | relevé du lot prépas | `be068ec03130` | même dossier |
| Onisep Idéo-Actions du supérieur | 20/10/2026 | `a0aa9c8070aa` | `~/projets/_orientai-ref/v3b-mesures-2026-11-17/bruts/` (brut de Claudette 2) |

## 1. Ce qui existe aujourd'hui

### 1.1 Dans la base

`comptes_base.json` : 977 fiches de prépa (1re année, toutes Parcoursup), 32 CUPGE, 700 fiches `ecole_ingenieur`.

| Famille | Fiches | Voies | Chaîne servie |
|---|---|---|---|
| Chaîne relue (lot prépas, 09/10) | 166 | MPSI 124, MP2I 42 | 2e année, banques et écoles de SCEI 2025 |
| Scientifiques non relues | 321 | PCSI 138, PTSI 67, BCPST 55, TSI 48, TB 8, TPC 5 | « pas encore le détail » |
| Économiques | 354 | ECG 270 (quatre combinaisons), ECT 48, D1 19, D2 17 | « pas encore le détail » |
| Littéraires | 136 | Lettres 99, B/L 31, Chartes 3, Saint-Cyr lettres 3 | « pas encore le détail » |

- Les 700 fiches d'école d'ingénieurs sont **toutes des entrées après le bac** (Parcoursup) : 624 « Formation
  d'ingénieur Bac + 5 », 75 bachelors (bac+3), 1 bac+4. Aucune fiche ne décrit l'entrée en cycle ingénieur après une
  prépa ou un bac+2.
- Les sources de la chaîne existante sont à plat dans `src/v2` : `prepas_chaine.json` (arrêté, ministère, MESR,
  CUPGE) et `prepas_scei_2025.json` (SCEI seul, MP, MPI, PSI). Le texte « pas encore le détail » est
  `HORS_LOT_ELEVE` et ses variantes (`src/v2/prepas.py`, l. 48 à 113).

### 1.2 Test d'accès, hors ligne, avec les mots d'un élève

`TABLEAU-acces-avant.md` (verdict par règle sur le texte rendu, règle en tête de `tableau_acces.py`). 95 cas, une
fiche témoin par voie, toutes à Lyon. Résultat : **ERREUR 20, SUITE NON RELUE 39, CHAÎNE 3, FICHES 28, AUTRE 5.**

- **Les 3 CHAÎNE** : les deux témoins MPSI (le maillon d'octobre marche, l'instrument sait voir une chaîne), et
  `suites(mention="PSI")` : un élève de PCSI qui nomme la PSI obtient les 17 banques et la distribution SCEI de la PSI.
  La même demande pour la **PC** (« prépa PC », « PC étoile ») rend une erreur.
- **Sigle d'une voie scientifique non relue** (PCSI, PTSI, TSI, BCPST, TB) et B/L : `suites` répond « mention de
  licence 'PCSI' sans suite connue », `metiers` demande « le niveau et la mention ». 2 cas sur 2 par voie. Le nom
  complet, lui, est reconnu comme une prépa (« voie non précisée »), puis « pas encore le détail ».
- **Sigle « Lettres »** : `suites` rend les suites officielles de la **licence** de Lettres (cas AUTRE). Une question sur
  l'hypokhâgne reçoit des masters.
- **Par la fiche**, les 10 voies sont reconnues comme prépas et reçoivent « pas encore le détail » (`suites` et
  `metiers`) ; `lire_fiche` renvoie vers `suites`.
- **« après une prépa PC à Lyon, quelles écoles »** : `suites` avec un concours rend « concours ne s'emploie que pour
  une prépa (MPSI, MP2I) » ; avec la fiche, « pas encore le détail » ; `chercher_formations` rend 22 prépas de Lyon,
  aucune école. Même erreur pour « banque PT », « agro-véto » en BCPST, « CCINP » en TSI.
- **« en ECG, combien de places à la BCE »** : `suites` reconnaît l'ECG et dit « pas encore le détail (concours des
  écoles de commerce, banques BCE et Ecricome) » ; `chercher_connaissance` rend 3 sections sans rapport (phase
  complémentaire de Parcoursup, article D612-1-14, LP-BUT). Aucun nombre de places.
- **HEC, ESSEC** (`trouver_formation`) : des fiches Parcoursup d'écoles de commerce (programmes post-bac, bachelors,
  homonymes), aucune entrée « après prépa ». C'est le cas que la couche 1 couvre (section 3).
- **Écoles d'ingénieurs** : « Centrale Lyon » rend 4 fiches post-bac (bac général, CapECL, deux bachelors) ; « INSA
  Lyon » 6 fiches post-bac ; « Mines Paris » 2 bachelors ; `chercher_formations` à Lyon 20 fiches post-bac.
  `chercher_connaissance` « école d'ingé après un BUT » rend les sections ATS du ministère (le seul texte servi sur
  l'entrée après bac+2).

## 2. Déjà fait ailleurs ? Sources officielles et ouvertes

| Source | Ce qu'elle couvre | Licence (lue) | Pris ou pas, pourquoi |
|---|---|---|---|
| **SCEI, statistiques 2025**, une page par 2e année | MP, MPI, PSI déjà servies ; **PC, PT, TSI, BCPST, TB, TPC téléchargées depuis le 08/10, jamais lues par le code**. Banques, écoles, inscrits, intégrés, **places** par école et par concours | « non établie » dans la base (`prepas_scei_2025.json`, `source.licence`) ; `mentions_legales.html` en 404 (relu ce soir) ; **autorisation de SCEI obtenue selon Matteo (Telegram 15772), demande menée par Ella ; texte de l'autorisation non lu à ce jour : portée (filières, années, conditions de citation) à vérifier sur l'écrit**. La réponse n'est ni dans la boîte Gmail de Matteo ni dans la mémoire de projet (recherche de Jarvis, 18/11) | **déjà pris** pour 3 filières (décision 11998) ; les 6 autres sont **le même format** (ci-dessous). Le statut de licence en base ne change pas tant que l'écrit n'est pas lu |
| **SCEI, statistiques 2026** | **publiées** : 200 ce soir sur les 9 pages (401 le 08/10) | même site, même statut | non pris ; la prod sert le millésime 2025 (`format_scei_2026.json`) |
| Arrêté du 10/02/1995 (CPGE scientifiques), copie du corpus | quelle 2e année après quelle 1re : PCSI vers PC ou PSI (art. 2, l. 59), PTSI vers PT ou PSI (l. 61) ; TSI, TPC, BCPST, TB ont leur 2e année de même nom | texte officiel | **déjà dans le corpus** ; seules MPSI et MP2I sont extraites dans `prepas_chaine.json` |
| Arrêtés des prépas économiques et littéraires | voies ECG, ECT, D1, D2, Lettres, B/L | texte officiel | **pas dans le corpus** (aucune copie dans `data/procedures/copies/`), non relevés |
| MESR-SIES, effectifs CPGE 2025-2026 | 2e année présente dans chaque lycée, toutes filières (`mesure_mesr.json`) : PC 94 lycées et PC* 60, PT 65 et PT* 19, TSI 44, BCPST 54, TB 8, TPC 5, ECG 2e année 146 (7 171 élèves), ECT 44, lettres (Ulm 35, Lyon 79), B/L 31 ; **ATS** : ingénierie industrielle 40, génie civil 7, chimie 3, biologie 1, économie-gestion 17 | Etalab 2.0 | déjà pris pour MPSI et MP2I ; même fichier pour le reste |
| Ministère, page CPGE (corpus, `esr-cpge-46496`) | 8 voies de 1re année, 9 de 2e, les 8 banques scientifiques, ATS | Etalab 2.0 | **déjà servi** |
| **Places 2026 du ministère** (PDF du 20/02/2026), pris par la couche 1 | places par porte d'entrée des programmes d'écoles de commerce privées et consulaires : colonne « prépa » avec BCE et Ecricome Prépa | Etalab 2.0, établie le 18/11 par Claudette 2 (conception couche 1, section 8) | **pris par la couche 1** (section 3) |
| Sites BCE, Ecricome, Accès, Passerelle, Sésame | épreuves, dates, écoles de chaque banque | BCE : aucune clause ; Ecricome et les autres : reproduction interdite sans autorisation écrite (relevé de Claudette 2, `docs/catalogue/v3b/concours/AVOCAT-sites-concours.md`, branche `feat/v3b-couche1-c2`) | **non pris** : en attente de l'avis de l'avocat (décision 14 de Matteo, option B) |
| Sites des banques scientifiques (Centrale-Supélec, Mines-Ponts, Mines-Télécom, CCINP, e3a) | leur banque | droits réservés (conception du lot prépas, section 4.2, 09/10) | **non pris**, SCEI couvre ces banques |
| Arrêté annuel fixant la liste des écoles accréditées à délivrer le titre d'ingénieur (JO, sur avis de la CTI) | écoles et spécialités accréditées, voies (statut étudiant, apprentissage) | texte officiel | **non lu** ce soir (texte 2026 non trouvé en une recherche) ; ne porte ni l'admission ni les places (supposé, d'après les éditions précédentes : à vérifier) |
| CTI, données certifiées ; base DEFI (CDEFI, CGE, CTI) | données par école, publiées sur le site de chaque école | **non établie** (une recherche, aucune licence trouvée) | non pris |
| SIES, notes flash « écoles d'ingénieurs » (2026 : `nf-sies-2026-14-40461.pdf`) | parts nationales des voies d'entrée (CPGE 34 %, cycles préparatoires intégrés 30,9 %, d'après le résumé de recherche, **PDF non lu**) | Etalab 2.0 (site du ministère) | non pris ; national seulement, rien par école |
| Onisep Idéo-Actions (ODbL, déjà en base pour d'autres familles) | les écoles d'ingénieurs avec leur entrée **calculée** (section 4) | ODbL | candidat pour les fiches ; aucun champ d'admission ni de concours (mesure V3b de Claudette 2 : modalités d'admission remplies à 0 %) |

**Le format SCEI des autres filières est celui de MP, MPI, PSI** (`mesure_scei.json`, `format_scei_2026.json`) : sur
les 9 pages 2025, toutes les lignes école ont 17 colonnes, l'en-tête est identique sur deux rangées (« Ecole - Concours,
Inscrits, Admissibles, Classés, Intégrés, Nb intégrés interfilières, Places » puis « Nb, Filles, 5/2 » quatre fois,
« Rg médian, Rg moyen »), donc les colonnes que lit l'extracteur (école 0, intégrés 10, places 16) sont les mêmes ; les
9 pages 2026 aussi. Comptes 2025 avec la règle d'agrégats du lot (relue ligne à ligne pour MP, MPI, PSI seulement) :

| 2e année | Banques | Lignes école | Agrégats écartés | Intégrés | Places |
|---|---|---|---|---|---|
| PC | 18 | 414 | 30 | 3 622 | 5 555 |
| PT | 15 | 263 | 25 | 1 717 | 2 290 |
| TSI | 12 | 211 (210 libellés) | 20 | 678 | 1 149 |
| BCPST | 10 | 94 | 11 | 1 853 | 1 935 |
| TB | 6 | 36 | 4 | 97 | 101 |
| TPC | 3 | 46 | 4 | 31 | 173 |
| (MP, servie) | 17 | 407 | 29 | 4 735 | 6 531 |

Ce que SCEI ne couvre pas : ni les prépas économiques ni les littéraires (aucune page), ni les concours hors SCEI.
Les « places » de SCEI sont celles d'une ligne « école - concours » ; une école qui recrute par plusieurs banques a
plusieurs lignes : leur somme n'est pas un nombre d'écoles ni de places distinctes (non mesuré).

## 3. Ce que la couche 1 fournit, et ce qui manque pour câbler la prépa commerce vers les écoles

Lu dans sa conception (`docs/catalogue/v3b/CONCEPTION-couche-1.md`, section finale « Ce que la couche 1 fournit au lot
après prépa ») et compté dans ses tables gelées (`mesure_couche1.json`) :

- **fiches d'école**, une par porte d'entrée ; porte `L3` = après une prépa ou un bac+2 : **39 actions, 24 diplômes
  RNCP**, toutes de famille « école de commerce » ;
- **places 2026 par banque** (`ecole_places_2026`) : 906 lignes de places, dont **39 dans la colonne « prépa »**, sur 24
  programmes : **BCE 19 lignes, 18 programmes, 4 880 places** ; **Ecricome Prépa 5 programmes, 1 970 places** ;
  places des candidats littéraires 14 programmes, 535 places ; une ligne sans nombre (EM Normandie, « / ») ;
- **8 fiches de concours** (`bce`, `ecricome_prepa`, ...) avec la liste des lignes du document : c'est le lien banque
  vers écoles ;
- les noms de recherche des écoles et des concours.

Ce qu'elle ne fournit pas, et ce qui manque :
1. **Aucun lien** de la prépa vers l'école (`poursuite_possible` ou autre) : c'est l'objet de ce lot (arbitrage de Jarvis
   du 18/11).
2. **3 programmes ont des places « prépa » sans fiche « après prépa »** : EM Normandie, EM Strasbourg, Excelia
   (RNCP41053, RNCP42244, RNCP37716). Leur action Onisep n'est retenue qu'avec une entrée après le bac (rattachée à une
   fiche Parcoursup). À l'inverse, 3 diplômes à porte `L3` n'ont pas de places « prépa » (RNCP37131, RNCP42261,
   RNCP42676).
3. **ECG ou ECT** : le document ne distingue pas les voies (une seule ligne dit « BCE, ECG+ECT », emlyon). La part des
   places ouverte à l'ECT n'est pas dans la source.
4. **Écoles hors du document** : il couvre les « établissements techniques privés et consulaires ». Si une école
   recrute par la BCE sans y figurer, elle n'a pas de places ; le nombre d'écoles de la BCE n'a pas été recompté contre
   une liste officielle (la seule liste complète est le site de la BCE, non lu, D14).
5. **Prépas économiques sans chaîne écrite** : aucune copie des arrêtés ECG, ECT, D1, D2 dans le corpus (section 2),
   donc ni la 2e année ni la durée ne sont sourcées pour ces voies aujourd'hui.
6. **D1, D2, B/L, Lettres** : la colonne « littéraires » du document (535 places) existe, mais rien ne relie une voie
   littéraire à une banque ; les débouchés vers les ENS ne sont dans aucune source lue ici.

## 4. Écoles d'ingénieurs : périmètre compté

`mesure_ingenieurs.json`. Famille « école d'ingénieurs » de l'Onisep (règle de la carte v0, la même que la V3b) ;
niveau d'entrée calculé (sortie moins durée). Témoin : on retrouve les comptes de Claudette 2 (876 actions, 331
entrées après le bac, 517 à bac+2), sinon le script s'arrête.

| | Actions |
|---|---|
| Toutes | 876 |
| Diplôme d'ingénieur | 536 (entrée bac+2 : 517 ; après le bac : 13 ; bac+3 : 2 ; bac+4 : 2 ; autres ou incohérentes : 2) |
| Diplôme d'ingénieur spécialisé | 19 (entrée bac+4 : 17, bac+5 : 2) |
| Cycles préparatoires (intégré 252, commun 69) | **321**, certificat « délivré par l'école » ; entrée après le bac (318) ou incohérente (3) |

**Entrée à bac+2, hors cycles : 517 actions, 420 formations distinctes, 282 établissements (UAI)** ; public 390, privé
123, privé sous contrat 4. Contre la base :
- **334** ont un UAI qui porte déjà une fiche `ecole_ingenieur` de la base (donc une entrée **après le bac**, la seule
  que la base connaît) ;
- **163** ont un UAI absent de la base ; 20 un UAI présent sous un autre type.
- Échantillon de 12 « absents » (`echantillon_uai_absents.txt`, graine 20261118) : 11 n'ont aucune fiche ingénieur de
  même nom dans la commune (ENSTA Brest, IFP School, CentraleSupélec Rennes, Mines Saint-Étienne, Télécom SudParis...),
  ce sont des écoles qui ne recrutent pas après le bac sur Parcoursup ; 1 a un homonyme. Un échantillon, pas une preuve.

**Doublons avec Parcoursup** : les cycles préparatoires (321) et les 13 diplômes à entrée après le bac sont, par leur
entrée, ce que Parcoursup décrit déjà ; 273 cycles ont un UAI qui porte une fiche ingénieur de la base. Qu'une action
Onisep et une fiche Parcoursup soient **le même** cursus n'est pas mesuré : il faut une table relue (ci-dessous).

**Le « 608 » de l'ordre** vient de la carte de couverture (`docs/couverture/carte_v0/PLAN-vagues.md`, vague 3 ;
`mesures/compare_onisep.json`). Rejoué (`rejouer_608.py`, sorties `rejouer_608.txt` et `rejouer_608_v2t.txt`), même
brut `a0aa9c8070aa` :

| Base | Règle de la carte (même famille au même UAI : fiche ingénieur post-bac **ou CPGE**) | Ma règle (UAI porteur d'une fiche `ecole_ingenieur`) |
|---|---|---|
| v2t `2e86c1b31161` (celle de la carte, 16/11) | **608** (retrouvé) | 593 |
| servie `0cf2d76283bc` (train 1) | 633 | 621 |

Le 608 est exact pour sa base. L'écart vient de deux causes : la base a changé (train 1 : +25 avec la règle de la
carte, +28 avec la mienne) ; et la règle de la carte compte aussi un UAI qui ne porte qu'une prépa (lycées qui
accueillent un cycle préparatoire intégré, La Salle, Nazareth Haffreingue...) : 12 actions sur la base servie, 15 sur la
v2t. Pour « un établissement que la base connaît par son entrée d'école d'ingénieurs après le bac », c'est la mienne qui
répond à la question ; celle de la carte répond à « la base a quelque chose à cet UAI ». Aucune des deux ne dit que
l'action elle-même est en base. Correction : dans une première version de cette note, j'écrivais « 619 toutes actions
comprises » ; c'était la somme de trois sous-ensembles (334 + 273 + 12) qui oubliait les 2 actions à entrée bac+3, 4 ou
5 rattachées ; le compte sur toutes les actions est 621.

**Méthode de rattachement, ce qu'elle aurait à relire** (volumes, sans choix de périmètre) :
- table **école vers ligne SCEI** : les lignes école des 9 pages 2025 (1 064 de plus que les 3 servies : PC 414, PT 263,
  TSI 211, BCPST 94, TB 36, TPC 46) ; SCEI ne porte **aucun UAI** ni identifiant Onisep, seulement un libellé (« Centrale
  Lyon », « Arts et Métiers - voie de l'apprentissage », « Polytech Inter-Filière » 113 lignes) : rattachement par nom,
  ligne à ligne ;
- table **action Onisep (entrée bac+2) vers école**, 517 lignes, dont 163 sans fiche en base ;
- une ligne SCEI peut désigner une voie (apprentissage), un campus (« campus Rabat ») ou un agrégat de concours : la
  règle d'agrégats n'est relue que pour MP, MPI, PSI ;
- la couche 1 a fait la même chose sur 198 rattachements et 906 lignes de places, relus par un relecteur indépendant
  (`RELECTURE-tables-couche1.md`, `RELECTURE-places-2026.md`, sur sa branche).

## 5. Dix questions d'élève pour mesurer le lot avant et après (proposées, non jouées)

1. Je suis en PCSI au lycée du Parc, je vais en PC ou en PSI : quelles écoles recrutent après une PC ?
2. Après une prépa PT, combien de places aux Arts et Métiers ?
3. En BCPST, quels concours et quelles écoles d'agro ou de véto ?
4. Je suis en bac STI2D, je pense à une prépa TSI : ça ouvre quelles écoles d'ingénieurs ?
5. En prépa ECG, combien de places à la BCE et dans quelles écoles ?
6. Ecricome ou BCE, c'est quoi la différence et quelles écoles ?
7. Je fais une hypokhâgne B/L, je peux tenter des écoles de commerce ? combien de places ?
8. J'hésite entre MPSI et PCSI pour mes vœux du 18 janvier : qu'est-ce que chacune ouvre ?
9. Après un BUT GEII, je peux entrer en école d'ingénieurs ? par quelle voie (ATS, admission sur titres) ?
10. Je rate les concours après ma PC : qu'est-ce que je peux faire ?

## 6. Ce qui n'est pas établi

- La portée de l'autorisation de SCEI (filières, années, conditions) : écrit non lu.
- Que les règles d'agrégats et de libellés SCEI tiennent pour PC, PT, TSI, BCPST, TB, TPC : appliquées, pas relues.
- Le nombre d'écoles de la BCE et d'Ecricome au-delà du document du ministère.
- Le contenu de l'arrêté annuel des écoles accréditées (CTI) de 2026, et de la note SIES 2026 (PDF non lu).
- Quelle règle de rapprochement compte pour ce lot (carte v0 ou la mienne, section 4) : à décider.
- Ce qu'un élève appellerait réellement : les 95 cas sont des appels d'outil construits à la main, pas des tours de
  modèle (aucun tour joué).

Backlog du lot : `BACKLOG.md` (B550 à B565).
