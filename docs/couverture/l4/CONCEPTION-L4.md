# Lot L4 de la couverture totale : formations spécifiques (conception du 27/10/2026)

Ordre 2026-10-27-1555 (train P2). 0 USD, aucun banc. Branche `feat/couverture-l4-specifiques`, empilée sur
`feat/couverture-l3-licences-but`. Règle 13 : chaque chiffre cite sa mesure ; ce qui n'est pas mesuré est dit « supposé ».

## 0. Ce qui est déjà fait dans le lot

- Relecture L3 recopiée (13655, commit 0bb398cc) ; B181 réglé (c7ce5cbd) ; passe 0 construite, tous contrôles verts,
  faits de L3, P1 et v2p inchangés, référence de dérive +44 (8506e3e8, `attendus_derive_l4.json`).

## 1. Ce qui manque à la base (mesure de référence)

`mesures/inventaire_l4.json` (`inventaire_l4.py`, contre la base L3) : 3 912 fiches Parcoursup absentes, dont 3 831 dans
les filières du lot. Après la passe 0, les 67 fiches tranchées en 13655 sont entrées ; restent 9 licences sans secteur
(dehors, 13655) et 5 CPGE (préparation ENS arts et design, exclusion X01 écrite).

| Type (intitulé Parcoursup) | Fiches | Spécialités distinctes | Type proposé | Domaine proposé |
|---|---|---|---|---|
| Écoles d'ingénieurs (bac + 5 et bac + 3) | 545 | 2 | `ecole_ingenieur` (T08, existe) | ingénieur, par type |
| Certificats de spécialisation (scolaire et apprentissage) | 691 | 29 | `autre`, type calculé `cs` (existe) | par spécialité, NSF du RNCP |
| CS agricoles | 241 | 25 | idem | par spécialité, NSF du RNCP |
| Formations professionnelles (titres pro, certifications RNCP) | 604 | 96 | `titre_pro` (T11 en type 599 sur 604) | par spécialité, NSF du RNCP |
| Diplômes d'État du travail social (EFTS) | 450 | 4 | `efts` (neuf) | sciences humaines, NSF 332 |
| DN MADE | 329 | 14 | `dn_made` (neuf) | arts, par type |
| DNA et écoles supérieures d'art | 93 | 3 | `dna`, `ecole_art` (neufs) | arts, par type |
| DEUST | 158 | 31 | `deust` (neuf) | par spécialité, NSF du RNCP |
| BPJEPS, DEJEPS | 151 | 14 | `bpjeps`, `dejeps` (neufs) | sport, par type |
| FCIL | 102 | spécialité dans le détail | `fcil` (neuf) | par spécialité, NSF du RNCP si elle existe, sinon dehors |
| Sciences Po, IEP | 46 | 2 | `iep` (neuf) | droit, par type |
| Autres (mise à niveau, CPES, DU, DE, CMI, architecture, cuisine, LP, DSP...) | 456 | | `autre` | voir section 4 |

Mesure du typage (27/10, corpus 39de9af5c31a) : l'intitulé de chaque type commence par un préfixe stable (« DN MADE »,
« BPJEPS », « FCIL », « DEUST », « Diplôme National d'Art », « Sciences Po / Instituts d'études politiques ») ; les règles
neuves lisent l'intitulé et sont rangées juste avant T99, comme T12 à T14 : elles ne typent que ce qui tomberait en
« autre ». Les fiches déjà en base que ces règles retyperaient sont comptées à la construction (attendu : quelques
unités, chacune nommée dans le rapport).

## 2. Domaine : une source officielle par fiche, jamais l'intitulé

Le domaine du corpus de ces fiches vient du classement d'avant le graphe (« anterieur », mots-clés) : il range
« Animation-gestion de projets dans le secteur sportif » en éco-gestion (mesure du 27/10). Il n'est pas lu.

Deux règles, selon le type :
- **par type**, pour les types d'un seul domaine (EFTS, DN MADE, DNA, écoles d'art, BPJEPS, DEJEPS, IEP, écoles
  d'ingénieurs) : un poste par type, écrit dans la table et proposé à la relecture ;
- **par spécialité**, pour les types de plusieurs domaines (CS, CS agricoles, titres pro, DEUST, FCIL, DSP) : la
  spécialité est rapprochée d'une fiche du RNCP (export France compétences du 05/10/2026, archivé :
  `data/raw/metiers/rncp_export_fiches_csv_2026-10-05.zip`, sha 1cb8def69658, Licence Ouverte), par l'action Onisep de la
  même UAI quand elle existe (lien RNCP de la formation), sinon par égalité normée de l'intitulé dans le bon type de
  certification (aucun rapprochement par ressemblance) ; le code NSF de la fiche RNCP donne le groupe, le groupe donne la
  clé d'affichage (`affiche_comme.csv`, lignes NSF existantes). Une spécialité sans fiche RNCP, ou dont le groupe n'a pas
  de ligne d'affichage, reste dehors, comptée par cause.

Table produite par script, jamais tapée : `data/reference/domaines/specifiques_nsf.csv` (type, spécialité, groupe NSF,
preuve : numéro RNCP et chemin du rapprochement, statut `propose`), relue par Matteo dans la relecture groupée. Le
rangement d'une fiche suit le statut de sa ligne, comme les BTS (`bts_nsf.csv`, lot L1).

Mesure du rattachement Onisep (`mesures/onisep_l4.json`, même UAI, type compatible) : DN MADE 308 sur 329, EFTS 375 sur
450, IEP 44 sur 46, CS scolaires 358 sur 691, CS agricoles 0 sur 241 (absents du fichier de l'enseignement supérieur),
titres pro 55 sur 608, DEUST 12 sur 158, BPJEPS 13 sur 148. D'où le rapprochement direct au RNCP pour le reste.

## 3. Spécialité des écoles d'ingénieurs

Parcoursup ne dit pas la spécialité pour 499 des 545 fiches (intitulé « Formation d'ingénieur Bac + 5 », mesure de
l'ordre). Source : les diplômes d'ingénieur qu'Onisep publie à la même UAI (type « diplôme d'ingénieur », intitulé
officiel avec sa spécialité). Mesure (`mesures/inventaire_l4.json`) : un seul diplôme à l'UAI pour 318 fiches, plusieurs
pour 102, aucun pour 125. Règle :
- un diplôme : sa spécialité est celle du diplôme (preuve : l'action Onisep) ;
- plusieurs : la fiche mène aux diplômes de l'école, tous listés, aucun choisi (une prépa intégrée débouche sur le choix
  d'une spécialité) ;
- aucun : dit, jamais comblé.
L'insertion suit la règle existante (`insertion.py`, un seul diplôme d'ingénieur InserSup de l'école, sinon non
disponible avec sa raison).

## 4. Les « autres »

Typés `autre` ; domaine par spécialité RNCP quand l'intitulé désigne une certification (DSP, licences professionnelles par
leur mention), sinon dehors pour ce lot et comptés par intitulé : mise à niveau (59), CPES (20), classes préparatoires aux
études supérieures (39), année préparatoire (26), diplômes d'université et d'établissement (88), CMI (59, licence
renforcée : rangement par sa discipline à décider). L'architecture (ENSA, 42 « Formations Bac + 5 ») est un domaine sans
clé d'affichage aujourd'hui : question à la relecture.

## 5. Chaînes de procédure

Quatre fichiers de données, au format de `src/v2/sante_chaine.json` et `prepas_chaine.json` (sources, empreintes,
règles citées), écrits dans `docs/couverture/l4/chaines/` et non dans `src/v2` (consigne de l'ordre ; Jarvis, 27/10) :
droit (licence, CRFPA, ENM, notariat), travail social (diplômes d'État, admission, durée, stages), écoles d'art (DN MADE,
DNA, DNSEP, admission), IEP (concours commun, Sciences Po Paris, durée, grade). Ils passent dans `src/v2` avec la
version P1 (BACKLOG).

## 6. Insertion : dire, jamais combler

Aucune source ouverte d'insertion par formation pour l'EFTS, le DN MADE, le BPJEPS, le FCIL, le DEUST (InserSup ne publie
pas ces types, mesure du 27/10 sur `insersup_diplomes_ensemble_2023_2024.csv` ; le jeu InserJeunes local ne porte que les
BTS). La raison est écrite par type (`insertion.SANS_SOURCE`, comme la CPGE). DNA et IEP : InserSup publie des « diplômes
visés » ; rattachement à mesurer, sinon dit.

## 7. Contrôles et témoins

- Lot `L4` dans `controles_lots.csv`, contrôle par fiche (liste `l4_perimetre.csv` écrite par script) ; témoin rouge
  `ORIENTIA_SABOTAGE_C=l4_mauvais_domaine` (un EFTS rangé en éco-gestion).
- Faits antérieurs : `verifier_faits_inchanges.py` contre la passe 0, L3, P1 et la v2p ; attendus écrits avant le geste.
- Test d'accès par type (`spec_acces_l4.json`) : les types neufs ne sont ni filtrables ni exclus dans `src/v2`, qui refuse
  d'ouvrir une telle base (`outils.verifier_types`) ; le test d'accès les joue avec la clé de spécification
  `"types_neufs": true` (levier existant `types_figes`, écrit dans la sortie), comme `"perimetre": false` pour B180, et ne
  filtre jamais par un type neuf. La reprise dans `src/v2` (TypeFormation, TYPES_PHRASE) part avec la version P1.
- Cas demandé par Matteo (13655) : « droit et maths » fait remonter la double Droit-Mathématiques.

## 8. Ordre d'exécution

1. Table des types ; table `specifiques_nsf.csv` par script ; inclusion (mode `specifique`) et rangement.
2. Passe 1 : construction, contrôles, dérive (attendu écrit avant).
3. Spécialités des écoles d'ingénieurs ; chaînes ; complétude ; test d'accès ; relecture ; BACKLOG B220 à B229 ; PR.
