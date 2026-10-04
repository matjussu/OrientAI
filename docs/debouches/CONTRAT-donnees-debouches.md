# Contrat de données débouchés

**Version 1.6 (04/10/2026) : FIL DES MATHS, décisions de Matteo (11360) et marche F2 (ordre 2026-10-04-1548).**
Décisions appliquées par les lignes de référence (17.6 bis) ; marche M3 des domaines, rangement lu par le cerveau
(16.6), sans amendement de l'axe 6.2 ; lecture de `lien_lu` par l'outil `suites` de la version v2g (17.6). Rien en prod.

**Version 1.5 (04/10/2026) : FIL DES MATHS, marche F1, ordre 2026-10-04-1315 ; décisions de Matteo F0-1 à F0-5
(« ok recos », 11355).** Ajouts, tous lus par rien avant F2 :
- source de `compatible_reglementaire` : l'annexe de l'arrêté du 29/06/2026 (BO ESR n° 29), et non plus l'open data de
  2017 (2.5, 6.1, 10.3) ;
- colonne `source_id` de `lien` (2.2) et vue `lien_lu` (P5 et licence des sources appliqués aux liens qui portent
  eux-mêmes l'information) ;
- libellé d'élève de la compatibilité remplacé par celui de F0-3 (9.4) ;
- insertion des masters de maths au grain de la mention (11.5), à relire, sans relâchement de T-DOMAINE (6.2) ;
- section 17 (règles, statuts, alias, contrôles, sabotages, limites) et dette « renouvellement annuel » (17.7).

**Version 1.4 (03/10/2026) : DOMAINES, marche M2, décisions de Matteo 11302 et 11307 (relayées par Jarvis).** Section
16 complétée :
- validation par règle (16.5) : le statut, le relecteur et la date d'un rangement viennent de sa ligne de référence,
  gardés par T-REGLE-RELUE ;
- un poste officiel peut porter deux libellés d'élève : le secteur 42, Mathématique et informatique, est affiché Maths
  et Informatique ;
- 12e libellé, « Arts, design et image » ;
- vue de lecture `rangement_lu` (P5 appliqué aux rangements), lue par l'affichage, jamais par le cerveau avant M3.

**Version 1.3 (03/10/2026) : DOMAINES, validée par Matteo (11295, « ok recos » sur le plan
`docs/domaines/PLAN-rangement-par-domaine.md`).** Ajout du type de noeud `domaine` (2.3), des natures
`sous_domaine_de`, `affiche_comme` et `rangee_dans` (2.5) et de la section 16. Rien ne relâche une règle existante :
aucune vue ni aucun outil ne lit ces noeuds et ces liens (marche M1). L'axe domaine (6.2) n'est PAS modifié : son
amendement (étage large lu sur les rangements principaux) sera présenté avant la marche M3.

**Version 1.2 (03/10/2026) : AMENDEMENT D'UNE RÈGLE VALIDÉE, À VALIDER PAR MATTEO avant toute mise en prod (P1 bis,
étage large au grain de la mention, section 6.2 ; décisions Q8 sur les 20 liens, section 14).** L'amendement est un
relâchement : il est décrit, avec ce qu'il autorise et ce qu'il laisse impossible, en 6.2. Tranché par Jarvis (option
A3, 02/10) après la mesure Légifrance qui a écarté l'option A (aucune table nationale mention vers domaine).

**Version 1.1, VALIDÉE par Matteo le 02/10/2026 (11263), avec toutes les recommandations de la section 14.** v1.1 :
les 3 retouches de la validation (libellés en langage d'élève et règle P12, Q11 reportée avec son déclencheur, Q12 et
la recherche sur les autres organismes). v1.0 : contrôle des 50 masters
intégré (11.5, durcissements de la règle en section 5 et 10.4), les 4 confrontations faites. v0.1 : première rédaction ;
v0.2 :
matrice à deux axes niveau x domaine (Matteo 11250, principe P1), confrontations prépas et écoles d'ingénieurs
(section 11), noeud de classe de 2e année, sous-types d'école, statut de licence des sources, qualificatifs de salaire,
règle nominative. Ordre 2026-10-02-1845 (Jarvis),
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
  ecole_ingenieur, ifsi, diplome_sante, master, titre_pro, autre), plus l'espace (`psup`, `psup_app`, `mm`). Pour la
  matrice, `ecole_ingenieur` se coupe en deux **sous-types** d'après `type_libelle` : `ingenieur_cycle` (bac+5, 10
  fiches) et `bachelor_ecole` (bac+3, 30 fiches) [E-M5] ; un fait d'insertion de diplôme d'ingénieur n'atteint jamais un
  bachelor (confrontation 11.4).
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
| P1 | **Deux axes, jamais un seul : le niveau ET le domaine** (Matteo 11250 : « Master, licence, BTS, DUT ne veulent rien dire à part le niveau d'étude, le but et la durée ; il en existe pour toutes les filières et tous les domaines »). Un fait n'atteint une fiche que si **son niveau** (type de formation, section 6.1) **et son domaine** (section 6.2) concordent tous les deux avec ceux de la fiche. Concorder sur un seul axe ne vaut rien. | T-MATRICE (niveau) et T-DOMAINE (domaine) : construction en échec dès qu'un des deux axes ne concorde pas ; sabotages S1 et S1 bis |
| P1 bis | **Le domaine se lit à deux étages.** Étage large : **domaine de la portée du fait** ; pour un fait de portée filière, nationale, groupe ou établissement, c'est `formation.domaine` (5 valeurs) comparé à la discipline de la source, condition nécessaire, jamais suffisante ; pour un fait au grain de la mention ou de la spécialité accréditée (v1.2, 6.2), c'est le domaine de cette mention, gardé par l'égalité de mention au même établissement. Étage fin : la mention, la spécialité ou la voie officielle, qui seule crée un lien `exact_code`. | T-COHERENCE : un lien `exact_code` (et `valide` au grain de la mention) sans égalité de mention ou spécialité au même établissement échoue ; T-DOMAINE hors grain de la mention ; alarme de discipline (6.2) |
| P2 | **Propre sur la fiche, général sur un noeud.** Un fait appartient au noeud dont la source mesure le grain réel ; il n'est jamais recopié sur chaque formation. | T-PORTEE : la portée d'un fait est le noeud du grain déclaré par sa source ; un fait de portée nationale relié comme « formation » échoue (S2) |
| P3 | **Jamais de chiffre inventé.** Toute valeur vient d'une ligne de source identifiée (fichier, sha, ligne) ou d'un relevé avec URL et extrait cité. Une valeur d'une open data d'État (InserSup, InserJeunes...) entre **par son fichier**, jamais par un relevé, même exact. Aucun calcul n'est montré comme une donnée publiée, sauf déclaré comme dérivé avec sa formule. | T-ORIGINE : tout fait a `source_id` et `origine` (ligne ou relevé) ; un dérivé sans formule échoue |
| P4 | **Trois niveaux affichés, jamais mélangés.** Une valeur montrée porte un seul niveau ; deux niveaux ne se combinent pas dans un même chiffre. | T-NIVEAU : un fait dérivé de deux sources de niveaux différents échoue |
| P5 | **Seuls les liens sûrs atteignent l'élève.** Statuts `exact_code` et `valide` seulement. | T-STATUT : la vue de lecture (section 9) ne rend aucun fait relié par un lien `propose` ou `rejete` (S5) |
| P6 | **L'IA lit, elle ne décide pas des liens.** Un lien `valide` porte un relecteur humain nommé et une date. | T-RELECTEUR : `valide` sans relecteur échoue |
| P7 | **Comparaison sur nomenclatures fermées, jamais sur texte libre.** Une règle de rattachement compare des codes ou des libellés appartenant à une liste officielle ; un libellé libre ne crée qu'un lien `propose`. | T-REGLE : toute règle `exact_code` déclare sa nomenclature ; revue de code |
| P8 | **Couches.** Brut jamais modifié (sha au manifeste), normalisé, rattaché ; tout rejouable depuis les bruts et les fichiers de validation du dépôt. | T-REJEU : deux constructions sur les mêmes entrées donnent la même empreinte canonique |
| P9 | **Contrôles qualité bloquants.** Un chiffre qui dérive sans changement de source déclaré bloque la mise en ligne. | T-DERIVE (section 7.4) ; sabotage S7 |
| P10 | **Le millésime, l'horizon et la population voyagent avec la valeur.** Aucun fait sans millésime ; un taux sans population ni dénominateur déclaré (même « inconnu ») échoue. | T-QUALIFICATIFS |
| P11 | **Jamais de donnée nominative.** Aucun nom, prénom, note ou ligne par élève n'entre dans la base, le dépôt ou un relevé. Une liste nominative ne peut donner qu'un compte, marqué `denombre_par_nous`, et seulement selon la décision Q11. | T-NOMINATIF : un relevé dont l'extrait ou un champ contient une ligne par élève échoue (S13) |
| P12 | **Tout libellé montré à l'élève est en langage d'élève**, sans jargon administratif (« parcours », « portée », « millésime », « promotion », « sortants », « cohorte », « EQTP », « granularité »...). Les libellés sont une liste fermée, dans un fichier versionné, **relue par Matteo avant le lot d'affichage** (Matteo, 11263). | T-LIBELLES : un libellé hors de la liste relue, ou qui contient un mot de la liste de jargon, échoue ; la date de relecture de Matteo est dans le fichier |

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
| `lien` | relation entre deux noeuds | `de`, `vers`, `nature` (2.5), `statut`, `regle_id`, `regle_version`, `relu_par`, `relu_le`, `preuve`, `motif` ; v1.5 : `source_id`, la source dont le lien est lu quand le lien est lui-même l'information (compatibilité d'un texte, mention d'une fiche), nulle pour un lien qui ne fait que porter des faits |
| `compatibilite` | la matrice de la section 6 | `indicateur`, `type_formation`, `espace`, `autorise` (1 seulement : ce qui n'y est pas est interdit) |
| `source` (existante, étendue) | deux colonnes de plus | `niveau` (`etat`, `organisme`, `etablissement`) ; `licence_statut` (`ouverte`, `accord_ecrit`, `non_etablie`, `interdite`) : seules `ouverte` et `accord_ecrit` peuvent atteindre l'élève (S15) |

### 2.3 Types de noeuds (liste fermée)

| `type_noeud` | Exemple | Identifiants attendus |
|---|---|---|
| `formation` | psup:31237 (CY Tech Pau, ingénieur bac+5) | `cod_aff_form` ou `ifc`, `uai` |
| `etablissement` | Université de Lille | `uai`, `paysage` |
| `diplome_etablissement` | « Licence Informatique » à l'Université de Lille (grain InserSup) | `sise_diplome` + `paysage` ; ou `mefstat11` + `uai` (InserJeunes) |
| `diplome_national` | BTS SIO, mention de master Informatique | `sise_diplome`, `mefstat11`, mention officielle |
| `filiere` | « BTS, toutes spécialités », « PASS » (grain national) | libellé de la nomenclature |
| `groupe` | « CPGE scientifiques du décile D10 de sélectivité » (SIES NI 25.11) | règle d'appartenance écrite |
| `classe_seconde_annee` | « MP* du lycée Fénelon » : la classe de 2e année de prépa, grain réel des résultats publiés par les lycées (ajout de la confrontation prépas, 11.3) | `uai` + filière de 2e année (MP, MP*, MPI, PC, PC*, PSI, PT, PT*, BCPST, TSI...) |
| `cible` | école (`cible_ecole`), mention de master (`cible_mention_master`), spécialisation santé (`cible_specialisation` : IADE, IBODE...), métier (`cible_metier`, code ROME) | code de la nomenclature de la cible |
| `national` | le noeud « France » des faits nationaux tous types | aucun |
| `domaine` (v1.3, section 16) | secteur SISE « Informatique » (`dom:sise:sect:14`), groupe NSF « Santé » (`dom:nsf:grp:331`), libellé d'élève « Informatique » (`dom:aff:info`) | code de la nomenclature officielle (`attributs_json` : nomenclature, niveau, code, source) ; aucun pour un libellé d'élève |

### 2.4 Un fait, ses qualificatifs (modèle Wikidata, version légère)

`fait_id`, `portee` (un `noeud_id`), `indicateur`, `famille`, `valeur_num` ou `valeur_texte`, `unite`, `horizon_mois`
(6, 12, 18, 24, 30, ou nul), `population` (ex. « sortants diplômés, moins de 30 ans, hors poursuivants » ;
« effectif de la classe, 3/2 seulement »), `denominateur_type` (`effectif_classe`, `candidats`, `repondants`,
`sortants`, `inscrits`, `inconnu`), `effectif` (n au dénominateur, nul si non publié), `millesime` (promotion,
cohorte, session, telle que la source l'écrit), `methode_code` (liste fermée) et `methode_texte`, `source_id`,
`cible` (un `noeud_id` de type `cible`, pour un fait de destination ; nul sinon), `origine` (fichier + ligne, ou
relevé + URL + extrait), `date_releve`, `derive_de` et `formule` (si dérivé, P3),
`statistique` (`mediane`, `moyenne`, `q1`, `q3`, `taux`, `effectif`), `primes` (`avec`, `sans`, `non_dit` : salaires),
l'unité précise pour un salaire (`eur_net_mensuel_eqtp`, `eur_brut_annuel` : InserSup publie un net mensuel médian,
la CTI un brut annuel médian, les écoles souvent un brut annuel moyen), `domaine_portee` (un des 5 domaines, `tous`, ou la discipline de la source : axe domaine, 6.2), `comparateur` (`=`, `>=`, `<=`, `environ` :
« plus de 90 % » n'est pas 90), `periode_debut` et `periode_fin` (cumuls
pluriannuels), `voie_admission` (concours nommé, ou sur dossier), `ligne_regroupement` et `groupe_parent` (une ligne
de total ou de regroupement du publiant, jamais sommée avec ses lignes de détail), `double_comptage_possible` (un même
élève compté dans deux écoles : « aussi admis à »), `denombre_par_nous` (valeur comptée par le releveur sur une liste,
donc un dérivé au sens de P3),
`courant` (1 pour le millésime le plus récent du triplet portée-indicateur-horizon, section 8).

Le niveau n'est pas recopié dans le fait : il vient de `source.niveau` (un seul endroit, P4).

### 2.5 Liens

| `nature` | De vers | Sens (les libellés montrés à l'élève sont en 9.4, règle P12) |
|---|---|---|
| `releve_de` | formation vers `diplome_etablissement`, `etablissement`, `filiere`, `groupe` | « ce chiffre décrit le diplôme dont relève ta formation » |
| `mene_a_observe` | formation, groupe ou filière vers `cible` | une destination mesurée ; le chiffre est un fait de portée `de` et de cible `vers` (2.4), le lien dit seulement que la destination existe et par quelle règle elle a été reconnue |
| `mene_a_reglementaire` | filière ou diplôme national vers `cible` | une suite possible d'après un texte (arrêté, article), sans chiffre ; le fait est un `valeur_texte` citant la référence |
| `compatible_reglementaire` | mention de licence vers mention de master | compatibilité réglementaire, pas un flux observé. v1.5 : source = annexe de l'arrêté du 29/06/2026 (BO ESR n° 29 du 16/07/2026), qui remplace celle de 2017 ; l'open data `fr_esr_mentions_de_licence_vers_master` (04/08/2017) est périmé et n'est plus lu (F0-1, section 17) |
| `alimente` | formation de 1re année de prépa (MPSI, PCSI, MP2I, PTSI, BCPST, TSI) vers `classe_seconde_annee` du même lycée | plusieurs-à-plusieurs : la MPSI alimente MP, MP* et PSI ; la PCSI alimente PC, PC* et PSI. `exact_code` seulement si la voie est dans la table officielle des voies ET si la classe de 2e année existe dans ce lycée (relevé) ; sinon `propose` |

| `sous_domaine_de` (v1.3) | poste officiel vers son parent dans la même nomenclature (secteur vers discipline vers domaine SISE ; groupe vers sous-domaine vers domaine NSF) | hiérarchie officielle, un parent au plus, sans cycle |
| `affiche_comme` (v1.3) | poste officiel vers un libellé d'élève `dom:aff:*` | libellé montré à l'élève (P12), hérité par les postes enfants |
| `rangee_dans` (v1.3) | formation vers un poste officiel | colonne `role` : `principal` (mention, spécialité, diplôme ; deux pour une double licence) ou `secondaire` (parcours, option, majeure) ; `ordre` = rang |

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
(167 + 20 ; écart de 1 non expliqué, à lire à l'étape 3). **Les 19 fiches d'écoles rattachées sont toutes des
bachelors (bac+3) qui portent l'insertion du diplôme d'ingénieur de l'école** [C13] : erreur de niveau servie
aujourd'hui, signalée à Jarvis le 02/10 (section 13).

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
| ecole_ingenieur | diplômes d'ingénieur accrédités (titre et spécialité) | arrêté annuel de la CTI (11/12/2025) | **aucune clé** : « Formation d'ingénieur Bac + 5 », « Formation Bac + 3 » [C2] ; seul le sous-type (cycle ou bachelor) se lit sur `type_libelle` | InserSup `diplome` par école, et la ligne « Tout diplôme d'ingénieur » | cycle d'ingénieur : fait d'école (« Tout diplôme ») par la clé (UAI, Paysage), `exact_code` ; fait de diplôme seulement par table relue (`propose` puis `valide`) ; bachelor : aucun fait InserSup d'ingénieur, jamais (S16) |
| ifsi | diplôme d'État d'infirmier (un seul) | arrêté du 31/07/2009 et du 20/02/2026 | aucune clé utile (un seul diplôme) | aucune source d'insertion par institut | `releve_de` vers `diplome_national` DEI par le type ; suites réglementaires |
| diplome_sante | diplômes d'État et certificats de capacité par profession | code de la santé publique ; arrêtés par profession | `type_libelle` (« D.E Ergothérapeute »...) | aucune source d'insertion par institut | `releve_de` vers `diplome_national` de la profession, `exact_code` sur la liste fermée des professions |
| titre_pro, autre (apprentissage) | titres RNCP | France compétences (RNCP) | libellé seulement | InserJeunes CFA : grain CFA x formation (Jarvis) ; notre corpus CFA n'a pas de clé de formation [E-M6] | `propose` seulement ; aucune source dans le dépôt |
| cible école | écoles d'ingénieurs, ENS, écoles vétérinaires | arrêté CTI ; SCEI ; Paysage | - | relevés des lycées (libellés d'écoles libres) | `propose` jusqu'à relecture ; jamais de lien sur un nom d'école libre |
| cible spécialisation santé | IADE, IBODE, puériculture, IPA, cadre de santé | arrêtés cités par Jarvis (B9 à B13) | - | textes | `mene_a_reglementaire`, `exact_code` par le texte |
| cible métier | ROME 4.0 | France Travail | - | brut absent du dépôt [E-M8] | hors du premier lot |

## 5. Rattachement : l'entonnoir

1. **Blocage** : même établissement (UAI pour InserJeunes ; **Paysage actuel** pour InserSup et MonMaster, l'UAI en
   contrôle ; clé (UAI, Paysage) pour les écoles d'ingénieurs) **et** même niveau, même domaine large (6.2) et même
   espace (scolaire ou apprentissage). Aucune comparaison hors bloc. Plusieurs lignes candidates après la clé fine :
   `propose`, rien n'est montré (on refuse plutôt que de choisir).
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

## 6. Matrice de compatibilité : niveau x domaine

Un fait n'atteint une fiche que si **les deux axes** concordent (P1). La section 6.1 dit, par indicateur, quels
niveaux (types de formation) il peut atteindre ; la section 6.2 dit comment le domaine doit concorder. Les deux tables
sont dans la base (`compatibilite` pour le niveau, `compatibilite_domaine` pour le domaine) et contrôlées à la
construction.

### 6.1 Axe niveau

Une ligne = un indicateur (ou une famille d'indicateurs d'une même source). Une croix = le fait peut atteindre ce type
de formation. **Tout ce qui n'est pas coché est rejeté par construction.** La colonne « portée » dit le noeud auquel
le fait appartient.

| Indicateur (source, niveau) | Portée | bts | but | lic. | las | pass | cpge | cupge | ingé | ifsi | d.santé | master | titre/autre (app.) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| emploi, poursuite, salaire InserJeunes lycée (État) | diplome_etablissement (UAI x MEFSTAT11) | x (scolaire) | | | | | | | | | | | |
| emploi, poursuite InserJeunes CFA (État) | diplome_etablissement (UAI CFA x code apprentissage) | x (app.) | x (app., à vérifier) | | | | | | | | | | x (app., à vérifier) |
| emploi salarié FR, stable, salaire, poursuivants InserSup « BUT » (État) | diplome_etablissement | | x | | | | | | | | | | |
| idem InserSup « Licence générale » (État) | diplome_etablissement | | | x | | | | | | | | | |
| idem InserSup « Diplôme d'ingénieurs », par diplôme (État) | diplome_etablissement | | | | | | | | x (`ingenieur_cycle` seulement) | | | | |
| idem InserSup « Tout diplôme d'ingénieur » de l'école (État) | etablissement (école, tous diplômes) | | | | | | | | x (`ingenieur_cycle` seulement) | | | | |
| idem InserSup « Master LMD » (État) | diplome_etablissement (mention) | | | | | | | | | | | x | |
| réussite SIES par filière, pages Parcoursup (État) | filiere | x | x | x | à vérifier (grain non établi) | x | x | | | | | | |
| passage en MMOPK (SIES NF 31, État) | filiere PASS ou LAS | | | | x | x | | | | | | | |
| capacités MMOPK par université (établissement) | etablissement | | | | x | x | | | | | | | |
| devenir après CPGE par voie et décile (SIES NI 25.11, État) | groupe | | | | | | x (voies scientifiques) | | | | | | |
| intégrations publiées par le lycée (établissement) | `classe_seconde_annee` (CPGE) ou formation (CUPGE), `mene_a_observe` vers cible école ; atteint la fiche de 1re année par `alimente` | | | | | | x | x | | | | | |
| insertion certifiée CTI (organisme) | diplome_etablissement | | | | | | | | suspendu : licence `interdite` sans accord écrit (Q12) | | | | |
| stats publiées par l'école (établissement) | etablissement ou formation, selon ce que dit la page | | | | | | | | x (sous-type nommé par la page) | | | | |
| suites réglementaires IDE (IADE, IBODE, puériculture, IPA, cadre de santé) (État) | diplome_national DEI, `mene_a_reglementaire` | | | | | | | | | x | | | |
| suites réglementaires par profession paramédicale (État) | diplome_national de la profession | | | | | | | | | | x | | |
| accès à une profession réglementée par un diplôme non paramédical (ex. BTS Diététique et nutrition vers le titre de diététicien) (État) | diplome_national, `mene_a_reglementaire` | x (spécialité nommée) | x (spécialité nommée) | | | | | | | | | | |
| réussite au diplôme publiée par l'institut (établissement) | formation | | | | | | | | | x | x | | |
| insertion publiée par l'institut (établissement) | formation | | | | | | | | | x | x | | |
| enquête régionale d'insertion par diplôme (organisme, ex. GREF Bretagne) | groupe (diplôme x région) | | | | | | | | | x | x | | |
| réussite et places publiées par l'université pour PASS ou LAS (établissement) | diplome_etablissement (voie x université) | | | | x | x | | | | | | | |
| compatibilité licence vers master, annexe 2026 (État) | diplome_national mention, `compatible_reglementaire` | | | x | | | | | | | | | |
| origine des admis MonMaster (État, déjà dans la base) | formation | | | | | | | | | | | x | |
| texte « Poursuite d'études » de la page Parcoursup (établissement) | formation | selon Q1 | selon Q1 | selon Q1 | selon Q1 | selon Q1 | selon Q1 | selon Q1 | selon Q1 | selon Q1 | selon Q1 | | selon Q1 |

Règles qui complètent l'axe niveau :
- **Le type de la source doit correspondre au type de la fiche** : une ligne InserSup de type « Licence
  professionnelle » ne peut atteindre aucune fiche de la base (aucun type `licence_pro` aujourd'hui) ; une ligne
  « Licence générale » ne peut atteindre une LAS (décision B-1 de Matteo, `results/donnee_etape_b/RAPPORT.md`,
  l.181-185).
- **Une case cochée n'autorise que des liens `exact_code` ou `valide`** (P5). Une case « à vérifier » vaut **non**
  tant que la vérification n'est pas écrite dans ce contrat.
- **L'axe niveau ne suffit jamais** : un master de santé publique et un master d'informatique sont tous deux du
  niveau `master`. C'est l'axe domaine (6.2) qui les sépare.

### 6.2 Axe domaine

**Ce que vaut `formation.domaine` aujourd'hui** [C12] : rempli pour 3 945 fiches sur 3 945, mais **5 valeurs
seulement** (informatique 1 595, santé 1 512, sciences fondamentales 730, cyber 64, data et IA 44). Origine : 3 295
fiches par une règle de la table A (`data/reference/domaines_parcoursup.csv`, 17 règles employées, la première qui
s'applique gagne), 480 masters par le secteur disciplinaire MonMaster, et **170 par héritage du corpus historique**
(`anterieur`), jamais relus : 111 BTS, 30 BUT, 16 `autre`, 13 licences ; 167 classés santé, 3 data et IA. C'est un axe
**large** : « santé » réunit des IFSI, des BTS Diététique et des LAS à majeure Droit (règle S02 : une LAS est
classée santé quelle que soit sa majeure) ; « informatique » réunit SIO, CIEL et MIAGE. Il suffit pour arrêter une
erreur grossière, pas pour décider d'un lien.

D'où deux étages, tous deux obligatoires :
- **étage large, condition nécessaire** : chaque fait porte un `domaine_portee`, soit un des 5 domaines, soit `tous`
  (fait déclaré valable pour tous les domaines d'un niveau, ex. « réussite en BTS toutes spécialités »), soit la
  discipline de sa source. La table `compatibilite_domaine` dit quelles disciplines de source (InserSup
  `discipli_lib`, `sectdis_lib` ; secteurs MonMaster ; famille de diplômes d'État) concordent avec quel domaine de la
  base. Une discipline qui ne concorde pas arrête le lien (alarme de discipline, bloquante jusqu'à relecture). Un fait
  `tous` est montré avec ce libellé (« pour l'ensemble des BTS, toutes spécialités »), jamais comme un fait du domaine
  de la fiche. Cette table est à écrire au premier lot ; elle n'existe pas dans le dépôt ;
- **étage fin, seul créateur de lien** : la mention, la spécialité ou la voie officielle (section 4). Un lien
  `exact_code` exige l'égalité de la clé de la fiche et de celle du noeud, contrôlée à la construction et pas
  seulement par la règle qui a créé le lien (T-COHERENCE).

**Amendement v1.2 (03/10/2026, à valider par Matteo) : étage large au grain de la mention.**
- *Mesure qui l'impose* (Légifrance, 02/10, relevés et sha dans `data/reference/debouches/sources/`) : l'arrêté du
  22/01/2014 fixant la nomenclature des mentions de licence ne range pas les mentions par domaine (liste à plat de
  50 mentions, version modifiée le 11/12/2025 comme version initiale) ; l'arrêté cadre national du même jour fixe
  4 domaines et précise : « Une architecture différente des domaines peut être proposée pour traduire, au niveau d'un
  établissement ou d'un site, la déclinaison de la stratégie en matière d'offre de formation. » Le domaine d'une
  mention se fixe à l'accréditation ; la seule source publiée de ce domaine pour une mention dans un établissement est
  SISE, donc la ligne InserSup elle-même : aucune comparaison indépendante n'est possible.
- *Règle* : étage large = domaine de la portée du fait. Pour un fait au grain de la mention ou de la spécialité
  accréditée (InserSup « Licence générale » et « BUT », plus tard les masters), ce domaine est fixé par l'accréditation
  de l'établissement et n'est publié que par la source elle-même : il est gardé par l'égalité de mention sur la
  nomenclature, au même établissement (T-COHERENCE, liens `exact_code` ET `valide`), jamais comparé au domaine de la
  fiche, qui décrit son parcours. Pour un fait de portée filière, nationale, groupe ou établissement, l'étage large
  reste comparé à `formation.domaine` (T-DOMAINE). Les faits InserJeunes gardent leur alarme de domaine supposé.
- *Garde-fous maintenus* : la contrainte de niveau (P1, T-MATRICE) reste entière ; l'égalité de mention se fait au
  même établissement (Paysage pour InserSup, UAI pour InserJeunes) ; une mention hors de la liste nationale générique
  (mention spécifique) est listée à chaque construction, sans blocage.
- *Ce qu'il autorise qui était refusé* : une licence rangée « informatique » par son parcours (ex. psup:35342,
  « Economie et gestion - Informatique ») reçoit le chiffre InserSup de sa mention Économie et gestion, tous parcours
  (Q4). *Ce qui reste impossible* : un chiffre de santé sur un master d'informatique (niveau et mention différents),
  une ligne d'une mention sur une fiche d'une autre mention, même relue « valide » (sabotages S1 bis et
  `mention_relue_a_tort`, rougis par T-COHERENCE), et une ligne DEG sur une mention ALL (`mention_autre_domaine`).

**v1.5 (04/10/2026) : les masters ne sont PAS passés au grain de la mention pour l'étage large.** Un fait InserSup
« Master LMD » reçoit l'égalité de mention au même établissement (T-COHERENCE, liens `valide` compris, type ajouté à
`TYPES_COHERENCE` dans `src/collect/graphe_debouches.py`) ET reste sous T-DOMAINE : aucun relâchement. Mesure du 04/10
sur la base F1 : 30 des 172 rattachements de masters de maths seraient refusés par T-DOMAINE une fois la règle
validée, faute de concordance écrite pour deux disciplines de source : « Mathématiques appliquées et sciences sociales »
(16 masters MIASHS, domaine de la base `sciences_fondamentales`) et « Mathématique et informatique » (14 masters,
Calcul haute performance et Traitement du signal, domaine `informatique`). Les deux lignes de `compatibilite_domaine`
sont la question F1-1 posée à Matteo ; tant qu'elles manquent, valider la règle arrête la construction (refus fermé,
test `test_masters_valides_gardent_t_domaine`).

Trois conséquences :
- un fait n'atteint une fiche que si niveau, domaine large et clé fine concordent ;
- les 170 domaines hérités sont relus avant que leurs fiches ne reçoivent un fait (ils deviennent une règle de la
  table A ou sont corrigés) ;
- une LAS reste du domaine santé pour l'accès aux études de santé ; sa majeure (Droit, Biologie...) n'est jamais un
  domaine qui lui ouvre des faits de licence (cohérent avec la décision B-1, Q6).

## 7. Preuves et contrôles

### 7.1 Jeu de liens vérifiés à la main

- Par type et par source, **30 liens `exact_code` tirés au hasard (graine écrite), ou tous s'il y en a moins**, relus
  contre la source (ligne, page) avant le premier affichage du lot ; **tirage stratifié par domaine large** (6.2) dès
  qu'un type en couvre plusieurs (leçon du contrôle masters : 50 liens corrects ne disaient rien hors de leurs 7
  mentions) ; la précision se cite sur les **liens distincts**, pas sur les fiches ; le **rappel** (fiches restées sans
  lien alors qu'une ligne existait) se mesure sur un tirage des non rattachés. Critère : 0 erreur ; une erreur arrête le lot et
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
| S1 bis | un fait InserSup d'une mention de santé relié par un lien `exact_code` à un master Informatique du même établissement | axe domaine : clé fine et alarme de discipline (6.2) |
| S1 ter | un fait d'un domaine `informatique` relié à une fiche `sante` du même niveau par un lien `valide` (relu à tort) | axe domaine, étage large (6.2) : même un lien relu ne passe pas. v1.2 : hors grain de la mention, rougi par T-DOMAINE ; au grain de la mention, rougi par T-COHERENCE (égalité de mention exigée aussi des liens `valide`) |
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
| S13 | un relevé qui porte une ligne nominative (prénom et école) | P11 |
| S14 | une ligne de regroupement sommée avec ses lignes de détail, ou deux lignes `double_comptage_possible` additionnées | regroupements (2.4) |
| S15 | un fait d'une source dont `licence_statut` est `non_etablie` ou `interdite` exposé par la vue de lecture | licence des sources |
| S16 | un fait InserSup « Diplôme d'ingénieurs » relié à un bachelor (bac+3) de la même école | sous-types (section 0) |
| S17 | une valeur d'une open data d'État entrée par un relevé au lieu de son fichier | origine (P3) |
| S5 et S6 étendus (v1.5, `fil_statut`, `fil_relecteur`) | la vue `lien_lu` rend un lien `propose` ; une compatibilité passée `valide` sans relecteur | statut (P5), relecteur (P6) |
| S15 étendu (v1.5, `fil_licence`) | la source de l'annexe passée « non établie » et rendue par `lien_lu` | licence des sources |
| S18 (v1.5, `fil_hors_texte`) | une compatibilité absente du texte (licence Mathématiques vers master Droit public), posée `exact_code` | le texte seul crée une compatibilité (17.2) |
| S19 (v1.5, `fil_relu_sans_regle`) | un rattachement d'insertion de master dont le statut ou le relecteur ne vient pas de la ligne de sa règle (v1.5 : écrit quand la règle était `propose` ; elle est `valide` depuis 11360, le sabotage remplace alors le relecteur) | validation par règle (17.4) |
| S20 (v1.5, `fil_niveau`) | un master relié à une mention de licence | niveaux du fil (17.3) |

### 7.4 Contrôles bloquants à la construction

Matrice des deux axes (niveau, domaine large, clé fine au lien), alarme de discipline, portée, statut, relecteur, qualificatifs, origine,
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

### 9.4 Libellés montrés à l'élève (proposition, règle P12)

En langage d'élève, sans jargon administratif. Liste à relire par Matteo avant le lot d'affichage (P12) ; les crochets
sont remplis par le code, jamais rédigés par le modèle.

| Ce qu'on montre | Libellé proposé |
|---|---|
| chiffre de niveau `etat` | « Chiffre officiel du ministère » |
| chiffre de niveau `organisme` | « Chiffre publié par [nom de l'organisme] » |
| chiffre de niveau `etablissement` | « Chiffre publié par l'établissement lui-même (page consultée le [date]) », avec le lien |
| fait de la formation elle-même | (rien de plus : c'est la fiche) |
| fait d'une licence ou d'un BUT pour toute l'université | « Ce chiffre concerne l'ensemble des diplômés de la licence [Mention] de [université], tous sites confondus. » (BUT : « du BUT [spécialité] ») |
| fait d'un master pour toute la mention (Matteo, 11263) | « Ce chiffre concerne l'ensemble des diplômés du master [Mention] de [université], toutes spécialités confondues. » |
| fait d'une école d'ingénieurs entière | « Ce chiffre concerne l'ensemble des diplômés ingénieurs de [école]. » |
| fait d'un groupe de prépas | « Ce chiffre décrit les prépas [voie] aussi sélectives que celle-ci, en France ; il ne décrit pas cette prépa en particulier. » |
| fait national d'une filière | « Ce chiffre concerne l'ensemble des [BTS, PASS...] en France, pas cette formation en particulier. » |
| année | « diplômés en [année] » (jamais « promotion » ni « millésime ») ; deux années réunies : « diplômés en [année] et [année] » |
| horizon | « [12] mois après le diplôme » |
| taux d'emploi InserSup | « [x] % sont en emploi salarié en France, [12] mois après le diplôme » |
| part de ceux qui cherchent un emploi | « Sur [M] diplômés, [N] sont entrés dans la vie active ; les autres ont continué leurs études. » |
| salaire médian | « Salaire net médian : [x] euros par mois (la moitié gagne plus, la moitié moins) » |
| donnée ancienne (8) | « Chiffre de [année] : il est ancien. » |
| aucun chiffre | « Pas de chiffre officiel publié pour cette formation. » (avec la raison en clair si elle aide) |
| suite prévue par les textes | « Après ce diplôme, il est possible de devenir [métier ou spécialisation], sous conditions : [conditions]. » avec le texte en lien |
| compatibilité licence vers master (v1.5, F0-3, Matteo 11355) | « La licence [Mention] fait partie des licences que le ministère juge compatibles avec le master [Mention] (liste officielle 2026). Ce n'est pas un relevé de ce que font les diplômés. » L'ancien libellé (« permet de candidater ») allait au-delà du texte : la liste sert au rectorat pour proposer un master à un diplômé sans admission (art. 1), et des propositions hors liste sont possibles (art. 2). |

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
  `diplome_national` mention (compatibilités vers les mentions de master, annexe 2026, section 17).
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
- Règle (11.5) : clé `id_paysage_actuel` et mention ; UAI en contrôle ; refus si plusieurs lignes ; contrôle de la
  population diplômée ; précision mesurée 50 sur 50, borne basse 91,2 % sur 40 liens distincts, sur 7 mentions
  seulement.
- Pièges : grain mention et pas parcours (Q4) ; mentions sans accents dans la base (dette du tableau) ; 27 masters
  sans correspondance [C4].

### 10.5 CPGE (485) et CUPGE (14)
- Noeuds : formation (1re année), `classe_seconde_annee` (MP*, PC*, PSI... du même lycée, reliée par `alimente`),
  `groupe` (voie x décile de sélectivité, règle sur le taux d'accès Parcoursup), cibles écoles.
- Faits : devenir national par voie et par décile (État) ; intégrations publiées par le lycée (établissement), portée
  `classe_seconde_annee`, en `mene_a_observe` vers des cibles écoles ; indicateurs fermés `integres`, `admis`,
  `classes`, `admissibles`, `propose`, `choix_final`, `redoublent_5_2`, `demissionnaires`, `reorientation` (11.3).
- Pièges : aucun devenir par lycée en source publique (Jarvis 2.2) ; relevés de lycées non comparables (dénominateur,
  admis ou intégrés, 3/2 et 5/2, regroupements d'écoles propres au lycée, doubles comptes) : jamais de classement,
  jamais de somme, jamais de comparaison ; listes nominatives jamais reprises (P11, Q11) ; la décile se calcule sur la
  session de la note SIES (2019), pas sur la session courante (**supposé** : méthode à confirmer) ; la session
  Parcoursup d'entrée précède de deux ans les résultats de la même cohorte.

### 10.6 Écoles d'ingénieurs (40 dans la base : 10 cycles, 30 bachelors ; 585 lignes Parcoursup 2025 [E-M5])
- Noeuds : formation (sous-type `ingenieur_cycle` ou `bachelor_ecole`), `diplome_etablissement` (diplôme d'ingénieur x
  école), `etablissement` (école, clé UAI et Paysage).
- Faits : InserSup ingénieurs (État), par diplôme et pour l'école entière (« Tout diplôme ») ; données certifiées CTI
  (organisme, `interdite` sans accord écrit, Q12) ; stats d'école (établissement, salaire qualifié : statistique,
  primes, unité).
- Pièges : aucune clé de diplôme sur la fiche [C2] ; **les 19 bachelors qui portent aujourd'hui l'insertion du
  diplôme d'ingénieur** [C13] ; clé UAI seule ou Paysage seul insuffisante (11.4) ; définitions d'insertion
  divergentes entre InserSup, CTI, CGE et les écoles (Jarvis 3.5) : ne jamais comparer ; sortants minoritaires
  (Polytechnique) ; post-prépa hors Parcoursup (Q3).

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
il ne juge pas l'exactitude des valeurs). Les 4 confrontations sont faites (v1.0).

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

### 11.3 Prépas (rendue le 02/10 : `prepas-etude.md`, 179 faits de 30 prépas, fiche exemple Fénelon)

Comptes [K] : 179 relevés, 0 sans UAI, 19 sans extrait (pages lues par résumé, marquées « NON VERBATIM »), 6
indicateurs dont 11 relevés « autre:... » (redoublent en 5/2, choix final, intégrés sur dossier) ; 160 « intégrés ».
Jarvis a contre-vérifié en texte brut (pdftotext) une ligne Fénelon MP* 2025 : « 1 à Polytechnique (aussi admis à ENS
Ulm) » est littéralement dans le PDF.

Entre sans forcer : niveau établissement, extrait, URL, date ; `mene_a_observe` vers des cibles écoles ; le zéro
explicite (« 0 intégration » aux écoles de physique-chimie, Fénelon BCPST) est un fait, distinct de « non listé » ;
la fiche Fénelon s'affiche exactement comme le contrat le prévoit (pas de total, pas de pourcentage sans effectif, pas
de comparaison).

Ce qui force, et l'amendement :
1. **Le grain des résultats n'est pas la fiche** : les lycées publient par classe de 2e année (MP*, PC*, PSI, BCPST2),
   la fiche Parcoursup est la 1re année (MPSI, PCSI, MP2I). Le premier relevé dit « Lycée Henri-IV (Paris) - MP* ».
   Amendement : noeud `classe_seconde_annee` et lien `alimente`, plusieurs-à-plusieurs (2.3, 2.5).
2. **Tableaux nominatifs** (Douai, Dautet, Joffre PC, Fabert : prénoms, parfois notes de bac). Amendement : principe
   P11, sabotage S13, question Q11 ; un compte tiré d'une liste est un dérivé `denombre_par_nous`.
3. **Regroupements et doubles comptes** : « avec Centrale depuis 2019 » (ESTP et Arts et Métiers rangés avec
   Centrale), « aussi admis à », démissionnaires, totaux qui ne somment pas (Loritz 99 %, Dupuy 377 contre 384).
   Amendement : `ligne_regroupement`, `groupe_parent`, `double_comptage_possible`, sabotage S14 (jamais de somme) ;
   un regroupement propre au lycée n'est pas une nomenclature de cible : la cible reste son libellé brut, lien
   `propose`.
4. **Qualificatifs absents du format** : année de concours ou de rentrée, cumuls pluriannuels (Cannes 2016-2025),
   « plus de 90 % », sur dossier ou par concours, 5/2 inclus ou non. Amendement : `periode_debut`, `periode_fin`,
   `comparateur`, `voie_admission`, `population` (2.4, annexe A).
5. **Lecture sur image** : une partie des 160 extraits sont lus visuellement (Stanislas Paris, Loritz, Guérin) ; S11
   ne peut pas les retrouver dans un texte. Ils restent `propose` jusqu'à relecture humaine sur l'image archivée
   (annexe A, règle déjà écrite).

### 11.4 Écoles d'ingénieurs (rendue le 02/10 : `ecoles-ingenieurs-etude.md`, 20 écoles, fiche exemple INSA Lyon informatique)

Comptes [K] : le fichier porte 104 relevés (l'étude en annonce 107 ; écart non expliqué, à lire avec Jarvis), 4 sans
UAI, 83 sans extrait, **32 indicateurs distincts**, dont 8 variantes de salaire qui codent la statistique et les
primes dans le nom (« salaire_annuel_brut_moyen_primes_comprises »...).

Entre sans forcer : trois niveaux côte à côte sans fusion (9.1), exactement la fiche INSA Lyon de l'étude ; écarts
entre niveaux explicables par les définitions (InserSup 75,45 % contre CTI 92 sur 94 répondants pour INSA Lyon
informatique) ; InserSup présent pour 20 écoles sur 20.

Ce qui force, et l'amendement :
1. **CTI** : les mentions légales du site interdisent de « collecter et d'utiliser les informations disponibles sur le
   site à des fins commerciales » (relu en brut par Jarvis). Amendement : colonne `source.licence_statut`, sabotage
   S15 ; la CTI est `interdite` sans accord écrit (Q12).
2. **Bachelors et cycles d'ingénieur au même UAI** (INSA Lyon : 3 formations d'ingénieur et 2 bac+3 ; EFREI 7
   formations d'ingénieur plus bachelors et BTS) : un bac+3 recevrait l'insertion d'un ingénieur. Amendement :
   sous-types `ingenieur_cycle` et `bachelor_ecole` (section 0), sabotage S16.
3. **Lignes « Tout diplôme d'ingénieur »** d'InserSup : c'est un fait valide de l'école entière. Je l'avais écarté
   comme « pas un diplôme » ; c'est un fait de portée `etablissement` (école, tous diplômes), plus général que le
   diplôme et donc pris après lui (9.1). Il couvre les écoles à plusieurs diplômes sans table, avec le libellé « pour
   l'ensemble des diplômes d'ingénieur de l'école ».
4. **Clé composite** : un UAI porte plusieurs Paysage (Centrale Lyon et ENISE), un Paysage plusieurs UAI (EPF, CY),
   et des doublons de série (EPF promo 2023 : deux lignes « Tout diplôme » pour le même Paysage). Amendement : clé
   (UAI, Paysage), jamais l'un seul, pour les écoles ; deux lignes pour une même clé et une même promo ne se somment
   pas, elles rendent le lien `propose`. ESTP et CY Tech ne sont pas rattachables par l'UAI Parcoursup : table relue.
5. **Salaires incomparables** : net mensuel médian (InserSup, et seulement jusqu'à la promo 2022), brut annuel médian
   (CTI), brut annuel moyen avec ou sans primes (écoles). Amendement : `statistique`, `primes`, unité précise (2.4) ;
   la liste fermée d'indicateurs a un seul « salaire », qualifié.
6. **Sortants minoritaires** : Polytechnique, 22 sortants pour 521 poursuivants ; le taux d'emploi InserSup (54,55 %)
   ne décrit pas la promotion. Amendement : un taux d'emploi se montre toujours avec la part des sortants dans les
   diplômés ; sous un seuil de sortants (proposé : 20, celui de diffusion d'InserSup), il ne se montre pas (Q9).
7. **Valeurs d'État relayées par un relevé** : 63 valeurs InserSup sont passées par l'outil de lecture de l'agent.
   Amendement : P3, une open data d'État entre par son fichier, jamais par un relevé (S17).

### 11.5 Contrôle des 50 masters (rendu le 02/10 : `masters_controle_50.csv` et `.md`)

Échantillon tiré par graine écrite (`docs/debouches/mesures/masters_exploratoire.py`, graine 20261002) dans les 453
rattachements exploratoires (`masters_exploratoire.csv`), relu sur les API officielles (MonMaster, référentiel des
établissements, InserSup) par l'agent de Jarvis ; une ligne rejouée au hasard par Jarvis (Cnam, AMNJ : 25 sortants,
52,0 %, identique).

Comptes [K] : **50 corrects sur 50**, 50 valeurs relues identiques à l'échantillon, **40 liens distincts**
(établissement, mention : plusieurs parcours partagent la ligne de leur mention), **7 mentions** seulement. Intervalle de
Wilson à 95 % : [92,9 % ; 100 %] sur 50, **[91,2 % ; 100 %] sur les 40 liens distincts, la borne à citer** (les 50 ne
sont pas indépendants).

Entre sans forcer : le grain mention x établissement (un code SISE par mention, jamais le parcours) ; les fusions
d'établissements passent par l'identifiant Paysage actuel (Université de Toulouse, décret 2024-1156 ; Marie et Louis
Pasteur ; Bourgogne Europe).

Ce qui durcit la règle (amendements, section 5 et 10.4) :
1. **Clé : `id_paysage_actuel`**, l'UAI en contrôle seulement (Cnam : UAI différents, même Paysage, la ligne Enjmin
   Angoulême est le lieu du parcours) ;
2. **refuser plutôt que choisir** : plusieurs lignes InserSup possibles pour la promo retenue (même Paysage actuel,
   même libellé) rendent le lien `propose` et rien n'est montré (cas INSA Hauts-de-France et UPHF à valeurs
   identiques) ;
3. **contrôle de la population diplômée** : si le rapport diplômés sur sortants « ensemble » de la promo retenue
   s'effondre par rapport aux promos précédentes (Paris-Saclay informatique 132 contre 293 ; AMU MAS 29 contre 47 ;
   seuil proposé par l'étude : 70 %, **supposé**), on le signale et on retombe sur la dernière promo complète. Notre
   brut du dépôt ne porte que `obtention_diplome = diplômé` [E-M6] : ce contrôle exige un extrait plus large, à
   prévoir au premier lot ;
4. **libellé** (retouché par Matteo, 11263, règle P12) : « Ce chiffre concerne l'ensemble des diplômés du master
   [Mention] de [université], toutes spécialités confondues », avec l'année des diplômés (deux années quand elles sont
   réunies, 7 lignes de l'échantillon) ; rien si la source ne diffuse pas le taux (2 liens de l'échantillon).

Limites, écrites : 7 mentions de sciences et technologies ; la précision n'est **pas établie** pour la santé, le
droit, les mentions co-accréditées, les grands établissements ; le **rappel** (les 27 masters sans rattachement) n'est
pas mesuré. D'où la règle de 7.1 : **tirage stratifié par domaine** au premier lot de chaque type.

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
  BTS au même nom) ; **`rejete`** pour les 19 bachelors d'écoles d'ingénieurs qui portent l'insertion du diplôme
  d'ingénieur [C13] (erreur de niveau ; à corriger avant la migration si Matteo choisit le correctif immédiat signalé
  le 02/10) ; `propose`, donc **plus montrés** jusqu'à relecture, pour les 15 doubles licences qui montrent
  l'insertion d'une seule mention [C11]. Ce sont les seuls changements visibles de la migration (34 fiches), listés
  dans son rapport (Q8).
- Gestes de prod (sur go) : la base change de sha, donc `ATTENDU["base_sha256"]` dans `src/api/v2.py`,
  `docs/prod/empreintes_attendues.json`, et l'envoi sur le volume. `src/v2/` n'est pas touché à l'étape 3 si la vue
  est lue par `src/base_c/` (à confirmer au plan de l'étape 3).

## 14. Questions pour Matteo, avec recommandation

**Validées par Matteo le 02/10/2026 (11263) : toutes les recommandations sont retenues**, avec trois retouches écrites
dans les lignes concernées (Q4 : libellé ; Q11 : reportée avec son déclencheur ; Q12 : validée, et Q12 bis ajoutée).

| N° | Question | Recommandation |
|---|---|---|
| Q1 | Les textes « Poursuite d'études » et « Débouchés professionnels » des pages Parcoursup (3 192 pages) : que montrer ? Jarvis a lu les mentions légales de Parcoursup (21/01/2026) : les contenus des partenaires (les établissements) relèvent de leurs propres conditions, **pas** de la Licence Ouverte. Point juridique non tranché (aucun avis d'avocat). | **(c) puis (a)** : en tirer des faits structurés (« poursuite possible en [cible] », niveau établissement, avec le lien de la fiche), sans reproduire le texte ; à défaut, le lien vers la section de la fiche officielle. Pas de reproduction en masse. L'extrait court cité (b) seulement après avis juridique. Les taux SIES de ces pages sont des données publiques : utilisables. |
| Q2 | Le devenir national par voie et décile de sélectivité (SIES NI 25.11) comme repère « pour les prépas de ce niveau » ? | **Oui**, en portée `groupe`, libellé « pas pour cette prépa », cohorte 2019 affichée, et seulement si la méthode de décile est reproduite à l'identique de la note (sinon on ne montre que le chiffre par voie). |
| Q3 | Écoles d'ingénieurs post-bac et post-prépa : tu as dit qu'elles entrent dans le focus (11234). Confirmes-tu le périmètre (les 545 lignes Parcoursup hors base, classées ingénierie industrielle, et les écoles post-prépa hors Parcoursup) et l'ordre : un lot à part, après le socle ? | **Oui, lot à part**, en deux temps : d'abord les écoles post-bac de Parcoursup (inventaire mesuré : 585 lignes, 242 UAI), ensuite les post-prépa (hors Parcoursup, inventaire à construire depuis l'arrêté CTI). |
| Q4 | Masters : un chiffre au grain mention x établissement, montré pour toute la mention ? | **Oui**, c'est le grain de la source (InserSup) ; jamais présenté comme le chiffre du parcours. **Décision de Matteo (11263)** : oui, avec le libellé « Ce chiffre concerne l'ensemble des diplômés du master [Mention] de [université], toutes spécialités confondues » (9.4) ; « tous parcours » est du jargon (P12). |
| Q5 | Seuil d'effectif sous lequel un chiffre « selon l'établissement » ne se montre pas ? | **20**, le seuil de diffusion d'InserSup (vérifié par Jarvis, 2.1) et d'InserJeunes (relevé de seconde main, 2.2) : même exigence pour une donnée déclarée que pour une donnée publique ; sous 20, on montre le relevé sans pourcentage (« 3 élèves sur 12 ont intégré... »), ou rien. |
| Q6 | LAS : garde-t-on la décision B-1 (pas d'insertion de la licence de la majeure) ? | **Oui** : la LAS sert à l'accès santé ; la majeure se lit sur la fiche de la licence correspondante, pas sur la LAS. |
| Q7 | BTS rénovés (CIEL, Biologie médicale : 305 fiches [C8]) : montrer l'insertion du diplôme qu'ils remplacent ? | **Oui, sous condition** : filiation lue dans la nomenclature officielle (BCN, à verser au dépôt), lien `valide`, libellé « chiffres de l'ancien BTS [nom], remplacé en [année] ». Sans la BCN, rien. |
| Q8 (décidée) | **Décision de Matteo (11277, 02/10, « ok recos ») sur les 20 liens mis à relire par le socle** : les 15 doubles diplômes en `rejete` (« la ligne InserSup ne décrit qu'une des deux formations du double diplôme » ; à l'écran, pas de chiffre officiel pour ce double diplôme, sans avertissement ni chiffre de l'une des mentions) ; les 5 licences simples en `valide` (chiffre de la mention, tous parcours, Q4), avec l'amendement P1 bis v1.2 plutôt qu'une correction de leur domaine (6.2). | Question d'origine ci-dessous. |
| Q8 | 19 bachelors d'écoles d'ingénieurs montrent aujourd'hui l'insertion du diplôme d'ingénieur de leur école [C13], et 15 doubles licences celle d'une seule de leurs mentions [C11]. Corrige-t-on les 19 tout de suite (hors chantier, geste de prod) ou à la migration ? Et les 15 ? | **Les 19 tout de suite** : c'est une erreur de fait servie (un bac+3 présenté avec le taux d'emploi d'un bac+5) ; correctif de B-1, petite reconstruction, sur ton go. **Les 15 relues avant la migration** : une insertion d'une seule mention devient `rejete`, sinon `valide` avec le libellé de la mention. |
| Q9 | Quels horizons montrer, lequel par défaut, par type ? Et quand un taux d'emploi ne décrit qu'une petite part de la promotion (Polytechnique : 22 sortants pour 521 poursuivants, 11.4) ? Mesure [C6] : InserJeunes 2023-2024 n'a que 6 et 12 mois ; InserSup promo 2024 a 6, 12, 18 mois (24 et 30 seulement sur les promos plus anciennes : BUT 0 ligne à 24 et 30). | **12 mois par défaut pour tous les types** (le seul horizon commun aux deux sources sur le dernier millésime) ; 6 et 18 mois en détail ; 30 mois seulement avec sa promotion écrite à côté (elle diffère de celle à 12 mois). Pour BUT et licence, **la poursuite d'études avant l'emploi**. Un taux d'emploi toujours avec la part des sortants dans les diplômés ; **sous 20 sortants, pas de taux** (seuil de diffusion d'InserSup). |

Et une dixième :

| N° | Question | Recommandation |
|---|---|---|
| Q10 | Fraîcheur : à partir de quel âge un fait est-il marqué « donnée ancienne », puis plus montré (section 8) ? | **Moins de 5 ans : montré ; 5 à 8 ans : « donnée ancienne » ; plus de 8 ans : jamais montré**, l'âge compté depuis la fin de l'observation. La cohorte CPGE 2019 de la note SIES (observée en 2023-2024) reste montrée ; l'enquête DREES sur les infirmiers diplômés en 2013 ne l'est plus. |

Et deux questions nées des confrontations prépas et écoles :

| N° | Question | Recommandation |
|---|---|---|
| Q11 | Listes nominatives (4 prépas sur 30 publient des lignes par élève, parfois avec la note de bac) : en tirer des comptes ? | **Décision de Matteo (11263) : reporté, pas abandonné.** Raison : ce sont des données personnelles de jeunes ; le contrôle S11 exige d'archiver la page ; la base légale (RGPD) n'est pas établie ; le gain est de 4 prépas sur 30. **Déclencheur** : rouvrir la question AVANT le lot prépas, avec un avis sur la protection des données. Inscrit au tableau des dettes du dépôt avec ce déclencheur. |
| Q12 | CTI : ses mentions légales interdisent la collecte à des fins commerciales. Demande-t-on un accord écrit ? | **Oui, demander l'accord** (contact@cti-commission.fr, démarche possible par Ella) ; d'ici là, la CTI reste `interdite` dans la base et n'atteint pas l'élève. InserSup couvre 20 écoles sur 20 de l'échantillon au niveau État : le lot écoles d'ingénieurs ne dépend pas de la réponse. **Validé par Matteo (11263).** |
| Q12 bis | Autres organismes du même type (France compétences et RNCP, HCERES, CEFDG, Céreq...) : quelles conditions de réutilisation, quelles données ? | **Recherche en cours** (Jarvis, lancée le 02/10 après la validation). Chaque organisme entre dans la table `source` avec son `licence_statut` mesuré, `non_etablie` tant que la recherche n'a pas conclu. |

## 15. Ce que ce contrat ne décide pas

L'affichage fin (maquette du panneau), le prompt et le comportement du cerveau, le re-banc, et le contenu de chaque
lot de l'étape 4 : chacun aura son contrat de lot, avec sa preuve et le go de Matteo.

## 16. Domaines (v1.3, ordre 2026-10-03-1255)

Plan et mesures : `docs/domaines/PLAN-rangement-par-domaine.md` ; code : `src/collect/graphe_domaines.py` ;
références : `data/reference/domaines/`.

### 16.1 Ancrage (décision de Matteo, Q1)

SISE pour les diplômes universitaires, lue dans InserSup (codes `dom`, `discipli`, `sectdis`), la nomenclature de nos
faits ; NSF pour le reste, extraite du document INSEE (`docs/domaines/extraire_nsf.py`). Chaque nomenclature est
chargée en entier depuis sa source : élargir le périmètre n'ajoute que des liens. Aucune conversion de l'une dans
l'autre. Les domaines Onisep ne sont pas un ancrage (ODbL, Q8).

### 16.2 Rangement

- Principal : la mention (licence), la spécialité (BUT, BTS), le secteur MonMaster (master), sinon une règle par type
  (`regles_par_type.csv`). PASS, LAS, IFSI et paramédical : Santé (NSF 331), décisions Q3 et Q4.
- Double licence (`doubles_licences.csv`) : deux principaux de même niveau et `double_diplome` dans les attributs de
  la formation ; leur `ordre` (1 puis 2) suit l'intitulé, et l'affichage aussi (« Double licence : Maths et
  Informatique » pour « Mathématiques / Informatique », Matteo 11313) ; une licence avec un autre diplôme (DU, parcours d'établissement) garde un seul principal (Q6).
- Secondaire : la raison d'inclusion (`formation.domaine_regle`), les règles d'intitulé de la table A, la majeure ou
  l'option des LAS et PASS ; jamais un secondaire affiché comme un principal.
- La raison d'inclusion reste `formation.domaine` et `domaine_regle`, sans changement : elle définit le périmètre.
- Statuts : `exact_code` quand la source porte le code ; `valide` sur décision relue ; `propose` sinon (à relire avant
  la marche M2). Les libellés d'élève sont à relire par Matteo (Q7).

### 16.3 Ce que M1 ne fait pas

Aucune vue, aucun outil, aucune route ne lit ces noeuds et ces liens en M1 ; depuis M2 (16.5), seul l'affichage les
lit, par la vue `rangement_lu`. Les sorties restent identiques à l'octet
(preuve : `docs/domaines/m1/`). L'affichage (M2) et la recherche (M3) auront chacun leur go.

### 16.4 Contrôles bloquants

| Contrôle | Garde | Sabotage (`ORIENTIA_SABOTAGE_SOCLE`) |
|---|---|---|
| T-PRINCIPAL | toute formation a un principal ; deux exactement si et seulement si `double_diplome` | `rangement_sans_principal`, `rangement_double_un_principal` |
| T-HIERARCHIE | tout poste officiel remonte à un domaine racine, un parent au plus, sans cycle | `rangement_cycle`, `rangement_orphelin` |
| T-AFFICHAGE | tout poste qui porte un principal a un libellé d'élève (le sien ou hérité) | `rangement_sans_affichage` |
| T-SECONDAIRE | un secondaire montre au moins un libellé que les principaux ne montrent pas (v1.4 : un poste peut en porter deux) | `rangement_secondaire_egal` |
| T-REGLE-RELUE (v1.4) | statut, relecteur et date de chaque lien de domaine = ceux de sa ligne de référence | `rangement_relu_sans_regle` |
| T-NATURES | `rangee_dans` va d'une formation vers un poste officiel ; `sous_domaine_de` reste dans une nomenclature ; `affiche_comme` va vers un libellé | `rangement_nature` |

Garantie structurelle, non sabotable sans réécrire le schéma : `role` est rempli si et seulement si la nature est
`rangee_dans` (CHECK de la table `lien`), vérifiée par un test d'insertion refusée.

### 16.5 Validation par règle et lecture (v1.4, marche M2)

- L'unité de validation est la ligne de référence, pas le lien. Ses colonnes `statut`, `relu_par` et `relu_le` sont
  recopiées par la construction sur chacun de ses liens. Les fichiers concernés, dans `data/reference/domaines/` :
  `regles_par_type.csv` (un identifiant par ligne, clé de preuve), `bts_nsf.csv`, `alias_mention.csv`,
  `doubles_licences.csv`, `secondaires_table_a.csv`, `affiche_comme.csv` et `affichage.csv`. P6 : le relecteur est
  toujours Matteo, nommé avec son message ; un agent ne valide jamais une ligne.
- `rangement_lu` rend les rangements `exact_code` ou `valide`, affichés par un rattachement `exact_code` ou `valide`
  vers un libellé relu. Une formation sans principal affichable n'a pas de bloc `domaines` : l'élève voit l'affichage
  d'avant.
- Rattachements non relus au 03/10 (base 2a80b99a9137) : 28, dont aucun ne porte de principal ; un porte
  des secondaires (discipline 33 « Pluridisciplinaire sciences »), qui ne s'affichent donc pas.

### 16.6 Marche M3 : le cerveau lit le rangement (v1.6, 04/10/2026, version v2g)

Ordre 2026-10-04-1548 ; détail côté cerveau : `docs/debouches/fil_maths/CONTRAT-F2.md`.
- `chercher_formations` et `chercher_masters` (version v2g seulement) filtrent par domaine sur `rangement_lu`, rangement
  **principal** seulement, liste fermée des 12 clés de la vue ; un secondaire ne suffit jamais. Le résultat dit le
  nombre de fiches par type, avant la troncature.
- Lecture seulement : la v2f n'en voit rien (catalogue et sorties identiques à l'octet).
- **L'axe 6.2 n'est PAS amendé** : T-DOMAINE lit toujours `compatibilite_domaine` (décision F1-1, option A, Matteo
  11360). La proposition du plan des domaines (2.4 : étage large lu sur les rangements principaux) reste une question
  ouverte pour Matteo, parce qu'elle relâche une garde.

## 17. Fil des maths (v1.5, marche F1, ordre 2026-10-04-1315)

Plan validé : `~/projets/_orientai-ref/fil-maths/PLAN-fil-des-maths.md` (hors dépôt) ; relevé de la source (F0) :
`~/projets/_orientai-ref/fil-maths/f0/RAPPORT-F0.md` ; décisions de Matteo F0-1 à F0-5 (11355). Code :
`src/collect/graphe_fil_maths.py` ; preuves et échantillons : `docs/debouches/fil_maths/`. Mesures sur la base F1
(fichier `f9ac61bd1cc8`, empreinte canonique `4355ed79d43b`, construite le 04/10).

### 17.1 Périmètre

Les licences et les masters dont un rangement principal s'affiche « Maths », avec la règle de la vue `rangement_lu`
(section 16.5), recalculée sur le graphe en mémoire et contrôlée contre la vue écrite (T-FIL-PERIMETRE) : 165 licences
(13 mentions) et 180 masters.

### 17.2 Source et compatibilités

- Source : annexe de l'arrêté du 29/06/2026 (NOR ESRS2616441A, JO du 11/07/2026, BO ESR n° 29 du 16/07/2026), PDF
  archivé dans `data/reference/debouches/sources/` (sha dans `releves.json`) ; source `annexe_compat_licence_master_2026`,
  niveau État, licence etalab-2.0 établie (pied de page du site, relevé du 03/10).
- Paires : extraites par `docs/debouches/fil_maths/extraire_annexe_compat.py` (outil de relevé, pdfplumber dans un venv
  jetable, pas une dépendance du projet) vers `sources/compat_licence_master_2026.csv` : 4 609 lignes, 4 541 paires,
  111 mentions de licence. La construction lit le CSV et vérifie son sha et celui du PDF.
- Noeuds `diplome_national` `dn:licence:<mention normée>` et `dn:master:<mention normée>` : 15 mentions de licence
  atteintes par les fiches (13 mentions propres, 2 de secondes mentions), 215 mentions de master cibles.
- `compatible_reglementaire` : une ligne par paire écrite dans le texte, depuis chaque mention de licence atteinte.
  768 liens : 762 `exact_code` (la graphie de l'annexe donne la mention), 6 au statut de la ligne d'alias (MIASHS).
  **Le texte seul crée une compatibilité** : T-FIL-TEXTE refuse toute paire absente du CSV, quel que soit son statut.

### 17.3 Liens des fiches

| Règle | De vers | Statut | Nombre |
|---|---|---|---|
| `mention_licence_annexe_2026` | licence vers sa mention (filière Parcoursup, normée) | `exact_code` | 165 |
| `seconde_mention_double_licence` | double licence vers sa seconde mention (`data/reference/domaines/doubles_licences.csv`) | ligne de `regles_relues_fil.csv` (`propose`) | 42, sur 39 fiches |
| `mention_master_annexe_2026` | master vers sa mention (MonMaster, normée) | `exact_code` | 180 |
| `paysage_mention_master` | master vers sa ligne InserSup « Master LMD » (17.5) | ligne de `regles_relues_fil.csv` (`propose`) | 172 |

La validation 11302 de `doubles_licences.csv` portait sur le domaine : elle n'est pas étendue à la compatibilité sans
relecture (une double licence délivre-t-elle les deux licences ?). T-FIL-NIVEAU : une fiche n'atteint que la mention de
son niveau, une compatibilité va d'une mention de licence à une mention de master.

### 17.4 Statuts et validation par règle

Comme en 16.5 : l'unité de validation est la ligne de référence. `regles_relues_fil.csv` porte le statut des règles
`seconde_mention_double_licence` et `paysage_mention_master` ; `alias_mention_master.csv` celui de chaque alias. La
construction recopie statut, relecteur et date sur chaque lien ; T-FIL-RELUE refuse un lien dont le statut ne vient
pas de sa ligne. P6 : le relecteur est Matteo, nommé avec son message ; un agent n'écrit jamais `valide`.

**Table d'alias (F0-2)** : une graphie de l'annexe vers une mention, écrite et relue, jamais un rapprochement par
ressemblance (l'annexe a des coquilles, « internatioanl », « marketting », et deux mentions proches peuvent être
distinctes, ethnologie et éthologie). Pour le fil des maths, seule MIASHS en demande une (trois graphies dans
l'annexe) : 2 lignes, `propose`. Tant qu'elles le sont, la licence Mathématiques rend 24 mentions de master sur 25, et
la licence MIASHS ne rend pas le master MIASHS.

### 17.5 Insertion des masters (règle 11.5)

- Clé : `id_paysage_actuel` MonMaster égal à celui de la ligne InserSup « Master LMD », libellé normé égal à la mention,
  agrégats « Tout... » exclus, promotion la plus récente dans l'ordre de `src/collect/insertion.py`.
- Refus plutôt que choix : plusieurs lignes pour la promotion retenue, aucun lien, la fiche est nommée en alarme.
- UAI en contrôle seulement : un UAI différent à Paysage égal est écrit dans le motif du lien.
- Mesure (04/10) : 172 masters rattachés sur 180, dont 137 avec au moins un taux publié ; 8 sans ligne ; 0 refus ;
  14 UAI différents ; 80 noeuds InserSup, 533 faits (entrés dans la référence de dérive, P9).
- Gardes à la validation : T-COHERENCE (mention et Paysage égaux, `valide` compris) et T-DOMAINE (6.2, v1.5).
- Limite écrite : le contrôle de la population diplômée (11.5, point 3) n'est pas réalisable avec le brut du dépôt, qui
  ne porte que les diplômés ; il reste ouvert.
- Quand la règle sera `valide`, le champ `insertion` d'un master suit ses liens rendus (`FilMaths.resumes`) ; tant
  qu'elle est `propose`, sa valeur reste celle d'avant à l'octet (« insertion des masters non collectée »), raison
  qui n'est plus exacte et que le lot d'affichage remplacera.

### 17.6 Lecture

`lien_lu` : liens de nature `compatible_reglementaire`, `mene_a_observe`, `mene_a_reglementaire`, `alimente`, et
`releve_de` vers un `diplome_national` ; statut `exact_code` ou `valide` ; source ouverte. Contrôles : T-FIL-STATUT et
T-FIL-LICENCE (la vue filtre, et un contrôle vérifie qu'elle filtre). v1.6 : l'outil `suites` de la version v2g la lit
(`docs/debouches/fil_maths/CONTRAT-F2.md`, section 3) ; avant F2, rien ne la lisait (mesure : aucune
occurrence de `lien_lu` ni de `diplome_national` hors de `src/collect/` et du schéma, 04/10). Preuve : 27 711 sorties
des outils et de la route `/v2/fiches` identiques à l'octet sur les 3 945 fiches, avec témoin positif
(`docs/debouches/fil_maths/RAPPORT-F1.md`).

### 17.6 bis Décisions de Matteo (11360, 04/10/2026, « ok recos »)

Appliquées par les lignes de référence, jamais à la main sur la base (validation par règle, 17.4) :
- échantillon 1 : la règle « recopier l'annexe » (`mention_licence_annexe_2026`, `mention_master_annexe_2026`,
  `compat_annexe_2026`) est validée ; ses liens restent `exact_code`, statut d'un texte officiel recopié (P6) ;
- `seconde_mention_double_licence` et `paysage_mention_master` : `valide`, relu par Matteo (11360)
  (`regles_relues_fil.csv`) ; les 2 graphies MIASHS : `valide` (`alias_mention_master.csv`) ;
- les 6 secondes mentions des 3 doubles diplômes de Paris-Saclay dont la mention est déjà une mention composée de
  l'annexe (psup:28849, 28865, 28891) : `rejete`, par une décision par lien (`liens_fil_decides.csv`), qui prime sur
  la ligne de la règle. La trace reste dans `lien`, la vue ne les rend pas, la mention n'est pas atteinte par ces
  fiches. T-FIL-DECIDE refuse une décision qui ne désigne aucun lien construit ;
- F1-1 option A : deux lignes de `compatibilite_domaine.csv` (« Mathématiques appliquées et sciences sociales » vers
  `sciences_fondamentales`, « Mathématique et informatique » vers `informatique`) ; T-DOMAINE reste entier.

Effet mesuré (`docs/debouches/fil_maths/mesures/decisions_11360.json`) : la base passe de `f9ac61bd1cc8` à
`a49826ee3c9f` (empreinte canonique `367e5dd24c7e`). `lien_lu` rend 768 compatibilités et 381 liens fiche vers mention
(165 + 180 + 36). Les 172 masters rattachés lisent leur insertion, et eux seuls parmi les masters. Seules les sorties
de ces 172 masters changent : 897 sorties sur 27 711 (lire_fiche, couche base, trame, et 209 comparaisons qui en
contiennent un), avec un témoin positif sur une fiche hors fil. `/v2/fiches` ne change pas : la route ne lit jamais
l'insertion (G-P5, 11140).

### 17.7 Dette

- **Renouvellement annuel de la source** (F0-1, Matteo 11355 : chantier futur, pas construit maintenant) : l'annexe est
  révisée chaque fin juin depuis 2023 (2023, 2024, 2025, 2026). Il faudra vérifier chaque juillet la page consolidée
  de Légifrance, relever la nouvelle annexe, rejouer l'extraction et relire les écarts. Rien ne le fait aujourd'hui :
  une annexe 2027 ne serait pas vue.
- Contrôle de la population diplômée des masters (17.5).
- Raison affichée pour un master à liens à relire (17.5).
- Sabotage « suite nommée dans la réponse sans être dans un résultat d'outil » (plan, section d) : fait en F2, contrôle
  C4 du vérificateur et levier `suite_laisse_passer` (`docs/debouches/fil_maths/CONTRAT-F2.md`, section 4).
- Doubles diplômes dont la mention est déjà une mention composée de l'annexe (3 fiches Paris-Saclay, 6 liens de
  seconde mention) : question posée avec l'échantillon 2.
- La table `meta` inscrit le chemin absolu du corpus : le sha du fichier dépend du dossier de construction (mesure du
  04/10 : main reconstruite ailleurs donne `9214514530f8`, même empreinte canonique `204770a60d9b` ; avec le même chemin,
  `43bd6039c36d`, le fichier de la prod). Comparer les empreintes canoniques, ou construire depuis le même chemin.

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
| `classe_seconde_annee` | prépas | filière de 2e année à laquelle le résultat se rapporte (MP*, PC*, PSI, BCPST...), distincte de la formation d'entrée | dans `formation_ref` |
| `annee_type` | oui | `session_concours`, `rentree`, `promotion`, `annee_universitaire` : ce que l'année désigne | - |
| `periode_debut`, `periode_fin` | si cumul | bornes d'un cumul pluriannuel (ex. 2016 et 2025) | - |
| `comparateur` | oui | `=`, `>=`, `<=`, `environ` (« plus de 90 % » : `>=` 90) | - |
| `statistique`, `primes` | si salaire | `mediane`, `moyenne`... ; `avec`, `sans`, `non_dit` ; unité précise (`eur_brut_annuel`, `eur_net_mensuel_eqtp`) | dans `indicateur` |
| `voie_admission` | prépas, écoles | concours nommé (CCINP, Mines-Ponts, X-ENS, Agro-Véto...) ou `sur_dossier` | - |
| `ligne_regroupement`, `groupe_parent` | si total ou regroupement | la ligne est un total ou un regroupement du publiant (jamais sommée avec ses lignes de détail) | - |
| `double_comptage_possible` | si la page le dit | un même élève compté dans deux lignes (« aussi admis à ») | - |
| `mode_lecture` | oui | `texte_brut_html`, `texte_pdf`, `image_lue` (un relevé `image_lue` reste `propose` jusqu'à relecture humaine) | dans `methode_texte` |
| `page_date` | si connue | date de publication de la page ou du PDF | - |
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
(on relève, on ne calcule pas : un pourcentage non publié reste deux nombres) ; un zéro explicite (« 0 intégration »)
se relève, il est différent d'une école non listée ; une valeur d'open data d'État (InserSup, InserJeunes) ne se relève
jamais, elle entre par son fichier (P3) ; une page en image sans texte se relève
avec `methode_texte` « lu sur image » et reste `propose`.
