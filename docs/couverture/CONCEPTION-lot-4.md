# Couverture, lot 4 : BUT et BTS d'informatique, conception (avant tout code), 08/10/2026

Ordre 2026-10-08-0820 (Jarvis), partie B ; go de Matteo 11807 (« d'accord pour BUT et BTS, à voir comment on fait ça
bien »). **Aucun code dans cette partie.** Sources officielles : recherche de Jarvis du 08/10,
`~/projets/_orientai-ref/sources-lot4-but-bts-info-2026-10-08/RAPPORT.md` (citée « RAPPORT, § n » ; niveaux LU,
DÉDUIT, NON VÉRIFIÉ repris tels quels). Mesures de départ : `docs/couverture/lot4/mesures/etat_lot4.py`, sortie
`etat_lot4_fd46fb1a0ff4.json`, sur la base de prod `fd46fb1a0ff4` (lecture seule) ; couverture c5 rejouée sur la même
base (scripts c1/c5 du 07/10, sortie dans le scratch de la session, chiffres recopiés ici).

## 0. Mesures de départ

### 0.1 Ce que la base contient (affichage info, rangement principal, sauf le CIEL)

| Diplôme | Fiches | Dont apprentissage | Affichage | Option ou parcours dans la fiche |
|---|---:|---:|---|---|
| BTS SIO | 416 | 244 | info | non : une seule formation Parcoursup, l'option se choisit en fin de S1 (RAPPORT § 4, LU) |
| BUT Informatique | 50 | 1 | info | non ; parcours ouverts lus dans la cartographie (0.3) |
| BUT Réseaux et télécommunications | 36 | 6 | info | idem |
| BUT Science des données | 15 | 0 | info + maths | idem |
| **BTS CIEL option A (informatique et réseaux)** | 297 | 140 | **ingénieur** | oui, dans la filière |
| **BTS CIEL option B (électronique et réseaux)** | 162 | 50 | **ingénieur** | oui, dans la filière |

L'état des lieux du 07/10 comptait 615 fiches (416 BTS, 101 BUT, 83 « CIEL et autres »). Les 83 ne sont pas du CIEL :
- 39 « Certificat de spécialisation - Services numériques aux organisations » ;
- 43 « Certificat de spécialisation - Cybersécurité » ;
- 1 BTS SIO en apprentissage typé « autre ».

Les certificats de spécialisation sont des diplômes de niveau 4, pas des BTS (B2). Le CIEL, lui, est rangé dans
l'affichage ingénieur (rangements de 11302 et 11307), hors des 1 112 fiches info.

### 0.2 Couverture c5 aujourd'hui (définition du 07/10 : S suite sourcée, M métier atteint, I taux d'insertion quand un dispositif couvre le type)

| Type (info) | Fiches | Avec un métier | Avec un taux d'insertion |
|---|---:|---:|---:|
| BTS SIO | 416 | 0 | 140 (InserJeunes, voie scolaire seulement ; les 244 en apprentissage : aucun, jeu CFA absent de la base) |
| BUT | 101 | 0 | 25 (InserSup : Informatique 19, R&T 6, SD 0) |

S n'est pas exigé pour un BTS ni un BUT (définition du 07/10).

### 0.3 Parcours de BUT ouverts, lus dans la cartographie Parcoursup 2025

Source déjà verrouillée dans le dépôt : `cartographie_parcoursup_2025`, champ `fl`. Chaque élément de `fl` est
rapproché des libellés Onisep des FOR de parcours, jamais d'une liste tapée.

| Spécialité | 0 parcours lu | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Informatique (50) | 2 | 19 | 19 | 10 | 0 |
| Réseaux et télécommunications (36) | 2 | 10 | 21 | 3 | 0 |
| Science des données (15) | 4 | 2 | 9 | - | - |

- **Aucun IUT n'ouvre les 4 parcours d'Informatique** : afficher les 4 du programme national serait faux pour chaque
  fiche (RAPPORT, point 11).
- 8 fiches ont une ligne de cartographie qui ne liste que la spécialité.
- 4 fiches R&T écrivent « Pilotage de Projets Réseaux », là où l'Onisep écrit « pilotage de projets de réseaux » (même
  écart que RAPPORT § 3) : une variante à relire, pas une correspondance approchée.

### 0.4 Métiers que l'Onisep relie aux FOR d'option et de parcours

Règle déjà en place : formations minimales requises des fiches métiers (`onisep_formation_min_requise`, brut du
15/09/2026). Elle donne 15 FOR et 25 métiers distincts : 13 déjà lisibles dans la base, 1 nœud présent mais non lisible
(MET.554, lien retiré en 11546 depuis la licence Informatique), 11 à créer (section 5).

Pour mémoire, le RAPPORT (§ 6) lit un autre jeu, Idéo-Fiches formations (`metiers_formation`, de la FOR vers les
métiers). Comparaison faite le 08/10 entre son tableau et notre mesure, FOR par FOR : **mêmes ensembles de métiers pour
les 15 FOR**, à l'ordre près. Le lot n'utilise que notre source verrouillée (fiches métiers).

## 1. Rattacher un métier à une fiche sans parcours

### 1.1 Proposition : le mécanisme du lot 2, avec un niveau de plus pour l'option ou le parcours

1. **Fiche vers diplôme national.** Lien `releve_de`, par une table `correspondance_for_lot4.csv`, extraite par script
   comme `correspondance_for_sante.csv` :
   - clé : la filière Parcoursup exacte et le type de la fiche ;
   - nœuds : `dn:bts:SERVICES INFORMATIQUES AUX ORGANISATIONS`, `dn:but:INFORMATIQUE`, `dn:but:RESEAUX ET
     TELECOMMUNICATIONS`, `dn:but:SCIENCE DES DONNEES`, et, si le CIEL entre (question Q1), un nœud par option.
2. **Diplôme vers option ou parcours.** Un nœud par option ou parcours, portant **sa** FOR Onisep exacte (libellé
   mesuré, 0.4), relié au diplôme par une nature neuve (`comporte_parcours`). Source : le programme national ou
   l'arrêté de création (RAPPORT § 1 à 5), extrait verbatim archivé dans `data/reference/metiers/sources/`.
3. **Fiche vers les parcours qu'elle ouvre.** Lien `ouvre_parcours`, lu dans `fl` de la cartographie (0.3), preuve =
   l'élément de `fl` tel qu'écrit. Pour le BTS SIO : les deux options (voir 2). Pour le CIEL : l'option de la filière.
4. **Option ou parcours vers métier.** `accessible_avec` par la règle existante (FOR exacte dans les formations
   minimales requises), statut `propose`, relu par Matteo lien par lien comme pour les masters ; les rejets passent par
   `liens_metiers_decides.csv` (mécanisme de 11546).

La règle de rattachement est la même qu'aux lots 1 à 3 : une FOR exacte, aucune ressemblance de nom (T-METIER-EXACT).
Ce qui change, c'est que le métier est porté par l'option ou le parcours, pas par la fiche.

### 1 ter. Second rangement principal du CIEL A : une extension du sens de « principal » (08/10)

Décision de Matteo (11815, périmètre confirmé 11817), mécanisme R1 arbitré par Jarvis le 08/10.

- **Jusqu'ici**, « principal » voulait dire « la spécialité, la mention ou le diplôme de la fiche ». Une fiche en avait
  un seul, deux pour un double diplôme (contrôle T-PRINCIPAL).
- **Avec ce lot**, une fiche peut recevoir un second principal par sa filière Parcoursup exacte, lu dans
  `data/reference/domaines/principal_supplementaire.csv`. Une seule ligne y figure : BTS CIEL option A, secteur SISE 14
  Informatique, en plus du groupe NSF 201 affiché ingénieur.
- **Motif** : le filtre « domaines » de la recherche et la couverture c5 ne lisent que le principal. Le CIEL A était
  déjà rangé info, mais en secondaire, donc invisible à un élève qui filtre « informatique ».
- **Les deux autres voies ont été écartées** :
  - faire lire aussi le secondaire au filtre aurait changé toutes les recherches filtrées ;
  - afficher le groupe NSF 201 en info aurait emporté les 162 CIEL B et 4 titres professionnels (mesure du 08/10 :
    463 fiches ont ce groupe pour principal).
- **Bornes** :
  - attribut `principal_supplementaire` sur la fiche, jamais avec un double diplôme (T-PRINCIPAL étendu) ;
  - contrôle T-PRINCIPAL-SUPPLEMENTAIRE, qui rougit si une fiche hors de la table reçoit ce second principal (levier
    `rangement_supplementaire_hors_perimetre`, vu rougir) ;
  - ordre 1 = ingénieur, inchangé.
- **Mesure du 08/10** : 297 fiches touchées. Elles passent de « secondaire info » à « principal ordre 2 info ». Aucune
  ligne de `rangement_lu` hors CIEL A ne change.
- **Front** : la fonction `rangement()` du panneau, appelée sur les blocs réels, rend deux badges (« Sciences de
  l'ingénieur », « Informatique ») au lieu d'un badge et d'« Avec aussi : Informatique ». Une formation CIEL A
  enregistrée entre dans les deux couloirs de la frise « Mes possibilités ». Les poursuites ne changent pas, puisqu'un
  BTS ne mène à aucun master dans `poursuites.ts`.

### 1.2 Qualité des liens Onisep : les relire contre le programme national et le RNCP, pas les importer tels quels

La lecture des programmes nationaux et du RNCP (RAPPORT § 1 à 6, LU) fait ressortir des liens Onisep sans appui dans
ces textes. Ils sont marqués « à regarder » dans la liste de relecture (section 5) ; aucun n'est retiré sans Matteo :
- horairiste (SIO A et B) ;
- traffic manager (BUT Info A, C, D) ;
- animateur/trice 2D et 3D (BUT Info A) ;
- nettoyeur/euse Web (SIO B, BUT Info C, CIEL A) ;
- analyste SOC (BUT Info A, C, D) ;
- domoticien/ne (CIEL A et B).

### 1.3 Les emplois du RNCP : pas dans notre source aujourd'hui (question Q2)

Notre export RNCP verrouillé (`rncp_export_2026_10`, CSV du 04/10) n'a **pas** de colonne « types d'emplois
accessibles » : le fichier Standard porte 16 colonnes, et cette rubrique n'y est pas (mesuré le 08/10). L'Idéo-Actions
ne relie d'ailleurs aucune des 15 FOR à un numéro RNCP (`Sources.rncp`, 0 sur 15). Montrer les emplois RNCP voudrait
donc dire verrouiller une source de plus (l'export XML que lit le RAPPORT § 6). Ils seraient montrés comme un texte cité
sur le nœud de parcours (« emplois cités par la fiche RNCP »), jamais comme des nœuds métier : un nom d'emploi RNCP n'a
ni fiche Onisep ni niveau d'accès, et le relier à une fiche par son nom serait une ressemblance.

## 2. Ce qu'on montre quand le parcours n'est pas connu

- **BTS SIO (416 fiches)** : la fiche ne dit jamais l'option. L'outil montre les deux options, chacune avec ses
  métiers, sous la phrase sourcée du référentiel (p. 89, RAPPORT § 4, LU) : « ... le choix de l'option qui débute au
  deuxième semestre ». Jamais un métier présenté comme celui de la fiche sans son option.
- **BUT avec des parcours lus (93 fiches)** : seulement les parcours ouverts par cette formation, avec la source
  (cartographie Parcoursup 2025). Un parcours que l'IUT n'ouvre pas n'est jamais montré comme accessible.
- **BUT sans parcours lu (8 fiches)** : les parcours du programme national, sous « parcours du diplôme ; ceux que
  cette formation ouvre ne sont pas connus de ma base ». Les métiers restent rangés par parcours.
- **CIEL (si Q1 oui)** : l'option est dans la filière, la fiche n'atteint que les métiers de son option.
- **Moment du choix du parcours de BUT** : non dit. Le « S3 » est DÉDUIT dans le RAPPORT (§ 1, annexe 1 de 2022 ; la
  version 2023 n'est pas lue), donc pas affirmé.

## 3. Insertion (I) : ce qui s'affiche honnêtement

| Type | Dispositif | Grain (RAPPORT § 7, LU) | Dans le lot 4 |
|---|---|---|---|
| BUT | InserSup | université x spécialité, **sans parcours**, promo 2024 seule | aucune régression (25 fiches) ; le taux reste celui de la spécialité, jamais attribué à un parcours |
| BTS SIO, voie scolaire | InserJeunes | établissement x **option** | aucune régression (140) ; la fiche n'ayant pas d'option, les deux lignes du même UAI restent dites par option |
| BTS SIO, apprentissage | InserJeunes CFA | idem | **lot 5** (jeu absent de la base, 244 fiches) |
| BTS CIEL | InserJeunes | 1re session 2025 : 17 + 3 lignes, aucun taux | « non applicable : première session en 2025, aucun taux publié », avec ce motif ; le BTS SN prédécesseur relève du lot 5 (Q5) |

## 4. Critères de réussite, écrits avant le code

Complétés le 08/10 après les arbitrages de la section 6 (Matteo 11815, Jarvis 11816) : le CIEL entre dans le lot.

1. **M, état relu** (liens `propose` validés par Matteo, rejets compris) : 416 BTS SIO sur 416, 101 BUT sur 101 et
   **459 BTS CIEL sur 459** (297 option A, 162 option B) ont au moins un métier, par une option ou un parcours **qu'ils
   ouvrent**, ou par les parcours du diplôme pour les 8 BUT sans parcours lu. Comptes rejoués par c5 sur la base
   relue, simulée puis réelle ; le CIEL A compté dans l'affichage info une fois son rangement posé (1 bis).
1 bis. **Rangement du CIEL A (297 fiches)** : rangé aussi en info, rangement ingénieur gardé ; CIEL B (162) inchangé.
   Le mécanisme est à arbitrer avant le code (rangement principal unique, contrôle T-PRINCIPAL : question posée à
   Jarvis le 08/10). Quel qu'il soit, **aucune fiche hors CIEL A ne change de rangement** (comparaison de
   `rangement_lu` avant et après, à l'octet hors CIEL A).
2. **I** : aucune régression (BTS 140, BUT 25) ; aucun taux attribué à un parcours ou à une option qu'il ne mesure pas.
3. **Non-régression** :
   - c5 maths, lots 1-2 et B15 identiques ;
   - **rendus info hors CIEL inchangés à l'octet** malgré l'arrivée du CIEL A en info : sorties des outils de recherche
     filtrées « informatique » (listes, comptes), `metiers`, `suites`, route des domaines, sur une liste de questions
     fixée avant le code ; seules les lignes CIEL A peuvent apparaître, et elles sont comptées ;
   - rendus de l'outil `metiers` identiques à l'octet sur une liste fixée avant le code (licences et masters maths et
     info, santé, B15), avant contre après ;
   - suite complète réseau coupé verte, hors empreintes relevées au moment de la PR.
4. **Témoins** :
   - positif : psup:3053 (IUT de La Rochelle) n'atteint que les parcours A et C (« Réalisation d'applications » et
     « Administration, gestion et exploitation des données », lus dans `fl`) ;
   - négatif : psup:3053 n'atteint pas les métiers propres aux parcours B et D ;
   - positif : une fiche SIO montre les deux options et la phrase du choix ;
   - négatif : une fiche CIEL A n'atteint aucun métier propre à l'option B ;
   - négatif : une fiche CS « Services numériques aux organisations » n'est pas rattachée au BTS SIO (B2) ;
   - positif : psup:35520 (BUT sans parcours lu) dit que les parcours ouverts ne sont pas connus.
5. **Falsification** : un contrôle par garantie, chacun avec son levier vu rougir sur sa seule cible : un parcours
   relié à une fiche dont `fl` ne le porte pas ; une option relevée sur une fiche d'une autre option ; un taux attaché à
   un parcours.
6. **Rebanc unique A + B, sur go de Matteo** : environ 12 questions (SIO, BUT avec et sans parcours lu, CIEL si Q1,
   plus les questions B15), 3 passes. Budget estimé à environ 1 USD : le rebanc v0.6 complet a coûté environ 0,9 USD
   (REPRISE, 07/10), les 4 témoins prod 0,2223 USD. À confirmer par le lanceur avant de lancer.

## 5. Métiers du lot, prêts pour la relecture de Matteo

Source de chaque lien : la fiche métier Onisep (brut Idéo-Fiches métiers du 15/09/2026), formations minimales requises,
FOR citée. « Appui PN/RNCP » : le métier, ou un emploi de même nature, est cité par le programme national ou la fiche
RNCP de cette option ou de ce parcours (RAPPORT § 1 à 5). « Non » ne veut pas dire faux, seulement « à regarder ».

### 5.1 À créer (11 nœuds métier)

| Métier (Onisep) | Niveau d'accès | Cité par | Appui PN/RNCP |
|---|---|---|---|
| MET.799 hotliner/euse (téléassistant/e en informatique) | bac + 2 | SIO A, SIO B, Info D, R&T cyber, R&T pilotage, CIEL A | oui pour SIO A (« support systèmes et réseaux ») ; à regarder ailleurs |
| MET.789 intégrateur/trice web | bac + 2 | SIO B, Info A, B, D | oui (SIO B « développeur Web » ; Info A « développement web ») |
| MET.133 hacker/euse (pirate informatique) éthique | bac + 3 | Info B, R&T cyber | oui pour R&T cyber (« auditeur de sécurité technique ») |
| MET.520 nettoyeur/euse Web | bac + 2 | SIO B, Info C, CIEL A | **non** |
| MET.489 traffic manager | bac + 2 | Info A, C, D | **non** |
| MET.795 domoticien/ne | bac + 2 | CIEL A, B | **non** |
| MET.198 technicien/ne intégrateur/trice électronique | bac + 2 | CIEL B | oui (« câblage et intégration d'équipements électroniques ») |
| MET.574 technicien/ne d'essais | bac + 2 | CIEL B | oui (« chargé(e) des tests et contrôle ») |
| MET.543 responsable du service après-vente | bac | CIEL B | à regarder (« installation, maintenance et assistance technique ») |
| MET.7994 technicien/ne de maintenance en infrastructure aéroportuaire | bac | CIEL B | **non** |
| MET.404 électronicien/ne automobile | CAP | CIEL B | **non** |

Les 6 liens CIEL B n'entrent que si Q1 est oui.

### 5.2 Déjà dans la base (14)

- **Lisibles (13)** :
  - MET.665 administrateur/trice de réseaux ;
  - MET.12 développeur/euse informatique ;
  - MET.470 technicien/ne télécoms et réseaux ;
  - MET.84 testeur/euse en informatique ;
  - MET.57 informaticien/ne industriel/le ;
  - MET.8262 analyste SOC (**non** pour Info A, C, D) ;
  - MET.14 administrateur/trice de base de données ;
  - MET.7930 data analyst ;
  - MET.613 data manager ;
  - MET.461 statisticien/ne (seul métier de SD VCOD) ;
  - MET.422 webmestre ;
  - MET.778 animateur/trice 2D et 3D (**non** pour Info A) ;
  - MET.8096 horairiste (**non** pour SIO A et B).
- **Nœud présent, non lisible (1)** : MET.554 technicien/ne de maintenance en informatique, accès « bac ou
  équivalent ». Son lien depuis la licence Informatique a été retiré en 11546 ; pour un BTS ou un BUT, c'est un autre
  lien, à relire pour lui-même.

Détail FOR par FOR : `etat_lot4_fd46fb1a0ff4.json`, clé `metiers_par_for`.

## 6. Questions à trancher avant le code

**Tranché le 08/10 (Matteo 11815, Jarvis 11816) :**
- Q1 : le CIEL entre dans le lot. Option A rangée AUSSI en info, rangement ingénieur gardé ; option B : métiers
  seulement, rangement inchangé. Mécanisme du second rangement à arbitrer (critère 1 bis).
- Q2 : emplois RNCP pas en base, utilisés seulement pour la relecture.
- Q3 : relecture lien par lien ; liste complète (extrait Onisep, programme national ou RNCP) vérifiée d'abord par
  Jarvis.
- Q4 : certificats de spécialisation au BACKLOG, item ouvert « à ne pas oublier » (B16).
- Q5 : BTS SN pour l'insertion du CIEL, au lot 5 (B17).

Questions telles que posées :

- **Q1, CIEL** : il est rangé dans l'affichage ingénieur (459 fiches). Lot 4 :
  - (a) métiers seulement, rangement inchangé ;
  - (b) option A rangée aussi info ;
  - (c) hors lot.
  Ma proposition : (a). Le rangement est une décision de Matteo (11302, 11307), ce lot ne le change pas.
- **Q2, emplois RNCP** : verrouiller l'export XML pour montrer les emplois comme texte cité (1.3), oui ou non. Ma
  proposition : non dans ce lot ; ils servent à la relecture (section 5) sans entrer dans la base.
- **Q3, liens Onisep sans appui PN/RNCP** (1.2) : la relecture de Matteo tranche lien par lien.
- **Q4, certificats de spécialisation** (82 fiches, niveau 4) : hors lot 4, à noter au lot 8.
- **Q5, BTS SN** comme prédécesseur du CIEL pour l'insertion : lot 5.

## 7. Points restants du RAPPORT : aucun ne bloque cette conception

- **1, choix au S3** : non bloquant, le moment du choix n'est pas affirmé (2).
- **4, option CIEL à l'entrée** : non bloquant, l'option est dans la fiche.
- **5, fiches web Onisep** : non bloquant, on lit l'export.
- **6, 7, 8** (InserJeunes national, MEFSTAT, IUT vers université) : lot 5.
- **9, 49 BUT Informatique contre 116 dans la cartographie 2026** : non bloquant pour la conception. Il touche le
  dénominateur : la base suit Parcoursup 2025 (50 fiches) ; à expliquer avant d'annoncer une couverture « 100 % ».
- **10, ROME du CIEL** : non bloquant, le ROME n'est pas un pont ici.
- **11, parcours ouverts** : traité (0.3, 2).
- **2, 3** : à surveiller.

À archiver avant le code : les extraits verbatim des pages citées (référentiel SIO p. 89, programmes nationaux,
arrêté CIEL), dans `data/reference/metiers/sources/`, comme les pages de devenirenseignant pour B15.

## 8. Construit et mesuré (08/10, branche `feat/b15-capes-nsi-lot4`)

Base relue réelle : canonique `f33ec6d7e1e8`, fichier `0174aadc8313` (copie dans
`~/projets/_orientai-ref/couverture-lot4/bases/`, installée dans `data/processed/` du worktree). Table relue en 11824,
liens en 11821. Mesures rejouables : `docs/couverture/lot4/mesures/` (état, rendus, comparaison, simulation, sonde du
front).

| Critère (section 4) | Mesure | Verdict |
|---|---|---|
| 1, M état relu | SIO 417 sur 417 (416 + 1 typé autre), BUT 101 sur 101, CIEL 459 sur 459 (297 + 162) ; c5 : info bts et but, manque métier 0 | tenu |
| 1 bis, rangement CIEL A | 297 fiches, principal ingénieur puis info ; 0 ligne de `rangement_lu` changée hors CIEL A | tenu |
| 2, I | BTS 140 et BUT 25, inchangés ; aucun fait (donc aucun taux) porté par une option ou un parcours (garantie structurelle, vérifiée par lecture de la base) | tenu |
| 3, non-régression | **c5 maths : ÉCART au critère** (« identiques » non tenu à la lettre) : 345 -> 360 fiches avec un métier, +15, toutes des BUT Science des données, rangés à la fois info et maths (rangement de 11302) ; leurs métiers viennent du lot, l'effet est voulu mais le critère écrit ne le prévoyait pas. Santé identique ; info : seules changent les fiches du lot. Outil `metiers`, 23 questions : les 13 hors lot identiques à l'octet, la fiche CS SNO aussi. Recherche : « info » 793 -> 1090 (+297 CIEL A, nouveaux identifiants tous CIEL A), « maths » et « ingénieur » identiques. Route `domaines` : 297 blocs changés, tous CIEL A | tenu, sauf l'écart c5 maths (+15 BUT SD), écrit comme tel |
| 4, témoins | psup:3053 : parcours A et C seulement ; psup:35520 : « parcours non publiés » puis les 4 parcours ; SIO : les deux options ; CIEL A : aucun métier de l'option B ; CS SNO : non rattaché ; VCOD : ajouts sous leur propre tête | tenus (tests/test_couverture_lot4.py) |
| 5, falsification | T-LOT4-RELEVE (2 leviers : autre option, parcours non ouvert), T-PRINCIPAL-SUPPLEMENTAIRE, chacun vu rougir ; témoins du rendu rejoués sous levier | tenu |

**Nœuds métier non atteignables** (lien construit et rejeté, comme MET.554 en 11546) : MET.404, MET.489, MET.520,
MET.543, MET.7994.

**Défaut trouvé et corrigé pendant le lot** : le contrôle C5 ne voyait plus un « BUT Science des données » nommé
dans une réponse. La forme « BUT SCIENCE DES DONNEES » du lexique masquait la mention (test G3 cas 2 rouge). Le lexique
et les couples rendus passent par la même fonction, `mention_normee`, qui retire le mot du niveau pour les BUT et les
BTS à option, et seulement pour eux : la santé ne change pas. Deux témoins couvrent les deux sens : une phrase juste
n'est pas relevée sur la base relue, et elle l'est sur la base non relue.

**Rebanc unique A + B, sur go de Matteo** : 12 questions (SIO, BUT avec et sans parcours lu, CIEL A et B, VCOD, plus
les questions B15), 3 passes, 36 tours. Coût mesuré par tour : 0,025 USD au rebanc v0.6, 0,044 en prod, 0,056 aux
témoins du 07/10. Estimation : entre 0,9 et 2,0 USD ; plafond proposé 2,00 USD.
