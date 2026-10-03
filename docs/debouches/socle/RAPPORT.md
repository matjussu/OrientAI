# Socle du graphe des débouchés (étape 3) : rapport

Ordre 2026-10-02-2125 (Jarvis), go de Matteo 11269, plan court validé par Jarvis le 02/10 avec ses décisions D1 à D7.
Contrat de référence : `docs/debouches/CONTRAT-donnees-debouches.md` v1.1, amendé en **v1.2** (P1 bis, section 6.2),
amendement à valider par Matteo. 0 appel modèle, 0 USD. **Rien n'est en prod** : la mise en prod reste sur un go
séparé de Matteo, qui doit aussi valider l'amendement P1 bis v1.2 (un relâchement d'une règle validée, section 6).

Mesures citées : `docs/debouches/socle/mesures/preuve.json` (preuve, rejouable par `preuve_socle.py`), les fichiers de
`data/reference/debouches/`, et les sorties de construction et d'audit relevées le 02/10 au soir sur la branche
`feat/debouches-socle`.

## 0. En bref

- Le graphe vit dans la base C : 9 tables neuves, 3 vues de lecture. Les outils lisent les vues, plus les anciennes tables.
- Migré (D1, débouchés seulement) : l'insertion (388 lignes de 256 fiches), les taux nationaux de passage en MMOPK et
  le concept de la réforme 2027 (9 600 valeurs recopiées sur 800 fiches, devenues 23 faits), les capacités MMOPK de
  9 universités (3 959 valeurs, devenues 166 faits). La table `insertion_ligne` disparaît ; 13 559 lignes sortent de
  `valeur`.
- Contrôles bloquants à la construction, et 14 sabotages qui font chacun rougir le leur. Une base refusée ne prend
  jamais la place de la base attendue.
- Les 20 liens mis à relire par la construction ont été tranchés par Matteo (11277) : **15 doubles diplômes rejetés**
  (« pas de chiffre officiel publié pour ce double diplôme »), **5 licences simples validées** (chiffre de la mention,
  tous parcours). Ces 5 ne passaient pas l'axe domaine : la cause n'était pas le chiffre mais le domaine de la fiche,
  qui décrit son parcours. D'où l'**amendement P1 bis v1.2** (A3), section 6.
- **Preuve** : sur 27 711 sorties des outils lus par l'élève, tout est identique à l'octet entre l'ancienne base et la
  nouvelle, sauf les **15 doubles diplômes**, qui ne montrent plus l'insertion d'une seule de leurs deux mentions. Les
  5 licences validées gardent leur chiffre à l'identique.
- Empreinte de la nouvelle base : fichier `c84404ba22aa`, empreinte canonique `8d8779ae7e31` (avant : `338a2e7c6482`,
  `6e6200d75985`).

## 1. Ce qui est construit

Module : `src/collect/graphe_debouches.py`, appelé par `src/collect/base_etape_c.py` (même commande qu'avant :
`python -m src.collect.base_etape_c`, ou le pipeline complet). Schéma : `src/base_c/__init__.py` (`SCHEMA_GRAPHE`).

| Table | Rôle | Lignes |
|---|---|---:|
| `noeud` | formations (3 945), diplômes x établissement (InserSup 59, InserJeunes 299), universités du panel santé (9), filières PASS et LAS, noeud national | 4 315 |
| `identifiant` | UAI, Paysage, code SISE (supposé), MEFSTAT11, code Parcoursup ou IFC, clé fine normée de la fiche, libellé officiel normé du noeud | 11 958 |
| `indicateur` | liste fermée (7 indicateurs d'insertion génériques, horizon en qualificatif ; 33 de santé) | 40 |
| `regle` | règles de rattachement, chacune avec sa nomenclature (T-REGLE) | 8 |
| `fait` | valeurs qualifiées (portée, millésime, horizon, population, dénominateur, origine, domaine, non diffusé, fin d'observation) | 1 443 |
| `lien` | `releve_de` avec statut, règle, relecteur, preuve, motif, ordre | 2 223 |
| `compatibilite` | axe niveau (contrat 6.1), pour les seules sources présentes | 83 |
| `compatibilite_domaine` | axe domaine, étage large (contrat 6.2), pour les seules disciplines présentes | 17 |
| `projection_lecture` | pont de migration : quel fait remplit quelle colonne des anciennes formes | 43 |
| `source` (étendue) | `niveau`, `licence_statut`, `licence_etablie`, `licence_motif` | 25 |

Vues :
- `fait_expose` : seuls les faits reliés par un lien `exact_code` ou `valide`, courants, d'une source à licence
  `ouverte`, `ouverte_info_publique` ou `accord_ecrit`, de moins de 8 ans (Q10), et compatibles avec la matrice ;
- `valeur_lue` : `valeur` plus les faits remis à sa forme ;
- `insertion_lue` : les faits remis à la forme d'`insertion_ligne`, colonne par colonne et dans le même ordre.

Les décisions et les tables fermées sont dans `data/reference/debouches/`, versionnées et relues à chaque
construction (P8) :
- extraites par script (`docs/debouches/socle/references.py`) : `indicateurs.csv`, `projection_lecture.csv`,
  `compatibilite.csv`, et la première version de `liens_releves.csv` (les 19 bachelors, depuis la base d'avant le
  correctif) ;
- écrites à la main : `sources_statut.csv`, `regles.csv`, `compatibilite_domaine.csv`, `acquittements.csv` ;
- `derive_reference.csv` : figée par un geste nommé, `--ecrire-reference-derive`.

Lecteurs rebranchés, tous hors de `src/v2` (le `src_v2_sha` mesuré, `54c2ee199c5c`, ne change pas) :
- `src/base_c/outils.py` (`lire_fiche`, `_valeurs`) ;
- `src/eval/format_d.py` ;
- `src/api/fiches.py` : la lecture des rubriques, et le levier `fiches_avec_insertion`, pour que son test de
  falsification morde encore ;
- `src/eval/audit_base_c.py`, `concordance.py`, `controle_definitions.py`, `essentiel_fiche.py`.

## 2. Ce qui est migré

| Existant | Devient | Règle (lien) | Statut |
|---|---|---|---|
| 299 lignes InserJeunes (167 BTS) | faits de 299 noeuds `de:inserjeunes:<UAI>:<MEFSTAT11>` | `uai_specialite` | 299 `exact_code` |
| 89 lignes InserSup (49 BUT, 40 licences) | faits de 51 noeuds `de:insersup:<Paysage actuel>:<code SISE>` (plusieurs fiches partagent une mention, P2) | `paysage_etablissement` | 69 `exact_code`, 15 `rejete` et 5 `valide` relus par Matteo (11277, section 6) |
| 19 bachelors corrigés le 02/10 | liens vers le diplôme d'ingénieur de leur école | `niveau_ingenieur` | 19 `rejete`, relus par Matteo (11253, go 11261) |
| taux nationaux de passage en MMOPK, 11 champs x 800 fiches | 22 faits, portée `filiere:PASS` et `filiere:LAS` | `voie_nationale` | 800 `exact_code` |
| concept de la réforme 2027, 800 fiches | 1 fait, portée `national` | `concept_national` | 800 `exact_code` |
| capacités MMOPK, 22 champs, 216 fiches | 166 faits de 9 noeuds `etab:univ:<nom>` | `universite_de_la_fiche` | 216 `exact_code` |

Les lignes d'insertion se décomposent en faits : 1 254 faits d'insertion et de poursuite, dont 602 marqués `non diffusé`
(la source publie la ligne et masque la valeur, D4). C'est distinct d'une absence : un « non diffusé » est un fait de
la source, une absence n'en est pas un. Les résumés (champ `insertion`, « n lignes ») et les absences (`non_disponible`
avec leur raison) restent dans `valeur`. Les résumés sont recalculés depuis les liens rendus, sous contrôle bloquant
(T-RESUME).

Comptes après migration : `valeur` 213 141 lignes, puis 199 582 ; `valeur_lue` 213 141. Lignes d'insertion rendues :
388, puis 373. Fiches avec une insertion rendue : 256, puis 241. Base : 61 407 232 octets, puis environ 60,1 Mo.

## 3. Non migré, et pourquoi (D1, décision Jarvis du 02/10)

Le coût, l'alternance et les chiffres d'admission ne sont pas des débouchés. Leurs règles restent dans `valeur`, hors
du graphe : `constante_type_statut`, `onisep_uai_intitule`, `onisep_uai`, `onisep_uai_famille`,
`regle_legale_apprentissage`, `meme_diplome_meme_uai_ou_meme_commune`, ainsi que tous les champs Parcoursup et
MonMaster d'admission. Ce n'est pas un oubli : le contrat (2.6) citait les 11 règles, le périmètre a été resserré sur
décision. Un lot futur qui voudrait les y mettre le fera sur un go.

Restent aussi aux lots, comme prévu : toute nouvelle source ; les lignes de matrice des sources futures ; les
libellés élève et T-LIBELLES ; le contrôle de la population diplômée ; les relevés « selon l'établissement ».

## 4. Contrôles bloquants et sabotages

Contrôles joués à chaque construction sur la base écrite, avant qu'elle ne remplace la base attendue (fichier
provisoire `.en_construction`, renommé `.refusee` en cas d'échec, code de sortie 1). Ils sont rejoués par l'audit
indépendant (`socle_debouches`).

| Contrôle | Garde | Sabotage (`ORIENTIA_SABOTAGE_SOCLE`) | Rougit |
|---|---|---|---|
| T-MATRICE | axe niveau : indicateur x type de la source x type de la fiche (sous-types d'écoles d'ingénieurs) x espace | `matrice` (S1), `b1` (S9), `sous_type` (S16) | oui, les trois |
| T-DOMAINE | axe domaine, étage large, pour les faits hors grain de la mention (filière, national, établissement) : tout lien rendu, même `valide` | `domaine_large` (S1 ter : une LAS rangée informatique, lien relu à tort) | oui |
| T-COHERENCE | lien vers un diplôme x établissement, `exact_code` et aussi `valide` au grain de la mention : clé fine de la fiche égale au libellé officiel du noeud, au même établissement (Paysage pour InserSup, UAI pour InserJeunes) | `domaine_cle` (S1 bis), `mention_relue_a_tort` (S1 ter au grain de la mention), `mention_autre_domaine` (DEG sur une mention ALL) | oui, les trois |
| T-PORTEE | la portée d'un fait est du type déclaré par son indicateur | `portee` (S2) | oui |
| T-ORIGINE | source et origine, formule si dérivé | `origine` (S3) | oui |
| T-NIVEAU | aucun dérivé de deux niveaux de source | `niveau` (S4) | oui |
| T-STATUT | la vue ne rend aucun lien `propose` ou `rejete` | `statut` (S5 : vue sans filtre de statut) | oui |
| T-LICENCE | la vue ne rend aucune source à licence non admise | `licence` (S15 : source interdite, vue sans filtre) | oui |
| T-RELECTEUR | `valide` et `rejete` portent un relecteur et une date | `relecteur` (S6) | oui |
| T-QUALIFICATIFS | millésime ; population et dénominateur pour un taux | `qualificatifs` (S10) | oui |
| T-DERIVE | même source, millésime, portée, indicateur : valeur inchangée ; nouveau millésime à plus de 20 points : acquittement écrit (seuil supposé) | `derive` (S7) | oui |
| T-RESUME | le résumé d'insertion égale ce que rend la vue | `resume` | oui |
| T-FAMILLE, T-REGLE, T-DOUBLON | famille du fait = celle de l'indicateur ; règle déclarée ; une seule valeur par (fiche, champ, session) | (structurels) | - |

Mesures :
- les 16 sabotages font rougir leur cible dans `tests/test_socle_debouches.py` (copie de la base, sabotage, contrôles) ;
- la base propre est verte (témoin) ;
- au grain de la mention, `mention_autre_domaine` et `mention_relue_a_tort` rougissent T-COHERENCE et pas T-DOMAINE
  (le test le vérifie) ; hors de ce grain, `domaine_large` rougit T-DOMAINE ;
- le levier traverse la vraie commande : `ORIENTIA_SABOTAGE_SOCLE=derive` donne le code de sortie 1, la base est mise
  de côté en `.refusee`, aucune base n'est écrite à sa place.

S8, S11 à S14 et S17 portent sur des relevés : il n'en existe aucun, ils seront posés au premier lot qui en amène. Un
sabotage sans objet prouverait autre chose que la garantie.

Effet sur les leviers existants de la base C (`ORIENTIA_SABOTAGE_C`), mesuré le 02/10 par l'audit des sabotages :
deux leviers sont désormais arrêtés à la construction, avant que l'audit ne lise une base.
- `portee` : la portée écrite par le corpus contredit la règle de rattachement. Le graphe ne la corrige pas en silence,
  la construction s'arrête.
- `insertion` : la ligne modifiée de psup:7596 est partagée par une autre fiche, donc un même fait est vu avec deux
  valeurs.

Leur cible déclarée passe à `construction` (`src/eval/audit_base_c.py`, `CIBLES`). Les autres leviers rougissent leur
cible comme avant. Régression trouvée et corrigée le 03/10 en rejouant cet audit après les décisions de Matteo : le
levier `perimetre` (sélection des fiches remplacée) plantait sur une clé étrangère, parce que `liens_releves.csv` porte
des décisions sur des fiches absentes de ce périmètre. Une telle décision est désormais une alarme (« fiche absente de
la base »), et les alarmes du constructeur (domaine supposé, fiche absente), qui n'étaient ni affichées ni écrites,
le sont maintenant, dans la sortie et dans `meta`. Audit rejoué : 12 leviers rouges sur leur cible.

Audit indépendant (`python -m src.eval.audit_base_c`) sur la nouvelle base : 25 contrôles verts sur 25 avec le déterminisme (`results/donnee_etape_c/audit/audit.json`) ; audit des sabotages de la base C : les 12 leviers rouges sur leur cible (`results/donnee_etape_c/audit/sabotages.json`).
- `base_contre_corpus` accepte 15 écarts au corpus, et seulement ceux que le graphe explique (aucun lien d'insertion
  rendu, au moins un lien `propose` ou `rejete`) : les 15 doubles diplômes.
- `insertion_contre_corpus` compte 15 fiches masquées, pour la même raison.

## 5. Preuve à l'octet (livrable 4)

Méthode (`docs/debouches/socle/preuve_socle.py`) :
- **Ancien** : le code de `main` (`git archive e0f8ae16`, copie jetable) sur la base `338a2e7c6482`, reconstruite à
  l'identique par ce code.
- **Nouveau** : le code de la branche sur la nouvelle base.
- **Sorties comparées**, pour les 3 945 fiches :
  - le Resultat complet de `lire_fiche` du cerveau, essentiel et détail ;
  - le dict interne de `src.base_c.outils.lire_fiche` ;
  - `comparer` sur la paire (fiche, fiche suivante), avec ses champs par défaut puis avec les champs migrés ;
  - la trame `formations` (une fiche, puis la paire) ;
  - `/v2/fiches` par lots de 50 ;
  - 12 recherches de l'outil du cerveau, et 8 recherches de la couche base qui demandent des champs migrés.
  L'outil du cerveau n'accepte pas de paramètre `champs` : les champs migrés ne sont donc pas atteignables par la
  recherche côté élève. Une recherche en erreur arrête la preuve ; c'était le cas de 8 recherches au premier essai,
  corrigées.

Résultat (après les décisions de Matteo) : 27 711 sorties, 23 695 identiques, 4 016 écarts. Tous sont expliqués,
aucun n'est absorbé ; le verdict est calculé par `preuve_socle.py resumer` (5 conditions, toutes vraies) :

| Sortie | Écarts | Explication |
|---|---:|---|
| `bc_lire_fiche` | 3 945 | le dict interne gagne les 4 colonnes neuves de `source` (aucune sortie élève ne les lit) ; une fois retirées, restent exactement les 15 doubles diplômes |
| `v2_lire_fiche` | 30 | les 15 doubles diplômes, essentiel et détail |
| `trame` | 15 | les mêmes 15 |
| `comparer_debouches` | 25 | 25 paires, chacune contient un des 15 |
| `bc_chercher` | 1 | la recherche des licences avec le champ `insertion` sort psup:14513, un des 15 |
| `/v2/fiches`, `chercher` (cerveau), `comparer` par défaut, `trame_paire` | 0 | |

Les 5 licences validées (psup:24139, 27089, 35342, 47331, 48526) n'ont **aucun écart** : leur chiffre est rendu à
l'identique d'aujourd'hui (condition `liens_valides_sans_aucun_ecart`).

Ce que voit un double diplôme, par exemple psup:28456 en essentiel :
- la ligne d'insertion InserSup (LETTRES, Sorbonne Université, 38,75 % à 12 mois) n'est plus rendue, et la source
  InserSup disparaît de la légende ;
- à sa place : « Insertion professionnelle : non disponible (pas de chiffre officiel publié pour ce double diplôme) »,
  sans millésime ni source, sans avertissement ni chiffre de l'une des mentions (décision 11277, même logique que les
  bachelors, 11272). Le texte vient de la colonne `raison_affichee` de `liens_releves.csv` ; un rejet qui cache un
  chiffre affiché sans cette colonne arrête la construction.

Témoins, pour que la comparaison prouve quelque chose :
- **un taux InserSup modifié** (+1) dans une copie de la base : seule psup:6091 diffère (4 sorties) ;
- **le taux PASS de passage en médecine modifié** (+1) : 287 fiches diffèrent dans `lire_fiche`, 381 paires dans
  `comparer_debouches`, et la recherche de la couche base qui demande ce champ diffère aussi (le chemin de recherche
  lit bien le fait) ;
- **instrument** : l'ancien code lancé sur la nouvelle base échoue (`no such table: insertion_ligne`). Les deux dumps
  lisent donc bien deux chemins de code différents.

Contrôles en plus :
- **SQLite de prod** : le nouveau code, dans l'image construite par le `Dockerfile` (`python:3.12-slim`, SQLite
  3.46.1), rend 27 711 sorties identiques à l'octet au dump local (SQLite 3.45.1).
- **Exports de l'explorateur** : CSV identique à l'octet. JSON identique une fois les indices du dictionnaire décodés,
  sauf les 15 mêmes fiches (la raison nouvelle décale les indices du dictionnaire, d'où des fiches différentes avant
  décodage).
- **T-REJEU** : deux constructions depuis le commit, dans une copie jetable, donnent la même empreinte canonique,
  égale à celle de l'arbre de travail (joué sur le premier commit, `58c9fff0abe0` ; rejoué sur le commit des décisions,
  voir le message de code-ready). Le sha du fichier dépend du dossier de construction : la table
  `meta` écrit le chemin du corpus, et `meta` est exclue de l'empreinte, comme avant. Deux constructions au même
  endroit donnent le même fichier.
- **Latence**, mesurée localement sur les 3 945 fiches :
  - `lire_fiche` : médiane 0,31 ms, puis 0,37 ms ; p95 0,43 à 0,62 ms avant, 0,59 à 0,60 ms après ;
  - `/v2/fiches`, 79 lots de 50 : 0,67 s, puis 0,89 s (environ 11 ms le lot).
- **Suite de tests** : 3 956 réussis, 44 ignorés, 0 échec. Sous `unshare -rn`, les 4 tests de `test_fumee_v2.py`
  échouent faute de boucle locale, sur `main` comme sur la branche (préexistant).

## 6. Les 20 liens à relire, la décision de Matteo et l'amendement P1 bis v1.2

La construction a mis 20 liens « à relire » (`relecture_liens.md`, générée par `relecture.py`, gardée comme trace) :

| Cause | Liens | Fiches |
|---|---:|---|
| double diplôme seul (règle 10.3) | 7 | psup:23564, 47242, 47244 (ligne Informatique) ; 47245 à 47248 (ligne Sciences biomédicales) |
| double diplôme et discipline non concordante | 8 | psup:14513, 24026, 24465, 27233, 28456, 39937, 43498, 44534 |
| discipline non concordante seule | 5 | psup:24139, 27089, 35342, 47331, 48526 |

**Décision de Matteo (11277, 02/10, « ok recos »)**, écrite dans `data/reference/debouches/liens_releves.csv`
(relu_par Matteo, preuve, motif, raison affichée) :
- les **15 doubles diplômes en `rejete`** : « la ligne InserSup ne décrit qu'une des deux formations du double diplôme ».
- les **5 licences simples en `valide`** : chiffre de la mention, tous parcours (Q4). Leur rangement (domaine de la
  fiche) avait été désigné comme la faute ; mesure faite, il décrit leur parcours (psup:35342 « Economie et gestion -
  Informatique », 27089 CMI Data science, 47331 Portail Mathématiques-Informatique ; 24139 et 48526 sont rangées
  informatique par une mineure optionnelle, au tableau des dettes).

**Amendement P1 bis v1.2 (option A3, tranchée par Jarvis ; à valider par Matteo avant la prod).** L'option A (une
table mention vers grand domaine tirée de l'arrêté des mentions) a été écartée par la mesure (Légifrance, 02/10,
relevés archivés avec leur sha dans `data/reference/debouches/sources/`) :
- l'annexe de l'arrêté du 22/01/2014 fixant la nomenclature des mentions de licence est une liste à plat de
  50 mentions, sans domaine ;
- l'arrêté cadre national du même jour fixe 4 domaines et précise qu'« une architecture différente des domaines peut
  être proposée [...] au niveau d'un établissement ou d'un site ».

Le domaine d'une mention se fixe donc à l'accréditation et n'est publié que par la source elle-même (SISE, la ligne
InserSup). Règle amendée (contrat, 6.2) : étage large = domaine de la portée du fait.
- **Au grain de la mention ou de la spécialité accréditée** (InserSup licence générale et BUT, plus tard les masters) :
  gardé par l'égalité de mention au même établissement, exigée des liens `exact_code` ET `valide` ; jamais comparé au
  domaine de la fiche.
- **Pour tout autre fait** (filière, national, établissement) : inchangé, comparé à `formation.domaine`.
- La contrainte de niveau reste entière.

**Pour Matteo, en une phrase.** A3 autorise ce qui était refusé : une licence rangée « informatique » par son parcours
reçoit le chiffre InserSup de sa mention (psup:35342 reçoit celui de la mention Économie et gestion de Lyon 2). Restent
impossibles :
- un chiffre de santé sur un master d'informatique (niveau et mention différents) ;
- la ligne d'une autre mention, même relue « valide » ;
- une ligne DEG sur une mention ALL (les trois rougissent).

`formation.domaine`, l'affichage et le périmètre de la base ne changent pas.

## 7. Tirage de relecture des exact_code (D6, non bloquant)

`tirage_exact_code.csv`, graine 20261002, 30 liens par type et par règle (tous s'il y en a moins), stratifié par
domaine de la fiche, répartition au plus fort reste :

| Strate | Liens | Tirés (par domaine) |
|---|---:|---|
| bts (uai_specialite) | 299 | 30 (informatique 27, santé 3) |
| but (paysage_etablissement) | 49 | 30 (15, 15) |
| licence (paysage_etablissement) | 20 | 20 (informatique 16, santé 3, sciences fondamentales 1) |
| las (universite_de_la_fiche) | 100 | 30 |
| pass (universite_de_la_fiche) | 116 | 30 |

Les liens par le type (filières PASS et LAS, concept national) ne sont pas tirés : ils ne dépendent d'aucune ligne de
source.

## 8. Alarmes listées à chaque construction (non bloquantes)

- **12 sources au statut de licence SUPPOSÉ** (décision Jarvis D3) :
  - les 9 documents des universités (`ouverte_info_publique`, motif CRPA à confirmer juridiquement) ;
  - `tableau_droits_2026_2027` (même motif) ;
  - `sies_nf_2025_31` (mention de la NI 25.11, à relire sur la NF 31) ;
  - `reforme_sante_2027` (même statut que sa source).
  Elles restent montrées (statu quo) et sont listées à chaque construction, dans la sortie et dans `meta`.
- **`universite_de_la_fiche` est un `exact_code` sur une liste qui n'est pas une nomenclature officielle** : la liste
  fermée des 10 universités du panel, écrite dans `src/collect/sante.py`. 216 liens. Statu quo, à relire au lot santé.
- **2 liens rendus vers une mention spécifique** (hors de la liste nationale générique de l'arrêté des mentions) :
  psup:28557 (Sciences biomédicales), psup:36361 (Sciences des systèmes communicants). L'arrêté cadre autorise des
  mentions spécifiques ; non bloquant, listé à chaque construction.
- Domaine supposé (groupe NSF dans le MEFSTAT11, D5) : aucune non-concordance. Les 299 lignes InserJeunes portent
  deux groupes supposés, 326 (BTS SIO) et 331 (opticien lunetier, prothésiste dentaire), concordants avec leur fiche.
  Position non vérifiée sur la BCN, absente du dépôt : alarme seulement, aucun rejet sur cette base.

## 9. Autres constats

- **D7, l'écart de 1 sur les BTS (188 contre 187, contrat 3.3)** : psup:16152, BTS CIEL option A au lycée 0680034T.
  La fiche porte l'option dans sa filière détaillée. La règle `uai_specialite` indexe InserJeunes par libellé sans
  option et cherche le libellé complet de la fiche : elle ne trouve pas la ligne de l'option. La mesure C4 indexait
  aussi le libellé avec option. Effet : la raison dite est « ne publie pas » au lieu de « ne diffuse aucun taux » ;
  aucun chiffre n'est perdu, la ligne de l'option est vide. Inscrit au tableau des dettes.
- La définition du champ `insertion` montrée au modèle cite « la table insertion_ligne » (texte de la table `champ`,
  inchangé pour ne rien changer à la sortie). Jargon préexistant, au lot d'affichage (P12).

## 10. Écarts au contrat, écrits

Décidés au plan (D1 à D7) ou nécessaires à la migration, aucun n'élargit ce que voit l'élève :
- périmètre restreint aux débouchés (D1, section 3) ;
- `fait.non_diffuse` et `lien.ordre` (D4) ;
- `source.licence_etablie` et `licence_motif`, et la valeur `ouverte_info_publique` (D3) ;
- `compatibilite.type_source` : le type que la source donne au noeud, pour la règle de 6.1 « le type de la source doit
  correspondre au type de la fiche » ;
- tables `regle` (T-REGLE) et `projection_lecture` (pont de migration, à retirer quand les lecteurs liront les faits
  eux-mêmes) ;
- `noeud.attributs_json` : la description de la ligne de source (périmètre), rendue à l'identique ;
- familles `capacite` et `contexte` ajoutées à `poursuite`, `insertion`, `reussite` ;
- la fraîcheur se lit au moment de la lecture (année courante moins 8), pas à la construction ;
- `lien.regle_id` garde la règle qui a créé le lien ; la règle qui le met à relire est dans `motif` ;
- `lien.raison_affichee` : la raison montrée quand un rejet cache un chiffre (décision humaine, versionnée) ;
- **amendement P1 bis v1.2** (section 6) : un relâchement d'une règle validée, à valider par Matteo avant la prod.

## 11. Mise en prod (go séparé de Matteo, avec sa validation de l'amendement P1 bis v1.2)

**Ne pas merger la PR avant l'envoi de la base sur le volume.** Le code de la branche ne lit plus l'ancienne base (vues
absentes), et `ATTENDU["base_sha256"]` (`src/api/v2.py`) épingle la nouvelle : un merge seul couperait le v2. Même
séquence que le correctif des bachelors (`docs/correctifs/2026-10-02-bachelors-ingenieur/RAPPORT.md`, section 7) :

1. fait : décisions de Matteo dans `liens_releves.csv`, reconstruction, preuve et épingles à jour dans la PR ; reste sa
   validation de l'amendement P1 bis v1.2 ;
2. envoi sur le volume, dans un dossier neuf (ex. `/base_c_2026100x/`), sans `--overwrite` ; l'ancienne base reste ;
3. `railway variables --set ORIENTIA_BASE_C_PATH=... --skip-deploys` ;
4. merge, aussitôt après ;
5. témoins : `/health` (`base_sha_fichier`, `base_empreinte`, `src_v2_sha 54c2ee199c5c`), canary, un tour réel sur une
   fiche à insertion et une fiche PASS (seul coût, sur go).

Retour arrière : variable remise sur `data/embeddings/base_c_20261002/base_etape_c.sqlite`, puis revert du merge.

## 12. Fichiers

- Code : `src/collect/graphe_debouches.py` ; `src/base_c/__init__.py` (schéma) ; `src/collect/base_etape_c.py`
  (construction, contrôles, `--ecrire-reference-derive`) ; lecteurs listés en section 1.
- Références : `data/reference/debouches/`.
- Preuve et relecture : `docs/debouches/socle/` (`preuve_socle.py`, `references.py`, `relecture.py`,
  `mesures/preuve.json`, `relecture_liens.md` et `.csv`, `tirage_exact_code.csv` et `.json`).
- Tests : `tests/test_socle_debouches.py` ; `tests/test_etape_c.py` et `tests/api/test_fiches_route.py`, adaptés aux
  vues.
- Base locale : `data/processed/base_etape_c.sqlite` reconstruite ; l'ancienne est gardée en
  `*.avant-socle-2026-10-02` (hors git).
