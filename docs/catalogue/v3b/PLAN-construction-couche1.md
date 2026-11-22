# V3b couche 1 : plan de construction (18/11/2026, rien n'est codé)

Ordre 2026-11-16-1340, demande de Jarvis du 18/11. Claudette 2. S'appuie sur `CONCEPTION-couche-1.md` (décisions D1 à
D9) et sur les tables relues (`RELECTURE-tables-couche1.md`). Les numéros de ligne cités sont ceux d'`origin/main`
6f0c6b1a ; ils bougeront avec #341.

## 0. Préalables (aucun commit avant)

| Préalable | État le 18/11 | Pourquoi il bloque |
|---|---|---|
| Fusion de #341 (Claudette 1, moteur) | ouverte, tête e38961b5 | elle touche `src/v2/outils.py` (+584 -54), `comparer`, `suites`, la ligne alternance, `format_d.py` : les mêmes fonctions que les commits C3 à C5 |
| PR B de Claudette 1 (base : `communes.py`, `alternance.py`, `session_catalogue.py`) | pas commencée | même construction de base (`base_etape_c.py`) ; C2 se branche après elle, ou les deux se rebasent : à arbitrer par Jarvis |
| Rapport du relecteur indépendant sur les tables | lancé par Jarvis | une ligne divergente passe en « non départagé » : les tables gelées en C1 sont celles d'après sa comparaison |
| B523 : InserSup à la portée de l'école certificatrice (60 lignes) | posée à Matteo | décide si C1 gèle ces lignes et si C3 les affiche |

Branche `feat/v3b-couche1` depuis `origin/main` après #341 (jamais la `main` locale, périmée). Commits étroits, un par
étape, chacun vert sur la suite complète passée fichier par fichier (méthode de Claudette 1 du 18/11, garde mémoire),
sous le verrou `/tmp/clairiere-lourd.lock`.

## 1. Ordre des commits

**C1, données gelées (aucun code moteur, aucune base).** Un script `docs/catalogue/v3b/tables/geler.py` écrit dans
`data/reference/` ce que la construction lira, pour qu'elle ne dépende plus des bruts hors dépôt :
- `v3b_actions.json` : les 342 lignes (338 actions) retenues, avec ce que dit chaque source, déjà lu : type RNCP et date de
  fin, intitulés Onisep et RNCP, sigle, porte d'entrée (`L1`, `L2`, `L3`, `M1`, `M2` depuis niveau de sortie moins
  durée), durée, prix (total, fourchette, année du tarif, texte source), certificateurs ;
- `v3b_insersup.json` : pour chaque ligne retenue de `v3b_rattachements.csv`, les trois parts à 12 mois (emploi salarié en
  France, poursuite, autre situation), l'effectif, la promotion, le salaire médian et sa promotion, depuis l'export du
  18/11 ;
- les trois tables relues restent la seule source du rattachement, du tiers et des places.
Le manifeste des bruts (sha256 de l'export Onisep, du RNCP, d'InserSup, du PDF) est écrit dans le même fichier. Tests :
forme, et un test de falsification par invariant (un « par an » partiel jamais pris pour annuel, une date de fin toujours
présente, trois parts qui font 100).

**C2, base (dépend de la PR B ou de son arbitrage).** Module `src/collect/ecoles_v3b.py`, sur le modèle de
`sites_universite.py` (lot Dauphine), branché dans `base_etape_c.py` comme lui (construction l. 1435, sources l. 1453,
entrées du manifeste l. 1479, contrôles l. 1550) :
- **enrichissement** des fiches Parcoursup rattachées (`rattache_nomme`, `rattache_probable`) : champs neufs, jamais une
  fiche à deux diplômes ; « valeur seule » pour les couples non départagés dont tous les diplômes ont le même type
  (aucun aujourd'hui, la règle reste) ;
- **fiches neuves** en espace `univ`, nature `ecole`, une par porte d'entrée (D8) : les 144 entrées en cours d'études,
  les 10 lignes `aucune_fiche` ; identifiant `univ:e` + 10 caractères de sha1(`AF|RNCP|porte`) ; jamais pour une ligne
  `hors_base`, `meme_action` ou `non_departage` ;
- **noms de recherche** (alias, comme `SiteUniversite._alias`) : intitulé Onisep, titre RNCP, sigle, nom de la banque
  d'épreuves (`lib_comp_voe_ins`) : c'est ce qui rend « bachelor ESSEC », « concours Sésame », « PGE ESSEC » trouvables
  (B517) ;
- **champs neufs** dans `data/reference/champs_etape_c.csv` : valeur du diplôme (phrase D3 ou « même valeur qu'une
  licence / qu'un master »), mot officiel et date de fin (D2, partie « si l'élève le demande »), prix total, prix moyen
  par an (arrondi D7), fourchette, places 2026 par porte (avec la page du PDF et la portée « programme, école »), délivré
  par (table des tiers, verdict `autre_ecole` seulement), devenir des diplômés (trois parts) et salaire avec sa promotion.
  Une seule définition par champ : la phrase propre à la fiche vit dans la valeur (sonde du 18/11) ;
- **contrôles** dans `controler()` (section 2) ; base construite au premier plan sous `flock -n`, diff table par table
  contre la base servie (`docs/v2/mesures/diff_bases.py`), base à blanc supprimée après son diff.

**C3, moteur (dépend de #341).** `src/v2/outils.py` :
- `chercher_formations` (l. 1302) : jointure des fiches `univ` de nature `ecole` aux portes `L1` et `L3`, filtre `statut`
  respecté pour elles (l. 1416 écarte aujourd'hui tout `univ` sur `prive`), bloc propre « Formations d'écoles hors
  Parcoursup » (l. 1450) avec le libellé « selon l'Onisep et le RNCP » ; bloc D4 « même valeur qu'une licence » sous une
  recherche de licences, jamais mêlé ;
- `chercher_masters` (l. 1677) : bloc D4 « même valeur qu'un master », portes bac+3 et bac+4 seulement ;
- `_bornes_ensemble` (l. 1500) : prix moyen par an et salaire médian avec sa promotion, hors bornage national ;
- `lire_fiche` (l. 2019) et `ESSENTIEL` (l. 56) : valeur du diplôme, prix, places par porte dans l'essentiel ;
- `comparer` (l. 2368) : prix et places par porte au lieu de « sans objet » ;
- `GRADE_PAR_LIBELLE` (l. 588) : inchangé (la liste des licences ne change pas, D4).

**C4, API du panneau.** `src/api/fiches.py` : plateforme propre à la nature `ecole` (pas « universite ») et raisons
d'absence propres (la raison `RAISON_UNIV`, l. 35, dit « propre à l'université » : faux pour une école), champs neufs
exposés au front.

**C5, harnais du test d'accès.** `src/eval/couverture/acces.py` : motif d'identifiant `univ:` (`MOTIF_ID`), cases
`doit_contenir` et `ne_doit_pas_contenir` (B512). Puis test d'accès « après » sur la base de C2, cases rouges bloquantes.

**C6, empreintes et version.** `src_v2_sha`, empreinte de la base, `docs/prod/empreintes_attendues.json`, et la version
servie (v2w ou suivante) : selon la procédure de prod en vigueur, avec Jarvis.

**Front, PR à part dans `OrientAI_Platform`**, après C4 : rubrique « Ce que vaut le diplôme », prix moyen par an, places
par porte, libellé de plateforme pour une école hors Parcoursup. Sans elle, le panneau n'affiche rien de neuf ; le
moteur, lui, sert déjà le texte au modèle.

## 2. Contrôles et leviers (bloquants à la construction ou à la suite)

| Contrôle | Où | Levier `ORIENTIA_SABOTAGE_C` (base) ou du moteur | Témoin positif d'abord |
|---|---|---|---|
| T-V3B-RECO : valeur du diplôme depuis un code RNCP de l'export daté, type visé ou grade, date de fin | C2 | `reco_sans_rncp` | une valeur posée sans code doit rougir |
| T-V3B-ECHEANCE (D2) : date en base, jamais hors de la partie « si l'élève le demande » | C2, C3 | `echeance_affichee` | la date sortie dans une autre ligne doit rougir |
| T-V3B-RATTACHE : seulement depuis la table relue ; une fiche, un diplôme | C2 | `rattache_par_lieu` | le rattachement par lieu et niveau (Orléans, Tours) doit rougir |
| T-V3B-DOUBLON : aucune fiche neuve au lieu, diplôme et porte d'une fiche enrichie ; aucune pour `hors_base` ni `meme_action` | C2 | `doublon_neuve` | une fiche neuve Ferrandi doit rougir |
| T-V3B-MOTS : jamais « reconnue par l'État », « école reconnue » dans une sortie d'outil | C3 | `mot_reconnue` | |
| T-V3B-PRIX : moyenne = total / durée, arrondi D7 ; « par an » partiel jamais annuel ; total illisible écarté | C1, C2 | `prix_incoherent_garde` | EST Troyes (B510) doit rougir |
| T-V3B-PLACES : chaque nombre cite sa ligne (annexe, page) et l'école de la ligne est celle de la fiche (table des écoles) ; jamais prêté à un lieu partenaire (D5) | C2 | `places_autre_ecole` | Sports Management School avec les places de l'EDC doit rougir |
| T-V3B-TIERS : « délivré par » seulement depuis la table relue, verdict `autre_ecole` | C2 | `tiers_par_siren` | |
| T-V3B-EMPLOI : trois parts qui font 100, jamais le taux brut seul ; aucun taux non salarié après 2022 ; salaire avec sa promotion ; portée selon B523 | C1, C2, C3 | `taux_brut_seul` | |
| T-V3B-BLOC (D4) : liste des licences et des masters identique avant et après ; bloc à part, grades seuls, master aux portes bac+3 et bac+4 ; prix ou « à lire sur la fiche » | C3 | `bloc_melange`, `bloc_sans_grade`, `bloc_master_porte` | témoins d'absence du test d'accès (maths à Clermont, maths dans le Puy-de-Dôme) |
| Témoin canonique : sans les tables de V3b, la base est celle d'avant à l'octet | C2 | construction à blanc | |
| Test d'accès après : 23 cas, cases rouges bloquantes | C5 | jointure `ecole` éteinte, bloc sans diplôme d'école | doit rougir sur la base d'avant |

## 3. Recette, après la construction

1. Test d'accès après (C5).
2. Relecture indépendante de l'affichage : un agent qui n'a pas construit lit 30 sorties tirées au hasard.
3. Revue de 20 fiches par Matteo au format message (tirage stratifié, graine écrite).
4. Banc après des 10 questions, sur go : reste 2,95 USD sur les 3,50 de D9 ; mêmes conditions que l'avant (`REGLE.md`).
5. Prod sur go de Matteo, base et moteur ensemble ; front ensuite ou avec ; QG mis à jour.

## 4. Hors de ce plan

B522 (vœux Parcoursup des écoles de cuisine jamais chargés : lot de base), B520 (visés sans code RNCP), les
recouvrements avec le lot « après prépa » de Claudette 1 (chaîne ECG vers les programmes grande école : la couche 1
fournit les fiches et les places par banque, Claudette 1 câble `suites`, arbitrage de Jarvis du 18/11).

## 5. Vraie construction, empilée sur la PR B (18/11 au soir, session-resume de Jarvis)

Une seule base : corrections de la PR B de Claudette 1 (#343, tête 46764645, non fusionnée) et couche 1 ensemble, relue,
puis mise en prod en une fois sur go de Matteo. Branche `feat/v3b-couche1-c3` = 46764645 + les 40 commits de
`feat/v3b-couche1-c2` rejoués (deux unions : `BACKLOG.md`, tuple `SABOTAGES` de `outils.py` ; `chercher_formations` sans
conflit, diff de `outils.py` identique ligne à ligne avant et après rejeu) + le commit de branchement b97a8098.

### 5.1 Branchement (b97a8098)

Appel de `EcolesV3b` après `fiches_sise.construire()` et **avant** `remplir_departements` (M20). Champs, sources, sha256
des 9 tables gelées (`controles_v3b.entrees`) et bilan au manifeste ; `controles_v3b.controler` dans les contrôles.
Deux écarts relevés au rejeu, corrigés :
- **M16 ne vit pas en fin de construction** : elle est appliquée à la création des lieux Parcoursup (`Constructeur`,
  `lieu_a_verifier`). Mes fiches neuves ne l'auraient jamais vue ; le module la leur passe (même seuil de 30 km, même
  levier `lieu_incoherent_ignore`, test à trois cas). Mes fiches enrichies sont des fiches Parcoursup : déjà couvertes.
- **T-JARGON aurait refusé la base** : la définition de `ecole_cle` disait « clé de la table relue » (mot « table »).
  Réécrite ; test sur les trois colonnes de texte des 12 champs `ecole_*`.

### 5.2 Ce que la PR B change sur les 225 fiches enrichies

Mesure du 18/11, lecture immuable : base servie (train 1, 0cf2d76283bc) contre base de contrôle de la PR B (45585a2ac032,
code b6edb4a0) ; script `effets_pr_b.py` (scratchpad de la session). Les 225 fiches sont présentes des deux côtés.
- **Raisons (M19, M2)** : 225 fiches sur 225 touchées, seulement dans `valeur.raison` et, pour M2, 187 fiches dont
  `candidats_classes` et `candidats_ont_postule` passent de « page publique non relevée » à la donnée ouverte 2025 (valeur,
  statut, source changés). « formation absente du jeu » devient « des données » (71 fiches en 2023, 55 en 2024, 32 en 2025).
  Aucun champ `ecole_*` concerné (les miens n'existent pas dans ces bases).
- **Sélectivité (M4)** : 32 fiches deviennent « formation sélective » (30 depuis vide, 2 depuis « non sélective »).
- **Lieux (M16, M20)** : aucun changement ; aucune des 225 n'est dans la liste des 24 lieux à vérifier.
- **Définitions de champ (M5, M9, M19)** : 11 champs portés par ces fiches changent de définition, dont `taux_acces` et
  les trois `cout.*`. La retouche M19 de 46764645 (raison selon le type du champ) n'est pas dans cette base de contrôle :
  son effet se verra à la construction.
- **Deux coûts sur la même fiche** : 52 fiches enrichies portent déjà un coût Onisep (`cout.*`, `couts.py`, apparié par
  intitulé) à côté du prix de la couche 1. Comparaison : 43 concordent, 6 n'ont qu'un texte ou la gratuité côté `cout`,
  3 n'ont pas de prix côté couche 1, **0 divergent**. Pas de contradiction ; doublon d'affichage possible, à regarder à la
  relecture de l'affichage.

### 5.3 Empreintes

- Catalogue d'outils servi (v2w) : **18 204 car., 2a776ce458de, inchangé** sur 46764645 et sur b97a8098 (la PR B ne
  touche pas le catalogue) ; liste et base aussi (`tests/test_ecoles_moteur.py`).
- `src_v2_sha` : 22014a4edbe7 (46764645) -> **49effc1838b1** (b97a8098), par `src/v2/ecoles.py` et les crochets
  d'`outils.py`. C6 (empreintes attendues, version servie) reste après la construction et la relecture.

### 5.4 Étapes (`docs/catalogue/v3b/construction/construire.sh <étape>`, une à la fois)

Code figé par `git archive` du SHA poussé, sorties dans `~/projets/_orientai-ref/v3b-construction-2026-11-18/` (jamais
dans le dépôt ni dans `data/processed`). Chaque étape lourde au premier plan, sous `flock -n`, garde mémoire 300 Mo et
garde disque 10 Go (`garde_mem_300.sh` de Claudette 1, copié), pic par `/usr/bin/time`.

| Étape | Ce qu'elle fait | Pic mémoire attendu | Durée attendue | Disque après |
|---|---|---|---|---|
| prep | code au SHA, bruts (liens), `data/processed` lié | - | < 10 s | ~60 Mo |
| corpus | catalogue 2026, A, B-1, B-2 ; empreintes comparées à celles de la PR B (`f799e727`, `acdf00aa`, `a942e981`) | 2,2 Go (B-2) | ~3 min | b2.json ~0,24 Go |
| reelle | étape C sans contrôles | 3,0 Go | ~5 min | + base ~0,44 Go |
| blanc | étape C, levier `construction_a_blanc`, sans contrôles ; puis b2.json supprimé | 3,0 Go | ~5 min | + 0,44 Go puis - 0,24 |
| controles | contrôles seuls, promotion, exports supprimés | 0,9 Go | ~2,5 min | ~0,9 Go au pic (exports) |
| canonique | témoin canonique blanc contre réelle, et contrôle PR B contre réelle ; blanc supprimé | < 0,5 Go (supposé, lecture en flux) | ~2 à 4 min (supposé) | ~0,45 Go |

- **Pics mesurés ailleurs, pas sur ce code** : A/B/B-2/C1/C2 relevés par Claudette 1 le 18/11 (`ctrl/apres/temps.txt` :
  B 2,20 Go, B-2 2,25 Go, C1 3,02 Go en 299 s, C2 0,89 Go en 144 s). Le surcoût de la couche 1 (tables de quelques Mo,
  154 fiches, 13 000 valeurs) est **supposé** négligeable, il sera relevé.
- **Pic disque** : ~1,3 Go au plus (b2 + base réelle + base à blanc pendant l'étape `blanc`, puis exports de `controles`).
  C: à 14 Go le 18/11 au soir : il reste au-dessus de 12,5 Go, loin du seuil de 10 Go de la garde.
- **Durée totale** : ~18 min de calcul, en six commandes.
- **Témoins attendus** : corpus identiques à ceux de la PR B (sinon arrêt, l'instrument diffère) ; 15 contrôles T-V3B
  verts avec les contrôles existants ; témoin canonique « identiques hors couche 1 » contre la base à blanc ; contre la
  base de contrôle de la PR B, seule la table `valeur` doit différer (retouche M19 de 46764645) : tout autre écart se lit
  avant d'aller plus loin. T-DERIVE : la couche 1 n'écrit aucun `fait`, la référence de 8593b354 doit tenir sans le geste
  `--ecrire-reference-derive` (s'il rougit, je m'arrête et je remonte).
- **Après** : relecture de l'affichage sur cette base (`relecture_affichage/generer.py`, graine 20261124), test d'accès
  après (C5) ; le banc reste sur go.

### 5.5 Résultat (18/11, 20h28 à 21h45)

Base candidate : `~/projets/_orientai-ref/v3b-construction-2026-11-18/out/base_etape_c.sqlite`, code 63515c2c (src/collect
et data identiques à c114bf5f, qui ajoute R1 et R2 du prix au moteur), empreinte canonique **79210ffe1ff4**, fichier
27360f1a9cf6, 441 Mo. Mesures (`out/temps.txt`, `out/garde.log`) : corpus 2 min 20 (B-2 2,25 Go, empreintes égales à la
PR B, deux fois) ; C réelle 222 s, 3,05 Go ; C à blanc 219 s, 3,03 Go ; contrôles 138 s, 0,90 Go ; témoins 513 s, 0,23 Go ;
canonique 33 s. Mémoire disponible jamais sous 715 Mo, C: jamais sous 12,1 Go.
- Deux premiers essais refusés ou arrêtés : export de code sans `docs/` (échec à 318 s) ; base refusée par 4 contrôles
  globaux (`construction/REFUS-2026-11-18.md`). Puis un défaut sans contrôle trouvé au relevé : 10 écoles non calculées
  rangées par les règles « * » (corrigé, testé).
- Témoin canonique : identiques hors couche 1 contre la base à blanc ; contre la base de contrôle de la PR B, seule
  `valeur.raison` diffère (29 876 raisons, retouche M19 de 46764645), table `valeur` identique hors raison.
- Test d'accès après sur cette base : 46 sur 54, case pour case comme la base de travail (`acces/apres_base_reelle/`).
- Ouvert : les 6 règles V3B-NSF de `regles_par_type.csv` sont en « propose » (aucun relecteur) ; tant qu'elles ne sont pas
  relues, `rangement_lu` ne montre pas le domaine de 144 écoles neuves.
