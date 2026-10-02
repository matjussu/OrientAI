# Contrat de données débouchés

**Version 0.1, proposition du 02/10/2026, à valider par Matteo avant tout code.** Ordre 2026-10-02-1845 (Jarvis),
plan de Matteo 11245 (go 11246). Écrit par Claudette avec Jarvis ; plan court validé par Jarvis le 02/10 avec 6 ajouts
(ambiguïté de l'UAI, nomenclatures nommées, cycle de vie, confrontation au réel, recommandations, horizons).

Ce contrat dit **comment** la base C portera les débouchés : quels objets, quelles règles, quelles preuves. Il ne
contient aucune donnée de débouché et ne décide pas de l'affichage final (section 15). Il s'appuie sur
`docs/debouches/ETAT-BASE-2026-10-02.md` (l'état de départ) et sur les trois recherches de sources de Jarvis
(`~/projets/_orientai-ref/debouches/`, hors dépôt).

**Mesures** : `docs/debouches/mesures/contrat.py` (rejouable, lecture seule, 0 appel) écrit
`docs/debouches/mesures/contrat.json`, cité entre crochets, ex. [C2]. Les chiffres de l'état de départ viennent de
`etat_base.json`, cité [E-M1] etc. Une affirmation sans mesure est écrite « supposé ».

## 0. Définitions

- **Formation** : une fiche de la base C (`formation`, 3 945 aujourd'hui). C'est le **référentiel maître** : toute
  donnée externe se rattache à une formation ou à un noeud relié à des formations, jamais l'inverse.
- **Type de formation** : la typologie de la base (`formation.type` : bts, but, licence, las, pass, cpge, cupge,
  ecole_ingenieur, ifsi, diplome_sante, master, titre_pro, autre), plus l'espace (`psup`, `psup_app`, `mm`).
- **Noeud** : une entité du graphe (formation, établissement, diplôme national, groupe, cible de débouché...).
- **Fait** : une valeur qualifiée (valeur, unité, indicateur, horizon, population, millésime, méthode, source) qui
  **appartient à un noeud** : sa **portée**.
- **Lien** : une relation entre deux noeuds (« relève de », « mène à »), avec un **statut** et la **règle** qui l'a
  créé.
- **Famille** : `poursuite` (poursuite d'études, avec destination quand elle existe) ou `insertion` (emploi, salaire,
  contrat). Plus `reussite` (passage, diplôme), rangée avec la poursuite pour l'élève mais distincte dans la base.
- **Niveau de source** : `etat`, `organisme`, `etablissement`. Libellés élève en section 9.

## 1. Principes, formulés comme règles testables

Chaque règle a un test qui échoue quand on la viole (section 7). « Rejeté par construction » veut dire que la
construction de la base s'arrête, pas qu'un filtre cache la donnée à la lecture.

| N° | Règle (Matteo 11234, 11236, 11242, 11244, 11246) | Test qui la garde |
|---|---|---|
| P1 | **Types séparés.** Un fait ne peut atteindre qu'une formation d'un type que sa ligne de la matrice autorise (section 6). | T-MATRICE : construction en échec sur toute paire hors matrice ; sabotage S1 |
| P2 | **Propre sur la fiche, général sur un noeud.** Un fait appartient au noeud dont la source mesure le grain réel ; il n'est jamais recopié sur chaque formation. | T-PORTEE : la portée d'un fait est le noeud du grain déclaré par sa source ; un fait de portée nationale relié comme « formation » échoue (S2) |
| P3 | **Jamais de chiffre inventé.** Toute valeur vient d'une ligne de source identifiée (fichier, sha, ligne) ou d'un relevé avec URL et extrait cité. Aucun calcul n'est montré comme une donnée publiée, sauf déclaré comme dérivé avec sa formule. | T-ORIGINE : tout fait a `source_id` et `origine` (ligne ou relevé) ; un dérivé sans formule échoue |
| P4 | **Trois niveaux affichés, jamais mélangés.** Une valeur montrée porte un seul niveau ; deux niveaux ne se combinent pas dans un même chiffre. | T-NIVEAU : un fait dérivé de deux sources de niveaux différents échoue |
| P5 | **Seuls les liens sûrs atteignent l'élève.** Statuts `exact_code` et `valide` seulement. | T-STATUT : la vue de lecture (section 9) ne rend aucun fait relié par un lien `propose` ou `rejete` (S5) |
| P6 | **L'IA lit, elle ne décide pas des liens.** Un lien `valide` porte un relecteur humain nommé et une date. | T-RELECTEUR : `valide` sans relecteur échoue |
| P7 | **Comparaison sur nomenclatures fermées, jamais sur texte libre.** Une règle de rattachement compare des codes ou des libellés appartenant à une liste officielle ; un libellé libre ne crée qu'un lien `propose`. | T-REGLE : toute règle `exact_code` déclare sa nomenclature ; revue de code |
| P8 | **Couches.** Brut jamais modifié (sha au manifeste), normalisé, rattaché ; tout rejouable depuis les bruts et les fichiers de validation du dépôt. | T-REJEU : deux constructions sur les mêmes entrées donnent la même empreinte canonique |
| P9 | **Contrôles qualité bloquants.** Un chiffre qui dérive sans changement de source déclaré bloque la mise en ligne. | T-DERIVE (section 7.4) ; sabotage S7 |
| P10 | **Le millésime, l'horizon et la population voyagent avec la valeur.** Aucun fait sans millésime ; un taux sans population ni dénominateur déclaré (même « inconnu ») échoue. | T-QUALIFICATIFS |

## 2. Modèle : un graphe DANS la base C

### 2.1 Pourquoi dans la base C

Une seule base, un seul manifeste, une seule empreinte épinglée par le canary (`docs/prod/empreintes_attendues.json`
porte `base_sha_fichier` et `base_empreinte`) et par le code (`src/api/v2.py`, `ATTENDU["base_sha256"]`, l.49). Le
cerveau ouvre déjà la base en lecture seule sur disque (`src/base_c/outils.py`, `Base.ouvrir`, `mode=ro`) : de
nouvelles tables ne changent ni le déploiement ni le mode d'accès.

### 2.2 Tables neuves (description, aucun code)

On étend, rien n'est remplacé. `valeur`, `insertion_ligne` et `champ` restent ce que lit le cerveau jusqu'à la
migration (section 13).

| Table | Rôle | Colonnes principales |
|---|---|---|
| `noeud` | toute entité du graphe | `noeud_id`, `type_noeud` (liste fermée, 2.3), `libelle`, `type_formation` (pour les noeuds qui en ont un), `formation_id` (si le noeud est une fiche), `cree_par_regle` |
| `identifiant` | identifiants croisés d'un noeud | `noeud_id`, `systeme` (uai, paysage, cod_aff_form, ifc, inm, sise_diplome, mefstat11, rncp, onisep_for...), `valeur`, `source_id` |
| `indicateur` | référentiel fermé des indicateurs | `indicateur`, `famille`, `unite`, `definition`, `ne_dit_pas`, `types_autorises` (renvoi à la matrice) |
| `fait` | une valeur qualifiée | voir 2.4 |
| `lien` | relation entre deux noeuds | `de`, `vers`, `nature` (2.5), `statut`, `regle_id`, `regle_version`, `relu_par`, `relu_le`, `preuve`, `motif` |
| `compatibilite` | la matrice de la section 6 | `indicateur`, `type_formation`, `espace`, `autorise` (1 seulement : ce qui n'y est pas est interdit) |
| `source` (existante, étendue) | une colonne de plus | `niveau` (`etat`, `organisme`, `etablissement`) |

### 2.3 Types de noeuds (liste fermée)

| `type_noeud` | Exemple | Identifiants attendus |
|---|---|---|
| `formation` | psup:31237 (CY Tech Pau, ingénieur bac+5) | `cod_aff_form` ou `ifc`, `uai` |
| `etablissement` | Université de Lille | `uai`, `paysage` |
| `diplome_etablissement` | « Licence Informatique » à l'Université de Lille (grain InserSup) | `sise_diplome` + `paysage` ; ou `mefstat11` + `uai` (InserJeunes) |
| `diplome_national` | BTS SIO, mention de master Informatique | `sise_diplome`, `mefstat11`, mention officielle |
| `filiere` | « BTS, toutes spécialités », « PASS » (grain national) | libellé de la nomenclature |
| `groupe` | « CPGE scientifiques du décile D10 de sélectivité » (SIES NI 25.11) | règle d'appartenance écrite |
| `cible` | école (`cible_ecole`), mention de master (`cible_mention_master`), spécialisation santé (`cible_specialisation` : IADE, IBODE...), métier (`cible_metier`, code ROME) | code de la nomenclature de la cible |
| `national` | le noeud « France » des faits nationaux tous types | aucun |

### 2.4 Un fait, ses qualificatifs (modèle Wikidata, version légère)

`fait_id`, `portee` (un `noeud_id`), `indicateur`, `famille`, `valeur_num` ou `valeur_texte`, `unite`, `horizon_mois`
(6, 12, 18, 24, 30, ou nul), `population` (ex. « sortants diplômés, moins de 30 ans, hors poursuivants » ;
« effectif de la classe, 3/2 seulement »), `denominateur_type` (`effectif_classe`, `candidats`, `repondants`,
`sortants`, `inscrits`, `inconnu`), `effectif` (n au dénominateur, nul si non publié), `millesime` (promotion,
cohorte, session, telle que la source l'écrit), `methode_code` (liste fermée) et `methode_texte`, `source_id`,
`cible` (un `noeud_id` de type `cible`, pour un fait de destination ; nul sinon), `origine` (fichier + ligne, ou
relevé + URL + extrait), `date_releve`, `derive_de` et `formule` (si dérivé, P3),
`courant` (1 pour le millésime le plus récent du triplet portée-indicateur-horizon, section 8).

Le niveau n'est pas recopié dans le fait : il vient de `source.niveau` (un seul endroit, P4).

### 2.5 Liens

| `nature` | De vers | Sens pour l'élève |
|---|---|---|
| `releve_de` | formation vers `diplome_etablissement`, `etablissement`, `filiere`, `groupe` | « ce chiffre décrit le diplôme dont relève ta formation » |
| `mene_a_observe` | formation, groupe ou filière vers `cible` | une destination mesurée ; le chiffre est un fait de portée `de` et de cible `vers` (2.4), le lien dit seulement que la destination existe et par quelle règle elle a été reconnue |
| `mene_a_reglementaire` | filière ou diplôme national vers `cible` | une suite possible d'après un texte (arrêté, article), sans chiffre ; le fait est un `valeur_texte` citant la référence |
| `compatible_reglementaire` | mention de licence vers mention de master | compatibilité réglementaire de 2017 (`fr_esr_mentions_de_licence_vers_master`), pas un flux observé |

Une formation hérite des faits des noeuds auxquels elle est reliée par `releve_de`, **dans l'ordre de précision**
(section 9.1). Le fait n'est jamais recopié (P2).

### 2.6 Ce que deviennent `portee` et `rattachement` existants

Mesure [C10] : `champ.portee` vaut formation (67 champs),
université (23), nationale (12) ; `valeur.rattachement` porte 11 règles (`voie_nationale` 8 800 valeurs,
`constante_type_statut` 5 650, `universite_de_la_fiche` 4 205, `meme_diplome_meme_uai_ou_meme_commune` 2 939,
`onisep_uai_intitule` 2 185, `regle_legale_apprentissage` 1 578, `concept_national` 800, `uai_specialite` 552,
`paysage_etablissement` 448, `onisep_uai` 87, `onisep_uai_famille` 3 ; 185 894 valeurs sans rattachement).

- `portee = formation` devient un fait dont la portée est le noeud `formation` ;
- `portee = universite` devient un noeud `etablissement` relié par `releve_de` (règle `universite_de_la_fiche`) ;
- `portee = nationale` devient le noeud `national` ou un noeud `filiere` quand la valeur est propre à une filière
  (les taux MMOPK de PASS et LAS : `filiere` PASS, `filiere` LAS) ;
- chaque valeur de `rattachement` devient un `regle_id` de la table `lien`.

Cette correspondance n'est pas appliquée par ce contrat : elle l'est à l'étape 3, sous la preuve de la section 13.

## 3. Identifiants croisés

### 3.1 Ce qui existe, où (mesuré dans le dépôt)

| Identifiant | Base C | Parcoursup open data 2025 | Cartographie Parcoursup 2025 | MonMaster 2025 | InserSup brut | InserJeunes lycée | Onisep Idéo-Actions |
|---|---|---|---|---|---|---|---|
| UAI | **3 945 / 3 945** [C1] | `cod_uai` | `etab_uai` | `eta_uai` 8 167 / 8 167 | `etablissement`, `uai_fresq` | `uai` | « ENS code UAI » |
| Paysage | absent | colonnes présentes, **0 / 2 939 remplies** [C1] | `etablissement_id_paysage` : 1 470 / 2 939 psup, 49 / 526 apprentissage [C1] | `id_paysage` 8 167 / 8 167 | `id_paysage`, `id_paysage_actuel` | absent | absent |
| Code formation Parcoursup | `identifiant_source` | `cod_aff_form` | `gta` / lien de fiche | - | - | - | - |
| Code de diplôme | absent | absent | `code_formation` (nature non établie) | `inm` (mention), `inmp` (parcours), `ifc` | `diplome` (7 chiffres, code SISE **supposé**) | `code_formation_mefstat11` | URL RNCP |
| Mention ou spécialité (libellé) | `filiere`, `specialite` | `fil_lib_voe_acc` | `nm`, `fl` | `mention`, `parcours` | `libelle_diplome` | `libelle_formation` | « FOR libellé » |

### 3.2 Colonne vertébrale : l'UAI ; Paysage en second

- L'UAI est la seule clé présente sur toutes les formations (3 945 / 3 945) et dans toutes les sources publiques de
  débouchés par formation que porte le dépôt (InserSup, InserJeunes, MonMaster) [C1] ; la CTI n'affiche pas d'UAI
  (Jarvis, 3.1). Paysage manque pour tous les IFSI (0 / 344), 352 CPGE sur 485, 456 BTS scolaires sur 552 et
  402 BTS en apprentissage sur 433 [C1.cartographie_par_type].
- **Mais l'UAI de la fiche n'est pas toujours celui de la source** [C3] : 0 BUT sur 124 ont leur UAI dans InserSup
  (l'IUT a son UAI, InserSup publie l'université), 204 licences sur 284, 24 écoles d'ingénieurs sur 40 ; à l'inverse
  480 masters sur 480 et 520 BTS sur 552 (InserJeunes). Pour les BUT, Paysage retrouve les 124 [C1]. D'où la règle :
  **le blocage se fait sur l'UAI pour InserJeunes et MonMaster, sur Paysage pour InserSup**, la correspondance de la
  fiche à son Paysage (par la cartographie Parcoursup) étant elle-même un lien tracé.

### 3.3 Ambiguïté de l'UAI comme clé [C2, C4]

Deux sens à ne pas confondre :
- **plusieurs fiches pour une ligne de source** (une ligne InserSup « licence Informatique » pour 5 portails d'une
  même université) : cardinalité légitime, le fait est porté par le noeud `diplome_etablissement` et chaque fiche y
  est reliée ;
- **plusieurs lignes de source candidates pour une fiche** : c'est la vraie ambiguïté, celle que la nomenclature doit
  départager.

Blocs (UAI, type, espace) à plusieurs fiches, puis après la clé de nomenclature de la fiche [C2] :

| Type | Fiches | Blocs UAI à plusieurs fiches | Fiches dans ces blocs | Blocs encore à plusieurs après la clé | Fiches |
|---|---:|---:|---:|---:|---:|
| bts | 985 | 180 | 382 | 5 | 10 |
| licence | 284 | 68 | 257 | 53 | 138 (portails et parcours d'une même mention) |
| master | 480 | 60 | 473 | 67 | 140 (parcours d'une même mention) |
| las | 513 | 77 | 468 | 0 | 0 |
| cpge | 485 | 132 | 350 | 3 | 6 |
| pass | 287 | 38 | 282 | 1 | 2 |
| but | 131 | 24 | 56 | 0 | 0 |
| ecole_ingenieur | 40 | 9 | 22 | 9 | 22 (aucune clé sur la fiche) |
| ifsi | 344 | 3 | 6 | 3 | 6 (aucune clé sur la fiche) |

Lignes candidates **par fiche**, au blocage puis après la clé [C4] :

| Type (source) | Fiches | Établissement retrouvé | Après la clé : 0 ligne | 1 ligne | 2 lignes | 3 et plus |
|---|---:|---:|---:|---:|---:|---:|
| bts (InserJeunes) | 552 | 520 | 364 | 43 | 144 (les options d'un BTS sans option sur la fiche) | 1 |
| but (InserSup) | 124 | 122 | 5 | 119 | 0 | 0 |
| licence (InserSup) | 284 | 255 | 54 | 230 | 0 | 0 |
| master (InserSup, exploratoire) | 480 | 476 | 27 | 453 | 0 | 0 |
| ecole_ingenieur (InserSup) | 40 | 35 | pas de clé : au blocage, 19 écoles à un seul diplôme, 4 à deux, 12 à trois et plus, 5 non retrouvées | | | |

**Témoins** : ces comptes retrouvent ceux du rattachement actuel de B-1 (`src/collect/insertion.py`) quand on applique
ses règles (option retirée côté InserJeunes, parcours retiré pour le BUT, agrégats « Tout... » exclus) : BUT 119 (= 49
avec taux + 70 sous le secret), licence 230 (= 40 + 190), écoles d'ingénieurs 19, BTS 188 contre 187 dans la base
(167 + 20 ; écart de 1 non expliqué, à lire à l'étape 3).

**Les BTS sans correspondance sont surtout des diplômes rénovés** [C8] : 269 fiches CIEL (« Cybersécurité,
informatique et réseaux, électronique ») n'ont qu'une ligne InserJeunes à leur nom, contre 256 lignes « Systèmes
numériques », leur prédécesseur **supposé** ; 36 fiches « Biologie médicale » contre 36 lignes « Analyses de biologie
médicale ». La filiation officielle d'un diplôme est dans la nomenclature des diplômes (BCN), absente du dépôt :
question Q7.

## 4. Nomenclatures fermées, par type

C'est ici que naîtront les liens `propose` : quand la fiche n'a pas de clé de nomenclature, ou que la clé n'est pas un
code.

| Type | Nomenclature | Source officielle | Côté fiche (base) | Côté source de débouchés | Lien possible |
|---|---|---|---|---|---|
| bts | spécialités de BTS, avec option et filiation des rénovations | BCN (Éducation nationale) ; code MEFSTAT11 dans InserJeunes | libellé seulement (`filiere`), pas de code [C1] | `code_formation_mefstat11` + libellé | `exact_code` sur libellé officiel égal (188 aujourd'hui) ; `propose` pour les rénovés tant que la BCN n'est pas dans le dépôt |
| but | spécialités de BUT (24 nationales, supposé) et parcours | arrêté BUT ; code SISE dans InserSup (supposé) | libellé spécialité + parcours | `diplome` + `libelle_diplome` (spécialité) | `exact_code` sur libellé de spécialité égal (119) |
| licence | mentions nationales de licence | arrêté des mentions (nomenclature) ; SISE | libellé de mention (`specialite`) | `diplome` + libellé | `exact_code` (230) |
| master | mentions nationales de master | arrêté des mentions ; `inm` MonMaster ; SISE | mention MonMaster (en capitales sans accents) | libellé de mention | `exact_code` sur libellé (453, exploratoire) ; le grain reste la mention, pas le parcours |
| las | majeures de LAS = mentions de licence | idem licence | « majeure » (`specialite`) | aucune source de débouché par LAS (décision B-1) | aucun lien d'insertion ; faits `filiere` LAS seulement |
| pass | PASS (une filière) | - | « option » de PASS (`specialite`) | Note Flash SIES : national par voie | `releve_de` vers `filiere` PASS, `exact_code` par le type |
| cpge | voies de CPGE (MPSI, PCSI, PTSI, BCPST, TSI, TPC, MP2I...) | arrêtés des voies ; SIES NI 25.11 | `filiere` = voie | SIES par voie et par décile ; relevés des lycées par filière de 2e année | `exact_code` vers `groupe` (voie, décile) ; `propose` pour tout relevé de lycée avant relecture |
| ecole_ingenieur | diplômes d'ingénieur accrédités (titre et spécialité) | arrêté annuel de la CTI (11/12/2025) | **aucune clé** : « Formation d'ingénieur Bac + 5 », « Formation Bac + 3 » [C2] | InserSup `diplome` par école | `exact_code` seulement quand l'école n'a qu'un diplôme (19) ; sinon `propose`, table relue à la main (déjà prévue en B-1) |
| ifsi | diplôme d'État d'infirmier (un seul) | arrêté du 31/07/2009 et du 20/02/2026 | aucune clé utile (un seul diplôme) | aucune source d'insertion par institut | `releve_de` vers `diplome_national` DEI par le type ; suites réglementaires |
| diplome_sante | diplômes d'État et certificats de capacité par profession | code de la santé publique ; arrêtés par profession | `type_libelle` (« D.E Ergothérapeute »...) | aucune source d'insertion par institut | `releve_de` vers `diplome_national` de la profession, `exact_code` sur la liste fermée des professions |
| titre_pro, autre (apprentissage) | titres RNCP | France compétences (RNCP) | libellé seulement | InserJeunes CFA : grain CFA x formation (Jarvis) ; notre corpus CFA n'a pas de clé de formation [E-M6] | `propose` seulement ; aucune source dans le dépôt |
| cible école | écoles d'ingénieurs, ENS, écoles vétérinaires | arrêté CTI ; SCEI ; Paysage | - | relevés des lycées (libellés d'écoles libres) | `propose` jusqu'à relecture ; jamais de lien sur un nom d'école libre |
| cible spécialisation santé | IADE, IBODE, puériculture, IPA, cadre de santé | arrêtés cités par Jarvis (B9 à B13) | - | textes | `mene_a_reglementaire`, `exact_code` par le texte |
| cible métier | ROME 4.0 | France Travail | - | brut absent du dépôt [E-M8] | hors du premier lot |

## 5. Rattachement : l'entonnoir

1. **Blocage** : même établissement (UAI ; Paysage pour InserSup et MonMaster) **et** même type de formation, et même
   espace (scolaire ou apprentissage). Aucune comparaison hors bloc.
2. **Comparaison sur nomenclature fermée** : égalité de code, ou de libellé officiel normalisé (accents, casse,
   ponctuation, préfixes « spécialité », « mention »), avec les retraits écrits de la règle (option, parcours). Pas de
   similarité, pas de score, pas de seuil de distance : une règle `exact_code` est vraie ou fausse.
3. **Statut** :
   - `exact_code` : égalité dans le bloc, cardinalité attendue (1 ligne, ou n options déclarées) ;
   - `propose` : candidat unique hors nomenclature (école à un seul diplôme, diplôme rénové, libellé hors liste),
     ou plusieurs candidats ;
   - `valide` : `propose` relu par un humain nommé (P6), avec la preuve lue (lien, page, texte) ;
   - `rejete` : relu et refusé, avec motif ; un rejet reste dans le fichier pour ne pas être reproposé.
4. **Relecture** : 100 % des `propose` avant qu'un fait relié n'atteigne l'élève ; un échantillon des `exact_code`
   relu à chaque lot (section 7.1).
5. **Traçabilité** : chaque lien porte `regle_id`, `regle_version`, et pour `valide` / `rejete` le relecteur, la date,
   la preuve. Les décisions humaines vivent dans un fichier versionné du dépôt
   (`data/reference/debouches/liens_releves.csv`, à créer à l'étape 3), relu à chaque construction : la base est
   rejouable sans mémoire de personne (P8).
6. **Ce qu'un agent peut faire** : lire des sites, remplir le format de relevé (annexe A), proposer un lien avec sa
   preuve. **Ce qu'il ne peut pas faire** : écrire `valide`.

## 6. Matrice de compatibilité des types

Une ligne = un indicateur (ou une famille d'indicateurs d'une même source). Une croix = le fait peut atteindre ce type
de formation. **Tout ce qui n'est pas coché est rejeté par construction (P1).** La colonne « portée » dit le noeud
auquel le fait appartient.

| Indicateur (source, niveau) | Portée | bts | but | lic. | las | pass | cpge | cupge | ingé | ifsi | d.santé | master | titre/autre (app.) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| emploi, poursuite, salaire InserJeunes lycée (État) | diplome_etablissement (UAI x MEFSTAT11) | x (scolaire) | | | | | | | | | | | |
| emploi, poursuite InserJeunes CFA (État) | diplome_etablissement (UAI CFA x code apprentissage) | x (app.) | x (app., à vérifier) | | | | | | | | | | x (app., à vérifier) |
| emploi salarié FR, stable, salaire, poursuivants InserSup « BUT » (État) | diplome_etablissement | | x | | | | | | | | | | |
| idem InserSup « Licence générale » (État) | diplome_etablissement | | | x | | | | | | | | | |
| idem InserSup « Diplôme d'ingénieurs » (État) | diplome_etablissement | | | | | | | | x | | | | |
| idem InserSup « Master LMD » (État) | diplome_etablissement (mention) | | | | | | | | | | | x | |
| réussite SIES par filière, pages Parcoursup (État) | filiere | x | x | x | à vérifier (grain non établi) | x | x | | | | | | |
| passage en MMOPK (SIES NF 31, État) | filiere PASS ou LAS | | | | x | x | | | | | | | |
| capacités MMOPK par université (établissement) | etablissement | | | | x | x | | | | | | | |
| devenir après CPGE par voie et décile (SIES NI 25.11, État) | groupe | | | | | | x (voies scientifiques) | | | | | | |
| intégrations publiées par le lycée (établissement) | formation, `mene_a_observe` vers cible école | | | | | | x | x | | | | | |
| insertion certifiée CTI (organisme) | diplome_etablissement | | | | | | | | x | | | | |
| stats publiées par l'école (établissement) | formation | | | | | | | | x | | | | |
| suites réglementaires IDE (IADE, IBODE, puériculture, IPA, cadre de santé) (État) | diplome_national DEI, `mene_a_reglementaire` | | | | | | | | | x | | | |
| suites réglementaires par profession paramédicale (État) | diplome_national de la profession | | | | | | | | | | x | | |
| accès à une profession réglementée par un diplôme non paramédical (ex. BTS Diététique et nutrition vers le titre de diététicien) (État) | diplome_national, `mene_a_reglementaire` | x (spécialité nommée) | x (spécialité nommée) | | | | | | | | | | |
| réussite au diplôme publiée par l'institut (établissement) | formation | | | | | | | | | x | x | | |
| insertion publiée par l'institut (établissement) | formation | | | | | | | | | x | x | | |
| enquête régionale d'insertion par diplôme (organisme, ex. GREF Bretagne) | groupe (diplôme x région) | | | | | | | | | x | x | | |
| réussite et places publiées par l'université pour PASS ou LAS (établissement) | diplome_etablissement (voie x université) | | | | x | x | | | | | | | |
| compatibilité licence vers master 2017 (État) | diplome_national mention, `compatible_reglementaire` | | | x | | | | | | | | | |
| origine des admis MonMaster (État, déjà dans la base) | formation | | | | | | | | | | | x | |
| texte « Poursuite d'études » de la page Parcoursup (établissement) | formation | selon Q1 | selon Q1 | selon Q1 | selon Q1 | selon Q1 | selon Q1 | selon Q1 | selon Q1 | selon Q1 | selon Q1 | | selon Q1 |

Règles qui complètent la matrice :
- **Le type de la source doit correspondre au type de la fiche** : une ligne InserSup de type « Licence
  professionnelle » ne peut atteindre aucune fiche de la base (aucun type `licence_pro` aujourd'hui) ; une ligne
  « Licence générale » ne peut atteindre une LAS (décision B-1 de Matteo, `results/donnee_etape_b/RAPPORT.md`,
  l.181-185).
- **Le domaine n'ouvre aucun droit** : un fait de santé n'atteint jamais un master d'informatique, parce que la
  matrice est indexée par type et par indicateur, pas par domaine ni par mot-clé (sabotage S1, section 7.3).
- **Une case cochée n'autorise que des liens `exact_code` ou `valide`** (P5). Une case « à vérifier » vaut **non**
  tant que la vérification n'est pas écrite dans ce contrat.
- **La matrice ne suffit pas à l'intérieur d'un type.** Un master de santé publique et un master d'informatique sont
  tous deux du type `master` : la matrice laisse passer un fait InserSup de l'un vers l'autre. Deux gardes s'ajoutent :
  - **cohérence de nomenclature au lien** (bloquante) : un lien `exact_code` entre une fiche et un
    `diplome_etablissement` exige l'égalité de la clé de la fiche et de celle du noeud (mention, spécialité, voie) ;
    contrôlée à la construction, pas seulement par la règle qui a créé le lien (T-COHERENCE) ;
  - **alarme de discipline** : la discipline de la ligne source (InserSup `dom_lib`, `discipli_lib`, `sectdis_lib`)
    est comparée au domaine de la fiche ; un écart (« santé » contre « informatique ») ne crée aucun droit mais
    bloque le lien jusqu'à relecture. C'est un fil de détente, pas une règle de rattachement : le domaine n'ouvre
    jamais un lien, il peut seulement en arrêter un.

## 7. Preuves et contrôles

### 7.1 Jeu de liens vérifiés à la main

- Par type et par source, **30 liens `exact_code` tirés au hasard (graine écrite), ou tous s'il y en a moins**, relus
  contre la source (ligne, page) avant le premier affichage du lot. Critère : 0 erreur ; une erreur arrête le lot et
  fait réécrire la règle (une règle exacte qui se trompe une fois sur 30 n'est pas exacte).
- **100 % des `propose`** relus avant affichage (5.4).
- Le contrôle de 50 rattachements masters de l'étape 2 (Jarvis) sert de premier jeu pour le type master.

### 7.2 Précision mesurée

Rapportée par lot et par type : liens relus, erreurs, précision, intervalle de Wilson à 95 % (30 liens corrects sur
30 donnent une borne basse d'environ 88,6 %, calcul standard ; c'est ce que 30 relectures peuvent prouver, pas plus).

### 7.3 Sabotages (leviers `ORIENTIA_SABOTAGE_*`, jamais en prod), chacun doit faire échouer la construction

| N° | Sabotage | Garantie visée |
|---|---|---|
| S1 | un taux de passage en MMOPK (filière PASS) relié à un master d'informatique | matrice (P1) |
| S1 bis | un fait InserSup d'une mention de santé relié par un lien `exact_code` à un master Informatique du même établissement | cohérence de nomenclature et alarme de discipline (section 6) |
| S2 | un fait national relié avec la portée « formation » | portée (P2) |
| S3 | un fait sans source ou sans origine | origine (P3) |
| S4 | un dérivé de deux niveaux de source | niveau (P4) |
| S5 | un lien `propose` exposé par la vue de lecture | statut (P5) |
| S6 | un lien `valide` sans relecteur | relecteur (P6) |
| S7 | une valeur d'un même millésime modifiée entre deux constructions | dérive (P9) |
| S8 | un fait de niveau `etablissement` sans URL ou sans extrait | relevé (annexe A) |
| S9 | une ligne InserSup « Licence générale » reliée à une LAS | décision B-1 |
| S10 | un fait sans millésime ou sans population | qualificatifs (P10) |
| S11 | un relevé dont l'extrait ne figure pas littéralement dans le texte brut de la page archivée, ou dont la valeur ne figure pas dans l'extrait | relevé verbatim (annexe A) |
| S12 | un relevé dont l'indicateur n'est pas dans la liste fermée (ex. « autre:validation_PASS ») | indicateurs fermés |

### 7.4 Contrôles bloquants à la construction

Matrice, cohérence de nomenclature au lien, alarme de discipline, portée, statut, relecteur, qualificatifs, origine,
relevé verbatim (l'extrait se retrouve littéralement dans
le texte brut de la page archivée, dont le sha est au relevé, et la valeur se retrouve dans l'extrait), indicateur
dans la liste fermée, et dérive :
- même source, même millésime, même portée, même indicateur : la valeur ne change **jamais** entre deux
  constructions (bloquant) ;
- nouveau millésime : un écart de plus de 20 points de pourcentage avec le millésime précédent d'un même triplet exige
  une ligne d'acquittement dans un fichier versionné (seuil proposé, **supposé**, à régler sur les deux premières mises
  à jour).

### 7.5 Rejouabilité

Les bruts sont figés par sha au manifeste (comme aujourd'hui) ; les décisions humaines sont dans le dépôt ; la
construction ne télécharge rien. Deux constructions sur les mêmes entrées donnent la même empreinte canonique (T-REJEU).

## 8. Cycle de vie (mise à jour annuelle)

- **Un nouveau millésime s'ajoute, il ne remplace pas.** Le fait est ajouté avec son millésime ; l'ancien passe
  `courant = 0`. L'historique reste dans la base (coût en section 12). Aujourd'hui la base ne garde que la promotion la
  plus récente (`src/collect/insertion.py`, l.103-115) ; les bruts du dépôt portent 4 formes de promotion InserSup et 6
  cumuls InserJeunes [C7].
- **Un lien n'est pas lié à une année.** Il relie une formation à un noeud stable (diplôme x établissement, identifié
  par ses codes). Quand la source change d'année :
  - codes inchangés : le lien reste, les nouveaux faits s'accrochent au même noeud ;
  - code ou libellé officiel changé (rénovation, fusion d'établissement, nouvelle mention) : le lien repasse à
    `propose` et attend une relecture ; jamais de bascule silencieuse. Paysage porte les fusions (`id_paysage_actuel`),
    ce qui en fait la clé de continuité des établissements du supérieur.
- **Fraîcheur** (proposition, à valider) : l'âge d'un fait se compte depuis la **fin de son observation** (ex. cohorte
  CPGE 2019 observée en 2023-2024 : âge compté depuis 2024).
  - moins de 5 ans : montré avec son millésime ;
  - de 5 à 8 ans : montré avec la mention « donnée ancienne » ;
  - plus de 8 ans : jamais montré, gardé dans la base (ex. DREES insertion des infirmiers, diplômés 2013).
  Seuils proposés, **non mesurés** : à régler avec Matteo (Q10).
- **Calendrier des sources** (d'après les recherches de Jarvis, non revérifié ici) : InserSup semestriel (dernier
  29/07/2026), InserJeunes annuel (20/07/2026), Parcoursup et MonMaster annuels, arrêtés au fil du JO. Chaque mise à
  jour est un ordre, avec sa preuve, comme un lot.

## 9. Lecture : cerveau et panneau (description, aucun code)

### 9.1 Ordre de précision

Pour une formation et un indicateur, la lecture prend le fait **le plus précis** dans cet ordre, sans jamais
combiner deux portées : `formation`, puis `diplome_etablissement`, puis `etablissement`, puis `groupe`, puis `filiere`,
puis `national`. Les faits moins précis restent disponibles comme repère, libellés comme tels (« pour l'ensemble des
BTS »), jamais à la place d'un fait précis manquant sans le dire. À portée égale, deux sources de niveaux différents
(InserSup et la CTI pour une même école) se montrent **côte à côte**, chacune avec son libellé et sa méthode, le niveau
État en premier ; elles ne se fusionnent ni ne se départagent (P4).

### 9.2 Ce que lit le cerveau

Une vue de lecture (dans la base) ne rend que les faits reliés par des liens `exact_code` ou `valide`, courants, sous le
seuil de fraîcheur. `lire_fiche` la lit à la place de `insertion_ligne` après la migration (section 13) ; chaque valeur
garde son libellé, son horizon, son millésime, sa population et sa source, comme aujourd'hui (`INSERTION_RENDUE`,
`src/eval/format_d.py`). Le vérificateur de chiffres lit les faits numériques ; un fait texte (suite réglementaire,
relevé cité) n'est pas un nombre : il faut un contrôle à lui (au lot d'affichage).

### 9.3 Ce que lit le panneau

La route `/v2/fiches` lit la même vue. Elle exclut aujourd'hui toute insertion (garantie G-P5, `src/api/fiches.py`,
l.8-9) : l'ouvrir aux débouchés lève G-P5, et son test de falsification est **remplacé** par un test du lot (seuls les
faits de la vue sortent), pas retiré.

### 9.4 Libellés montrés à l'élève (proposition)

| Ce qu'on montre | Libellé |
|---|---|
| niveau `etat` | « Données publiques (ministère) » |
| niveau `organisme` | « Organisme reconnu : [nom] » (ex. « Organisme reconnu : CTI, données certifiées par l'école ») |
| niveau `etablissement` | « Selon l'établissement », avec le lien de la page et la date du relevé |
| portée `formation` | (rien de plus : c'est la fiche) |
| portée `diplome_etablissement` | « Pour le diplôme [nom] de [établissement], tous sites » |
| portée `groupe` | « Pour les prépas [voie] de ce niveau de sélectivité, pas pour cette prépa » |
| portée `filiere` ou `national` | « Pour l'ensemble des [BTS / PASS...] en France » |
| suite réglementaire | « Possible après ce diplôme, d'après [texte] » (aucun chiffre) |
| compatibilité 2017 | « Master compatible selon la liste officielle de 2017, pas un parcours observé » |

## 10. Par type de formation

Pour chaque type : noeuds, faits attendus, sources candidates (niveau), pièges. État de départ :
`ETAT-BASE-2026-10-02.md`, section 1.

### 10.1 BTS (985 : 552 scolaires, 433 en apprentissage)
- Noeuds : formation, `diplome_etablissement` (UAI x MEFSTAT11, une par option), `filiere` BTS (réussite SIES).
- Faits : poursuite (taux), emploi 6 et 12 mois (18 et 24 mois sur les cumuls plus anciens seulement [C6]), salaire à 12 mois (site InserJeunes seulement, pas les CSV,
  d'après Jarvis), réussite 2 ou 3 ans (filière).
- Sources : InserJeunes lycée (État) pour le scolaire ; InserJeunes CFA formation fine (État) pour l'apprentissage, à
  collecter (notre corpus CFA n'a pas de clé de formation [E-M6]).
- Pièges : 144 fiches sans option couvrent 2 lignes d'option [C4] ; 305 fiches de BTS rénovés face à l'ancien nom
  [C8] ; emploi diffusé pour 37 BTS sur 167 seulement [E-M1] ; ne jamais montrer un taux de l'apprentissage sur une
  fiche scolaire (espace dans le blocage).

### 10.2 BUT (131)
- Noeuds : formation, `diplome_etablissement` (Paysage x spécialité, tous IUT de l'université), `filiere` BUT.
- Faits : effectif de poursuivants et de sortants, emploi salarié FR 6/12/18 (promo 2024 : 0 valeur à 24 et 30 mois
  [C6]), emploi stable, réussite (filière).
- Sources : InserSup (État).
- Pièges : UAI de l'IUT absent d'InserSup (0 / 124), Paysage obligatoire [C3] ; environ 62 % de poursuite au national
  (Jarvis, Note Flash, à relire) : un taux d'emploi sans la poursuite à côté trompe ; le parcours n'existe pas dans
  InserSup.

### 10.3 Licence générale (284)
- Noeuds : formation, `diplome_etablissement` (mention x université), `filiere` par discipline (réussite),
  `diplome_national` mention (compatibilités 2017 vers les mentions de master).
- Faits : poursuivants (la vraie information), emploi de la minorité qui sort, réussite 3 ou 4 ans.
- Pièges : 138 fiches partagent une mention avec une autre fiche du même établissement [C2] (portails, parcours) :
  un seul noeud, plusieurs fiches ; **doubles licences** : 58 fiches dont l'intitulé dit « double licence » ou
  « double diplôme », 15 montrent aujourd'hui l'insertion d'une seule de leurs deux mentions [C11] (la dette
  psup:28456 du tableau). Règle : un intitulé de double diplôme rend le lien `propose`, relu, et plus jamais un
  rattachement silencieux sur la première mention.

### 10.4 Master (480)
- Noeuds : formation (parcours MonMaster), `diplome_etablissement` (mention x établissement), `diplome_national`
  mention.
- Faits : emploi salarié FR 6 à 30 mois, stable, salaire (« nd » au grain diplôme x établissement dans notre brut
  [E-M6]), poursuivants (doctorat non distingué).
- Sources : InserSup (État) ; observatoires d'universités (établissement), jamais mélangés à InserSup (définitions
  différentes, Jarvis A6).
- Pièges : grain mention et pas parcours (Q4) ; mentions sans accents dans la base (dette du tableau) ; 27 masters
  sans correspondance [C4].

### 10.5 CPGE (485) et CUPGE (14)
- Noeuds : formation, `groupe` (voie x décile de sélectivité, règle sur le taux d'accès Parcoursup), cibles écoles.
- Faits : devenir national par voie et par décile (État) ; intégrations publiées par le lycée (établissement),
  en `mene_a_observe` vers des cibles écoles.
- Pièges : aucun devenir par lycée en source publique (Jarvis 2.2) ; relevés de lycées non comparables (dénominateur,
  admis ou intégrés, 3/2 et 5/2) : jamais de classement, jamais de comparaison ; listes nominatives (Fabert) jamais
  reprises ; la décile se calcule sur la session de la note SIES (2019), pas sur la session courante (**supposé** :
  méthode à confirmer).

### 10.6 Écoles d'ingénieurs (40 dans la base ; 585 lignes Parcoursup 2025 [E-M5])
- Noeuds : formation, `diplome_etablissement` (diplôme d'ingénieur x école), `etablissement`.
- Faits : InserSup ingénieurs (État) ; données certifiées CTI (organisme, charte d'usage non lue) ; stats d'école
  (établissement).
- Pièges : aucune clé de diplôme sur la fiche [C2] : liens `exact_code` seulement pour les 19 écoles à un diplôme,
  table relue pour les autres ; bachelors (bac+3) et cycles d'ingénieur (bac+5) dans le même type ; définitions
  d'insertion divergentes entre InserSup, CTI, CGE et les écoles (Jarvis 3.5) : ne jamais comparer ; post-prépa hors
  Parcoursup (Q3).

### 10.7 PASS (287) et LAS (513)
- Noeuds : formation, `filiere` PASS, `filiere` LAS, `etablissement` (capacités MMOPK par université).
- Faits : passage en MMOPK national par voie (État, cohorte néo-bacheliers 2022) ; capacités par université
  (établissement) ; aucun taux par université (0 [E-M3]).
- Pièges : réforme « licence portail santé » annoncée pour 2027, textes non publiés au JO à la dernière vérification
  de Jarvis : tout fait PASS/LAS porte « système PASS/LAS » ; LAS sans insertion par décision B-1.

### 10.8 IFSI (344)
- Noeuds : formation, `diplome_national` DEI, cibles spécialisations (IADE, IBODE, puériculture, IPA, cadre de santé).
- Faits : suites réglementaires avec leur texte et leurs conditions (années d'exercice) ; aucune insertion par
  institut (aucune source récente, Jarvis B16).
- Pièges : ne jamais présenter une condition réglementaire comme un taux ; le DEI change à la rentrée 2026 (arrêté du
  20/02/2026, détail de seconde main chez Jarvis).

### 10.9 Paramédical (`diplome_sante` 185, plus 15 `autre`)
- Noeuds : formation, `diplome_national` par profession, cibles (masters, pratique avancée, cadre de santé selon la
  profession).
- Faits : niveau et grade par profession (textes), suites réglementaires ; aucune insertion par institut.
- Pièges : la liste des professions ouvrant au cadre de santé n'est pas relue (Jarvis B13, supposé) ; orthophonie et
  kinésithérapie passées à 5 ans par décrets récents (seconde main).

### 10.10 Apprentissage et titres professionnels (526 : BTS 433, titres pro 57, autre 25, BUT 7, diplome_sante 4)
- Noeuds : formation, `diplome_etablissement` (UAI du CFA x code apprentissage).
- Faits : InserJeunes CFA formation fine (État), dont les contrats interrompus.
- Pièges : l'UAI de la fiche Parcoursup apprentissage n'est pas forcément celui du CFA (Jarvis 2.3, supposé) ; titres
  RNCP sans nomenclature côté fiche : `propose` seulement ; ne jamais montrer un taux scolaire sur une fiche
  d'apprentissage.

## 11. Confrontation au réel

Les études de l'étape 2 (Jarvis : prépas, PASS/LAS, écoles d'ingénieurs, santé, plus le contrôle de 50 masters)
rendent chacune une fiche exemple complète et leurs relevés dans `~/projets/_orientai-ref/debouches/etudes/` (hors
dépôt). Pour chacune : ce qui entre sans forcer, ce qui force, et l'amendement du contrat qui en découle. Comptes :
`docs/debouches/mesures/confrontation.py` [K] (lecture des relevés, 0 appel ; il compte ce que le format refuserait,
il ne juge pas l'exactitude des valeurs). **Le contrat n'est pas proposé à la validation finale de Matteo avant les 4
confrontations.**

### 11.1 Santé (rendue le 02/10 : `sante-etude.md`, 22 suites par filière, 26 faits de 15 instituts)

Entre sans forcer :
- les suites par filière (IADE, IBODE, puériculture, IPA, cadre de santé, grades) : `mene_a_reglementaire` d'un
  `diplome_national` vers une `cible_specialisation`, fait texte avec la condition et la référence du texte ;
- la fiche exemple IFMS CHU Montpellier se lit en trois couches, exactement les portées du contrat : suites de toute
  la filière (État), chiffres de l'institut (établissement), rien d'État par institut (dit tel quel) ;
- la distinction des populations : 98,65 % de réussite « parmi les présentés » contre 86,9 % « des entrants », même
  promotion, même institut. Le champ `population` du fait les sépare ; sans lui, deux vrais chiffres se
  contrediraient ;
- la règle « on relève, on ne calcule pas » attrape un cas réel : à Nevers, « 93 % en emploi » est un calcul de
  l'agent (57 répondants, emplois comptés), pas un chiffre publié.

Ce qui force, et l'amendement :
1. **Extraits non verbatim** : Jarvis a mesuré que les 26 valeurs sont justes, mais que leurs extraits sont des résumés
   de l'outil de lecture. 2 des 22 suites portent même la mention « paraphrase du résumé » [K]. Amendement : extrait
   verbatim tiré du texte brut archivé, contrôle bloquant S11 (section 7.3, annexe A). Les textes réglementaires
   (Légifrance) se relisent mot à mot avant affichage.
2. **Aucun UAI sur les 26 relevés d'instituts** [K] : le lien relevé vers fiche se fait par le nom ; il naît
   `propose`. Amendement : `uai` ou `etablissement_nom` (annexe A).
3. **26 indicateurs distincts pour 26 relevés** [K], tous en texte libre (« Taux de reussite au DE infirmier,
   presentes, session juillet 2025 ») : chaque relevé invente son indicateur. Amendement : liste fermée obligatoire,
   contrôle S12 ; la session et la population vont dans leurs champs, pas dans le nom de l'indicateur.
4. **Lignes de matrice manquantes** : réussite au diplôme publiée par l'institut, insertion publiée par l'institut,
   enquête régionale par diplôme (GREF Bretagne : organisme, portée `groupe` diplôme x région), accès à une profession
   réglementée par un diplôme non paramédical (le titre de diététicien s'obtient par le BTS Diététique et nutrition,
   38 fiches BTS scolaires de la base [C9]). Amendement : 4 lignes ajoutées à la section 6.
5. **Grade du diplôme** (licence, master, « non établi ») : indicateur texte de portée `diplome_national`, à ajouter
   à la liste fermée ; l'étude relève que « grade de licence pour tous les paramédicaux » est faux (psychomotricien et
   audioprothésiste non établis, podologue seulement depuis septembre 2025).

### 11.2 PASS et LAS (relevé présent le 02/10 à 18h52 : 135 lignes, fiche exemple non encore annoncée)

Entre sans forcer : places par université, par filière et par voie, en portée `diplome_etablissement` (voie x
université), niveau établissement ; c'est le grain des champs `capacites_mmopk_*` déjà dans la base pour 10
universités (portée université).

Ce qui force (à confirmer quand Jarvis annoncera l'étude finie) :
- **135 relevés sans UAI** [K] (même amendement que 11.1) ;
- **19 indicateurs « autre:... »** (validation de PASS, effectifs inscrits...) [K] : liste fermée, S12 ;
- **21 relevés sans extrait** [K] : refusés par le format ;
- **`effectif_reference` ambigu** : sur le premier relevé, il vaut le total de médecine toutes voies (420) à côté des
  195 places PASS, ce qui n'est pas le dénominateur d'un taux. `denominateur_type` le dit ; sans lui, un lecteur en
  tirerait 46 %.

### 11.3 Prépas, écoles d'ingénieurs, contrôle de 50 masters

À venir.

## 12. Passage à l'échelle

Mesures [C5] : fichier de 61,4 Mo pour 3 945 formations et 213 141 valeurs ; `valeur` et ses deux index font 54,4 Mo
(255 octets par valeur, 54 valeurs par formation) ; les communes, fixes, 4,0 Mo ; 14,6 Ko par formation hors communes.
Le sha de la base au démarrage prend 0,04 s ici (machine locale, fichier sans doute en cache : borne basse).

Volumes nationaux des open data du dépôt [C5] : Parcoursup 2025, 14 252 formations ; Parcoursup apprentissage 2025,
11 536 ; MonMaster 2025, 8 167. Soit 33 955 lignes, 8,6 fois la base (les formations hors plateformes ne sont pas
comptées).

Extrapolation, poste par poste :
- valeurs actuelles : 14,6 Ko x 33 955 = **environ 0,5 Go** ;
- graphe : 30 faits par formation à 300 octets (**supposé**, à remesurer sur l'étape 3) = environ 0,3 Go ;
- historique des millésimes : x 2 à x 3 sur les faits (supposé) ;
- ordre de grandeur : **1 à 2 Go** pour toutes les formations des plateformes avec historique.

SQLite tient cet ordre de grandeur (sa limite documentée se compte en téraoctets, documentation non relue ce soir).
Les vraies contraintes sont ailleurs :
- le sha au démarrage et l'envoi sur le volume Railway grandissent avec le fichier (taille du volume non mesurée) ;
- la construction se fait hors ligne, la base est lue en lecture seule par une seule instance (`--workers 1`) : c'est
  le cas idéal de SQLite.

**Ce qui ferait changer d'outil** : des écritures concurrentes en ligne (des établissements qui déposent leurs
relevés dans un formulaire), plusieurs instances qui servent, ou une base au-delà de quelques gigaoctets où le sha au
démarrage et l'envoi deviennent un problème de déploiement. Rien de cela n'est prévu dans les étapes 3 et 4.

## 13. Migration des 275 formations couvertes (étape 3), à réponses identiques

- Construire le graphe à côté de l'existant, y verser l'insertion actuelle (407 lignes, 275 formations [E-M2]) comme
  faits et liens, chaque `rattachement` devenant une règle (2.6).
- **Preuve** : pour les 3 945 fiches, la sortie de `lire_fiche` (essentiel et détail), de `comparer` sur un jeu de
  paires écrit, et la trame `formations` en fiche, **identiques à l'octet** entre l'ancienne lecture
  (`insertion_ligne`) et la nouvelle (la vue). 0 appel modèle. Témoin positif : un fait modifié dans le graphe doit
  faire différer la sortie (sinon la comparaison ne prouve rien).
- Les liens actuels entrent avec leur statut réel : `exact_code` pour les égalités de libellé officiel (BUT, licence,
  BTS au même nom) ; entrent en `propose`, donc **cessent d'être montrés** jusqu'à relecture : les 19 écoles à diplôme
  unique (candidat unique, pas une nomenclature) et les 15 doubles licences qui montrent l'insertion d'une seule
  mention [C11]. Ce sont les seuls changements visibles de la migration (34 liens), à faire accepter par Matteo ou à
  relire avant (Q8).
- Gestes de prod (sur go) : la base change de sha, donc `ATTENDU["base_sha256"]` dans `src/api/v2.py`,
  `docs/prod/empreintes_attendues.json`, et l'envoi sur le volume. `src/v2/` n'est pas touché à l'étape 3 si la vue
  est lue par `src/base_c/` (à confirmer au plan de l'étape 3).

## 14. Questions pour Matteo, avec recommandation

| N° | Question | Recommandation |
|---|---|---|
| Q1 | Les textes « Poursuite d'études » et « Débouchés professionnels » des pages Parcoursup (3 192 pages) : que montrer ? Jarvis a lu les mentions légales de Parcoursup (21/01/2026) : les contenus des partenaires (les établissements) relèvent de leurs propres conditions, **pas** de la Licence Ouverte. Point juridique non tranché (aucun avis d'avocat). | **(c) puis (a)** : en tirer des faits structurés (« poursuite possible en [cible] », niveau établissement, avec le lien de la fiche), sans reproduire le texte ; à défaut, le lien vers la section de la fiche officielle. Pas de reproduction en masse. L'extrait court cité (b) seulement après avis juridique. Les taux SIES de ces pages sont des données publiques : utilisables. |
| Q2 | Le devenir national par voie et décile de sélectivité (SIES NI 25.11) comme repère « pour les prépas de ce niveau » ? | **Oui**, en portée `groupe`, libellé « pas pour cette prépa », cohorte 2019 affichée, et seulement si la méthode de décile est reproduite à l'identique de la note (sinon on ne montre que le chiffre par voie). |
| Q3 | Écoles d'ingénieurs post-bac et post-prépa : tu as dit qu'elles entrent dans le focus (11234). Confirmes-tu le périmètre (les 545 lignes Parcoursup hors base, classées ingénierie industrielle, et les écoles post-prépa hors Parcoursup) et l'ordre : un lot à part, après le socle ? | **Oui, lot à part**, en deux temps : d'abord les écoles post-bac de Parcoursup (inventaire mesuré : 585 lignes, 242 UAI), ensuite les post-prépa (hors Parcoursup, inventaire à construire depuis l'arrêté CTI). |
| Q4 | Masters : un chiffre au grain mention x établissement, montré « pour la mention [X] de [université], tous parcours » ? | **Oui**, c'est le grain de la source (InserSup) ; jamais présenté comme le chiffre du parcours. |
| Q5 | Seuil d'effectif sous lequel un chiffre « selon l'établissement » ne se montre pas ? | **20**, le seuil de diffusion d'InserSup (vérifié par Jarvis, 2.1) et d'InserJeunes (relevé de seconde main, 2.2) : même exigence pour une donnée déclarée que pour une donnée publique ; sous 20, on montre le relevé sans pourcentage (« 3 élèves sur 12 ont intégré... »), ou rien. |
| Q6 | LAS : garde-t-on la décision B-1 (pas d'insertion de la licence de la majeure) ? | **Oui** : la LAS sert à l'accès santé ; la majeure se lit sur la fiche de la licence correspondante, pas sur la LAS. |
| Q7 | BTS rénovés (CIEL, Biologie médicale : 305 fiches [C8]) : montrer l'insertion du diplôme qu'ils remplacent ? | **Oui, sous condition** : filiation lue dans la nomenclature officielle (BCN, à verser au dépôt), lien `valide`, libellé « chiffres de l'ancien BTS [nom], remplacé en [année] ». Sans la BCN, rien. |
| Q8 | La migration fait passer 34 liens en `propose` (19 écoles d'ingénieurs à diplôme unique, 15 doubles licences [C11]) : ils ne montrent plus leur insertion jusqu'à relecture. Accepté, ou relecture avant la migration ? | **Relire les 34 avant**, pour que la migration reste à réponses identiques sur tout ce qui est juste ; une double licence dont l'insertion est celle d'une seule mention se corrige (lien `rejete`), c'est alors un changement voulu, listé dans le rapport de migration. |
| Q9 | Quels horizons montrer, lequel par défaut, par type ? Mesure [C6] : InserJeunes 2023-2024 n'a que 6 et 12 mois ; InserSup promo 2024 a 6, 12, 18 mois (24 et 30 seulement sur les promos plus anciennes : BUT 0 ligne à 24 et 30). | **12 mois par défaut pour tous les types** (le seul horizon commun aux deux sources sur le dernier millésime) ; 6 et 18 mois en détail ; 30 mois seulement avec sa promotion écrite à côté (elle diffère de celle à 12 mois). Pour BUT et licence, **la poursuite d'études avant l'emploi**. |

Et une dixième :

| N° | Question | Recommandation |
|---|---|---|
| Q10 | Fraîcheur : à partir de quel âge un fait est-il marqué « donnée ancienne », puis plus montré (section 8) ? | **Moins de 5 ans : montré ; 5 à 8 ans : « donnée ancienne » ; plus de 8 ans : jamais montré**, l'âge compté depuis la fin de l'observation. La cohorte CPGE 2019 de la note SIES (observée en 2023-2024) reste montrée ; l'enquête DREES sur les infirmiers diplômés en 2013 ne l'est plus. |

## 15. Ce que ce contrat ne décide pas

L'affichage fin (maquette du panneau), le prompt et le comportement du cerveau, le re-banc, et le contenu de chaque
lot de l'étape 4 : chacun aura son contrat de lot, avec sa preuve et le go de Matteo.

## Annexe A. Format de relevé « selon l'établissement »

Un relevé = un fait lu sur un site d'établissement (lycée, école, université). Un fichier JSON Lines par étude ; une
ligne par fait. Les agents de l'étape 2 remplissent ce format ; leur format provisoire se convertit champ à champ
(colonne de droite).

| Champ | Obligatoire | Contenu | Format provisoire de Jarvis |
|---|---|---|---|
| `espace` | oui si `formation_id` | `psup`, `psup_app`, `mm` | - |
| `formation_id` | oui si la fiche existe | id de la base (ex. `psup:10021`) ; nul si la formation n'est pas dans la base | `formation_ref` |
| `type_formation` | oui | type de la base | `type_formation` |
| `uai` | oui, ou `etablissement_nom` | UAI de l'établissement qui publie ; s'il n'est pas sur la page, nul, et le lien vers la fiche naît `propose` (aucun des 161 relevés de l'étude santé et du relevé PASS/LAS ne porte d'UAI) | `uai` |
| `etablissement_nom` | oui si `uai` nul | nom tel qu'écrit par la page | dans `formation_ref` |
| `type_cible` | oui pour une destination | `cible_ecole`, `cible_mention_master`, `cible_specialisation`, `cible_metier`, ou nul (fait sans destination) | dans `cible` |
| `cible_libelle` | oui pour une destination | tel qu'écrit par la source | `cible` |
| `cible_code` | si connu | code de la nomenclature (Paysage d'école, mention officielle...) ; nul sinon : le lien naîtra `propose` | - |
| `indicateur` | oui | dans la liste fermée de la table `indicateur` (ex. `integres`, `taux_emploi`, `salaire_median_brut_annuel`) | `indicateur` |
| `valeur` | oui | nombre (ou texte si l'indicateur est textuel) | `valeur` |
| `unite` | oui | `eleves`, `pct`, `eur_brut_annuel`... | `unite` |
| `effectif_reference` | oui | n au dénominateur, nul si non publié | `effectif_reference` |
| `denominateur_type` | oui | `effectif_classe`, `candidats`, `repondants`, `inscrits`, `inconnu` | - |
| `population` | oui | ex. `3/2`, `5/2`, `ensemble`, `inconnu` (prépas) ; « diplômés de la promotion » (écoles) | - |
| `annee` | oui | millésime tel qu'écrit (session de concours, promotion) | `annee` |
| `horizon_mois` | si insertion | 6, 12, 18... ou nul | - |
| `methode_texte` | oui | la méthode telle que la source la dit, ou « non dite » | `methode_texte` |
| `taux_reponse` | si enquête | en pourcentage, nul si non publié | - |
| `url` | oui | page exacte | `url` |
| `date_releve` | oui | AAAA-MM-JJ | `date_releve` |
| `extrait` | oui | citation **verbatim**, copiée du texte brut de la page (jamais d'un résumé produit par l'outil de lecture), qui contient la valeur | `extrait` |
| `page_archivee` | oui | chemin du texte brut de la page, gardé avec le relevé (hors dépôt si la licence l'exige) | - |
| `sha256_page` | oui | empreinte de `page_archivee` ; le contrôle S11 relit l'extrait dans ce texte | - |
| `niveau_source` | oui | `etablissement` (ou `organisme` pour CTI) | - |
| `releve_par` | oui | agent ou personne qui a relevé ; un relevé n'est pas une validation (P6) | - |

Règles du format : un extrait paraphrasé, résumé ou traduit rend le relevé invalide, même si la valeur est juste
(cas mesuré par Jarvis sur l'étude santé du 02/10 : les 26 valeurs des instituts sont exactes, la page de l'IFMS CHU
Montpellier porte bien 70,55 % et 98,65 %, mais les « extraits » sont des résumés en anglais de l'outil de lecture) ;
aucune donnée nominative (listes d'élèves) ; une valeur calculée par le releveur est interdite
(on relève, on ne calcule pas : un pourcentage non publié reste deux nombres) ; une page en image sans texte se relève
avec `methode_texte` « lu sur image » et reste `propose`.
