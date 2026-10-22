# Relecture du lot 1 éco-gestion, pour Matteo

Liste générée par `docs/domaines/eco_gestion/lot1/relecture_lot1.py` depuis la base du lot (canonique e647673e9a36, références 7633588fd8c9). Rien de ce qui suit n'est montré à un élève avant ta réponse : tout est « proposé ». Tant qu'une ligne n'est pas validée, la formation existe dans la base et se trouve par son nom, mais n'est pas rangée dans « Économie et gestion » (filtre par domaine) et ne montre pas de métiers.

**Base de simulation.** Pour que tu voies en une seule passe tout ce qui sera montré, cette liste est tirée d'une base où tes validations des sections 1, 2 et 4 et la règle du fil (sections 5 et 6) sont simulées : sans elles, les doubles licences n'atteindraient pas leur seconde mention, et leurs métiers ne paraîtraient pas. La simulation n'est jamais livrée : seule ta réponse valide une ligne.

**Comment répondre.** Section par section : « ok » (toutes les recos), ou les lignes à changer. Ta réponse est recopiée dans les fichiers de référence avec ton message ; un agent ne valide jamais une ligne.

## 1. Rangement des formations sans mention nationale : 6 règles, 833 formations

Prépas, écoles de commerce, DCG, Dauphine : pas de mention de licence ni de secteur MonMaster, donc un poste de nomenclature choisi par type (comme MPSI en NSF 114, validé en 11302). Tous ces postes s'affichent « Économie et gestion » par une ligne déjà validée (sous-domaine NSF 31, 11302 ; secteur 62 par la discipline 02). Reco : valider les six.

| regle | type | entree | poste | fiches | exemples |
|---|---|---|---|---|---|
| EG-CPGE | cpge | E05 | NSF 310 Spécialités plurivalentes des échanges et de la gestion (y compris administration générale des entreprises et des collectivités) | 360 | psup:10059 CPGE - ENS Cachan D2 ; psup:10089 CPGE - ECT - Option technologique |
| EG-CUPGE | cupge | E09 | NSF 310 Spécialités plurivalentes des échanges et de la gestion (y compris administration générale des entreprises et des collectivités) | 3 | psup:12483 CUPGE - Préparation aux concours des écoles de commerce, Parcours Econ ; psup:12484 CUPGE - Préparation aux concours des écoles de commerce, Parcours Gest |
| EG-PREPA | autre | E09 | NSF 310 Spécialités plurivalentes des échanges et de la gestion (y compris administration générale des entreprises et des collectivités) | 6 | psup:21163 Cycle pluridisciplinaire d'Études Supérieures - Economie, société et d ; psup:24396 Classe préparatoire aux études supérieures - Sciences économiques |
| EG-ECOLE | autre | E06 | NSF 310 Spécialités plurivalentes des échanges et de la gestion (y compris administration générale des entreprises et des collectivités) | 259 | psup:12042 Formation des écoles de commerce et de management Bac + 3 ; psup:12043 Formation des écoles de commerce et de management Bac + 3 |
| EG-DCG | autre | E07 | NSF 314 Comptabilité, gestion | 200 | psup:10042 Diplôme de Comptabilité et de Gestion ; psup:10097 Diplôme de Comptabilité et de Gestion |
| EG-DAUPHINE | autre | E08 | SISE 62 Pluridisciplinaire sciences économiques et gestion | 5 | psup:25813 Formation valant grade de licence - Sciences des Organisations - Paris ; psup:25817 Formation valant grade de licence - Sciences des Organisations - Paris |

Réponse : ok / lignes à changer.

## 2. Affichage de la discipline 31 (masters Monnaie, banque, finance, assurance)

Discipline SISE 31 « Pluridisciplinaire droit, sciences économiques, AES », secteur 63 : 90 masters MBFA dans la base (la mention AEI du même secteur est exclue, ta décision Q2). Ligne actuelle : affichage « eco_gestion », statut `valide` (pluridisciplinaire droit, économie, AES). Reco : valider « Économie et gestion ». Sans elle, ces 90 masters existent mais ne sortent pas d'une recherche filtrée « Économie et gestion », et leur insertion reste à relire.

Réponse : ok / autre libellé.

## 3. NSF 122 (économie)

Rangements vers le groupe NSF 122 dans la base du lot : 0. Aucune formation du lot 1 n'en dépend (les prépas et écoles sont en 310, le DCG en 314) : rien à relire dans ce lot. La ligne reste `propose` pour le lot 2.

## 4. Doubles licences et doubles diplômes : 62 formations

Une double licence a deux domaines principaux, un par mention (ordre de l'intitulé, 11313). Un « double diplôme » licence plus autre chose (DU, BTS, diplôme étranger) garde le seul domaine de sa mention (Q6, 11295). Reco : valider toutes les lignes.

| fiche | intitule | classe | mentions | reco |
|---|---|---|---|---|
| psup:4137 | Double licence - Economie / Droit - parcours double diplômant en Economie et en Droit | double_licence | Economie / Droit | valider |
| psup:5040 | Double licence - Economie et gestion / Langues étrangères appliquées - Double Licence : Ec | double_licence | Economie et gestion / Langues étrangères appliquées | valider |
| psup:6334 | Double licence - Droit / Economie - Droit, Economie | double_licence | Droit / Economie | valider |
| psup:8515 | Double licence - Langues étrangères appliquées / Gestion - Double Licence Langues Etrangèr | double_licence | Langues étrangères appliquées / Gestion | valider |
| psup:8517 | Double licence - Langues étrangères appliquées / Gestion - Double Licence Langues Etrangèr | double_licence | Langues étrangères appliquées / Gestion | valider |
| psup:8518 | Double licence - Langues étrangères appliquées / Gestion - Double Licence Langues Etrangèr | double_licence | Langues étrangères appliquées / Gestion | valider |
| psup:8520 | Double licence - Langues étrangères appliquées / Gestion - Double Licence Langues Etrangèr | double_licence | Langues étrangères appliquées / Gestion | valider |
| psup:8522 | Double licence - Langues étrangères appliquées / Gestion - Double Licence Langues Etrangèr | double_licence | Langues étrangères appliquées / Gestion | valider |
| psup:8524 | Double licence - Langues étrangères appliquées / Gestion - Double Licence Langues Etrangèr | double_licence | Langues étrangères appliquées / Gestion | valider |
| psup:8526 | Double licence - Langues étrangères appliquées / Gestion - Double Licence Langues Etrangèr | double_licence | Langues étrangères appliquées / Gestion | valider |
| psup:8528 | Double licence - Langues étrangères appliquées / Gestion - Double Licence Langues Etrangèr | double_licence | Langues étrangères appliquées / Gestion | valider |
| psup:9205 | Double licence - Droit / Economie - Droit - Economie | double_licence | Droit / Economie | valider |
| psup:9215 | Double licence - Droit / Gestion - Droit - Gestion | double_licence | Droit / Gestion | valider |
| psup:12935 | Licence - Double diplôme - Licence Economie et gestion - Parcours Langues et Civilisations | licence_plus_autre | (la mention de la fiche) | valider |
| psup:12936 | Licence - Double diplôme - Licence Economie et gestion - Parcours Langues et Civilisations | licence_plus_autre | (la mention de la fiche) | valider |
| psup:13800 | Double licence - Droit / Gestion - parcours double diplômant en Droit et en Gestion | double_licence | Droit / Gestion | valider |
| psup:13933 | Double licence - Economie et gestion / Langues étrangères appliquées - Double Licence : Ec | double_licence | Economie et gestion / Langues étrangères appliquées | valider |
| psup:14695 | Licence - Double diplôme - Licence Economie et gestion - Double diplôme Licence Management | licence_plus_autre | (la mention de la fiche) | valider |
| psup:15111 | Double licence - Economie et gestion / Sociologie -  Double licence Sociologie Economie | double_licence | Economie et gestion / Sociologie | valider |
| psup:15914 | Double licence - Cinéma / Gestion - Cinéma : pratique et esthétique - Gestion | double_licence | Cinéma / Gestion | valider (Cinéma absente de la liste nationale, présente dans InserSup) |
| psup:16554 | Double licence - Sociologie / Economie et gestion - Economie et gestion / sociologie | double_licence | Sociologie / Economie et gestion | valider |
| psup:16675 | Licence - Double diplôme - Licence Economie et gestion - Parcours Langues et Civilisations | licence_plus_autre | (la mention de la fiche) | valider |
| psup:16694 | Double licence - Langues étrangères appliquées / Gestion - Double Licence Langues Etrangèr | double_licence | Langues étrangères appliquées / Gestion | valider |
| psup:17155 | Double licence - Géographie et aménagement / Economie - Géographie - Economie | double_licence | Géographie et aménagement / Economie | valider |
| psup:17156 | Double licence - Economie / Histoire - Economie - Histoire | double_licence | Economie / Histoire | valider |
| psup:17334 | Licence - Double diplôme - Licence Economie et gestion - Double diplôme Licence Management | licence_plus_autre | (la mention de la fiche) | valider |
| psup:17600 | Double licence - Langues étrangères appliquées / Economie et gestion - Double licence LEA  | double_licence | Langues étrangères appliquées / Economie et gestion | valider |
| psup:18455 | Double licence - Langues étrangères appliquées / Gestion - Double Licence Langues Etrangèr | double_licence | Langues étrangères appliquées / Gestion | valider |
| psup:18495 | Double licence - Droit / Economie et gestion - Double licence Droit et Economie | double_licence | Droit / Economie et gestion | valider |
| psup:18560 | Double licence - Droit / Economie et gestion - Double Licence : Droit/Economie-Gestion | double_licence | Droit / Economie et gestion | valider |
| psup:18774 | Double licence - Economie et gestion / Géographie et aménagement - Double licence Economie | double_licence | Economie et gestion / Géographie et aménagement | valider |
| psup:18844 | Double licence - Economie / Géographie et aménagement - Double licence Economie Géographie | double_licence | Economie / Géographie et aménagement | valider |
| psup:19667 | Double licence - Philosophie / Economie - Philosophie - Economie | double_licence | Philosophie / Economie | valider |
| psup:23595 | Double licence - Science politique / Economie - Science Politique - Economie | double_licence | Science politique / Economie | valider |
| psup:23598 | Licence - Double diplôme - Licence Economie et gestion - Franco-allemand | licence_plus_autre | (la mention de la fiche) | valider |
| psup:23907 | Double licence - Droit / Economie et gestion - | double_licence | Droit / Economie et gestion | valider |
| psup:24462 | Double licence - Droit / Economie et gestion - Double licence mention Droit - mention Econ | double_licence | Droit / Economie et gestion | valider |
| psup:27500 | Double licence - Droit / Economie et gestion - Double Licence Droit / Economie-Gestion | double_licence | Droit / Economie et gestion | valider |
| psup:28365 | Double licence - Droit / Economie et gestion - Double Licence Droit - Economie et gestion | double_licence | Droit / Economie et gestion | valider |
| psup:28662 | Double licence - Droit / Economie et gestion - | double_licence | Droit / Economie et gestion | valider |
| psup:30131 | Double licence - Economie / Philosophie - Economie - Philosophie | double_licence | Economie / Philosophie | valider |
| psup:35967 | Licence - Double diplôme - Licence Gestion - BSc in Global Management | licence_plus_autre | (la mention de la fiche) | valider |
| psup:39264 | Licence - Double diplôme - Licence Economie et gestion - DPI en partenariat avec l'Univers | licence_plus_autre | (la mention de la fiche) | valider |
| psup:39331 | Licence - Double diplôme - Licence Economie et gestion - Collège d'économie filière ingéni | licence_plus_autre | (la mention de la fiche) | valider |
| psup:39332 | Licence - Double diplôme - Licence Economie et gestion - Collège d'économie filière économ | licence_plus_autre | (la mention de la fiche) | valider |
| psup:39489 | Double licence - Droit / Economie et gestion - à l'international | double_licence | Droit / Economie et gestion | valider |
| psup:42878 | Double licence - Droit / Economie et gestion - | double_licence | Droit / Economie et gestion | valider |
| psup:42964 | Double licence - Droit / Gestion - Droit - Gestion | double_licence | Droit / Gestion | valider |
| psup:42967 | Double licence - Droit / Gestion - Droit - Gestion | double_licence | Droit / Gestion | valider |
| psup:43311 | Licence - Double diplôme - Licence Economie et gestion - Licence 1 Economie et gestion + D | licence_plus_autre | (la mention de la fiche) | valider |
| psup:43332 | Licence - Double diplôme - Licence Economie et gestion - Licence Economie et gestion + DU  | licence_plus_autre | (la mention de la fiche) | valider |
| psup:44423 | Double licence - Droit / Economie et gestion - Double licence Droit / Economie et gestion | double_licence | Droit / Economie et gestion | valider |
| psup:44432 | Double licence - Economie et gestion / Langues étrangères appliquées - Double licence Econ | double_licence | Economie et gestion / Langues étrangères appliquées | valider |
| psup:47243 | Double licence - Droit / Economie et gestion - Droit / Economie et gestion | double_licence | Droit / Economie et gestion | valider |
| psup:47499 | Double licence - Science politique / Economie et gestion - | double_licence | Science politique / Economie et gestion | valider |
| psup:47501 | Licence - Double diplôme - Licence Economie et gestion - Cursus Étoile | licence_plus_autre | (la mention de la fiche) | valider |
| psup:47502 | Licence - Double diplôme - Licence Economie et gestion - Sciences numériques pour l'économ | licence_plus_autre | (la mention de la fiche) | valider |
| psup:48160 | Licence - Double diplôme - Licence Gestion - Collège de Management de la Sorbonne | licence_plus_autre | (la mention de la fiche) | valider |
| psup:48192 | Double licence - Histoire / Gestion - Histoire - Gestion | double_licence | Histoire / Gestion | valider |
| psup:49109 | Double licence - Langues étrangères appliquées / Economie et gestion - Anglais, Espagnol | double_licence | Langues étrangères appliquées / Economie et gestion | valider |
| psup:49110 | Double licence - Langues étrangères appliquées / Economie et gestion - Anglais, Allemand | double_licence | Langues étrangères appliquées / Economie et gestion | valider |
| psup:49889 | Licence - Double diplôme - Licence Gestion - BTS Comptabilité - Parcours Comptabilité – Co | licence_plus_autre | (la mention de la fiche) | valider |

Réponse : ok / lignes à changer.

## 5. Doubles licences, seconde mention vers la liste officielle des masters : 47 liens (tous)

Règle validée sur les doubles des maths (11360), pas encore étendue à l'éco-gestion. Sans elle, une double licence n'est reliée qu'aux masters compatibles avec la mention de sa filière Parcoursup. Reco : valider.

| fiche | seconde_mention |
|---|---|
| psup:13800 | Gestion |
| psup:13933 | Langues étrangères appliquées |
| psup:15111 | Sociologie |
| psup:15914 | Gestion |
| psup:16554 | Economie et gestion |
| psup:16694 | Gestion |
| psup:17155 | Economie |
| psup:17156 | Histoire |
| psup:17600 | Economie et gestion |
| psup:18455 | Gestion |
| psup:18495 | Economie et gestion |
| psup:18560 | Economie et gestion |
| psup:18774 | Géographie et aménagement |
| psup:18844 | Géographie et aménagement |
| psup:19667 | Economie |
| psup:23595 | Economie |
| psup:23907 | Economie et gestion |
| psup:24462 | Economie et gestion |
| psup:27500 | Economie et gestion |
| psup:28365 | Economie et gestion |
| psup:28662 | Economie et gestion |
| psup:30131 | Philosophie |
| psup:39489 | Economie et gestion |
| psup:4137 | Droit |
| psup:42878 | Economie et gestion |
| psup:42964 | Gestion |
| psup:42967 | Gestion |
| psup:44423 | Economie et gestion |
| psup:44432 | Langues étrangères appliquées |
| psup:47243 | Economie et gestion |
| psup:47248 | Economie et gestion |
| psup:47499 | Economie et gestion |
| psup:48192 | Gestion |
| psup:49109 | Economie et gestion |
| psup:49110 | Economie et gestion |
| psup:5040 | Langues étrangères appliquées |
| psup:6334 | Economie |
| psup:8515 | Gestion |
| psup:8517 | Gestion |
| psup:8518 | Gestion |
| psup:8520 | Gestion |
| psup:8522 | Gestion |
| psup:8524 | Gestion |
| psup:8526 | Gestion |
| psup:8528 | Gestion |
| psup:9205 | Economie |
| psup:9215 | Gestion |

Réponse : ok / lignes à changer.

## 6. Insertion des masters éco-gestion : 43 sur 1111 rattachements (43 mentions, au moins une par mention, graine 20261022)

Même règle que les masters des maths (11360) et de l'info (11784) : ligne InserSup du même établissement et de la même mention. À vérifier : la ligne InserSup est bien celle du master ; le chiffre concerne toute la mention dans l'établissement.

| fiche | etablissement | mention | ligne_insersup | promotion | sortants | taux_emploi_12_mois | uai_different |
|---|---|---|---|---|---|---|---|
| mm:1800621A8WRA | Université de Strasbourg | ADMINISTRATION ECONOMIQUE ET SOCIALE | ADMINISTRATION ECONOMIQUE ET SOCIALE (Université de Strasbourg) | 2024 | 27 | 48.15 |  |
| mm:2200246TU72V | Université Jean Monnet | ANALYSE ET POLITIQUE ECONOMIQUE | ANALYSE ET POLITIQUE ECONOMIQUE (Université Jean Monnet) | 2024 | 32 | 62.5 |  |
| mm:2000197QAPDZ | Université de Lille | COMMERCE ET DISTRIBUTION | COMMERCE ET DISTRIBUTION (Université de Lille) | 2024 | 127 | 64.57 |  |
| mm:2200195NRCK1 | Université Jean Moulin - Lyon 3 | COMPTABILITE-CONTROLE-AUDIT | COMPTABILITE-CONTROLE-AUDIT (Université Jean Moulin - Lyon 3) | 2024 | 47 | 63.83 |  |
| mm:1601113R8QCV | Université de Bordeaux | CONTROLE DE GESTION ET AUDIT ORGANISATIONNEL | CONTROLE DE GESTION ET AUDIT ORGANISATIONNEL (Université de Bordeaux) | 2024 | 21 | 57.14 |  |
| mm:1601394W23HQ | Université Claude Bernard - Lyon 1 | ECONOMETRIE, STATISTIQUES | ECONOMETRIE, STATISTIQUES (Université Claude Bernard - Lyon 1) | 2024 | 46 | 54.35 |  |
| mm:2100110VCJRW | Université de Montpellier | ECONOMIE | ECONOMIE (Université de Montpellier) | 2024 | 54 | 50 |  |
| mm:1702863NEXRN | Université d'Angers | ECONOMIE APPLIQUEE | ECONOMIE APPLIQUEE (Université d'Angers) | 2023,2024 | 32 | 71.88 |  |
| mm:1405415MBV5X | Université Sorbonne Paris Nord | ECONOMIE DE L'ENTREPRISE ET DES MARCHES | ECONOMIE DE L'ENTREPRISE ET DES MARCHES (Université Sorbonne Paris Nord) | 2024 | 90 | 57.78 |  |
| mm:1402745Y3QZ7 | Université Paris Nanterre | ECONOMIE DE L'ENVIRONNEMENT, DE L'ENERGIE ET DES TRANSPORTS | ECONOMIE DE L'ENVIRONNEMENT, DE L'ENERGIE ET DES TRANSPORTS (Université Paris Nanterre) | 2022,2023 | 13 | non diffusé |  |
| mm:1900235FLQD2 | Université Paris Cité | ECONOMIE DE LA SANTE | ECONOMIE DE LA SANTE (Université Paris Cité) | 2023,2024 | 15 | non diffusé |  |
| mm:1503436V1DJR | Université Paris 8 - Vincennes - Saint-Denis | ECONOMIE DES ORGANISATIONS | ECONOMIE DES ORGANISATIONS (Université Paris 8) | 2024 | 24 | 54.17 |  |
| mm:1601552TMUF4 | Université Grenoble Alpes | ECONOMIE DU DEVELOPPEMENT | ECONOMIE DU DEVELOPPEMENT (Université Grenoble Alpes) | 2024 | 26 | 46.15 |  |
| mm:1401609NR7ZE | Université Paris Nanterre | ECONOMIE DU DROIT | ECONOMIE DU DROIT (Université Paris Nanterre) | 2023,2024 | 8 | non diffusé |  |
| mm:1601371WQDMU | Université Lumière - Lyon 2 | ECONOMIE DU TRAVAIL ET DES RESSOURCES HUMAINES | ECONOMIE DU TRAVAIL ET DES RESSOURCES HUMAINES (Université Lumière - Lyon 2) | 2023,2024 | 30 | 76.67 |  |
| mm:1502760KECTN | Université de Lille | ECONOMIE ET MANAGEMENT PUBLICS | ECONOMIE ET MANAGEMENT PUBLICS (Université de Lille) | 2024 | 52 | 69.23 |  |
| mm:2000198RJNEA | Institut catholique de Lille | ECONOMIE ET PILOTAGE DES ENTREPRISES | ECONOMIE ET PILOTAGE DES ENTREPRISES (Institut catholique de Lille) | 2023,2024 | 47 | 57.45 |  |
| mm:1502754D1XJR | Université Paris-Est Créteil | ECONOMIE INTERNATIONALE | ECONOMIE INTERNATIONALE (Université Paris-Est Créteil) | 2023,2024 | 25 | 44 |  |
| mm:1602861RIAX4 | Université Lumière - Lyon 2 | ECONOMIE SOCIALE ET SOLIDAIRE | ECONOMIE SOCIALE ET SOLIDAIRE (Université Lumière - Lyon 2) | 2024 | 24 | 75 |  |
| mm:1501391XCKVQ | Université de Montpellier | ENTREPRENEURIAT ET MANAGEMENT DE PROJETS | ENTREPRENEURIAT ET MANAGEMENT DE PROJETS (Université de Montpellier) | 2023,2024 | 37 | 72.97 |  |
| mm:1604343WADF8 | Université Paris 1 - Panthéon Sorbonne | ETUDES DU DEVELOPPEMENT | ETUDES DU DEVELOPPEMENT (Université Paris 1 - Panthéon Sorbonne) | 2024 | 92 | 63.04 |  |
| mm:2000215JPBKJ | Université Paris-Saclay | ETUDES DU DEVELOPPEMENT ET DE L'ENVIRONNEMENT | ETUDES DU DEVELOPPEMENT ET DE L'ENVIRONNEMENT (Université Paris-Saclay) | 2024 | 42 | 54.76 |  |
| mm:1402953Z6Y2B | Université Paris Nanterre | FINANCE | FINANCE (Université Paris Nanterre) | 2024 | 46 | 69.57 |  |
| mm:1701680CY57C | Université d'Angers | GESTION DE PATRIMOINE | GESTION DE PATRIMOINE (Université d'Angers) | 2023,2024 | 29 | 79.31 |  |
| mm:1502675TFG86 | Université Paris-Saclay | GESTION DE PRODUCTION, LOGISTIQUE, ACHATS | GESTION DE PRODUCTION, LOGISTIQUE, ACHATS (Université Paris-Saclay) | 2024 | 85 | 68.24 |  |
| mm:1800799UWLKG | Aix-Marseille Université | GESTION DES RESSOURCES HUMAINES | GESTION DES RESSOURCES HUMAINES (Aix-Marseille Université) | 2024 | 80 | 78.75 |  |
| mm:1701766W6IL7 | Facultés libres de l'Ouest | INNOVATION, ENTREPRISE ET SOCIETE | INNOVATION, ENTREPRISE ET SOCIETE (Facultés libres de l'Ouest) | 2024 | 33 | 78.79 |  |
| mm:1800780Y7WE4 | Université de Poitiers | INTELLIGENCE ECONOMIQUE | INTELLIGENCE ECONOMIQUE (Université de Poitiers) | 2024 | 31 | 51.61 |  |
| mm:1603064LD5VC | Université Savoie Mont Blanc | MANAGEMENT | MANAGEMENT (Université Savoie Mont Blanc) | 2024 | 155 | 55.48 |  |
| mm:1800201U5PM7 | Université de Lorraine | MANAGEMENT DE L'INNOVATION | MANAGEMENT DE L'INNOVATION (Université de Lorraine) | 2024 | 35 | 48.57 |  |
| mm:1603008AIBV6 | Université de Limoges | MANAGEMENT DES ORGANISATIONS DE SANTE | MANAGEMENT DES ORGANISATIONS DE SANTE (Université de Limoges) | 2024 | 7 | non diffusé |  |
| mm:1501067V1G28 | Université de Montpellier | MANAGEMENT DES PME-PMI | MANAGEMENT DES PME-PMI (Université de Montpellier) | 2024 | 22 | 50 |  |
| mm:1502786NDA5Y | Université de Montpellier | MANAGEMENT DES SYSTEMES D'INFORMATION | MANAGEMENT DES SYSTEMES D'INFORMATION (Université de Montpellier) | 2024 | 108 | 75.93 |  |
| mm:1601861DUKDL | Université Toulouse Capitole | MANAGEMENT ET ADMINISTRATION DES ENTREPRISES | MANAGEMENT ET ADMINISTRATION DES ENTREPRISES (Université Toulouse Capitole) | 2024 | 136 | 79.41 |  |
| mm:1703199D7LF5 | Université de Caen Normandie | MANAGEMENT ET COMMERCE INTERNATIONAL | MANAGEMENT ET COMMERCE INTERNATIONAL (Université de Caen Normandie) | 2024 | 47 | 57.45 |  |
| mm:1501696DL1EW | Université de Montpellier | MANAGEMENT PUBLIC | MANAGEMENT PUBLIC (Université de Montpellier) | 2024 | 21 | 71.43 |  |
| mm:1603165W3EVS | Université Jean Moulin - Lyon 3 | MANAGEMENT SECTORIEL | MANAGEMENT SECTORIEL (Université Jean Moulin - Lyon 3) | 2024 | 184 | 75 |  |
| mm:1702673GHAM2 | Université Clermont Auvergne | MANAGEMENT STRATEGIQUE | MANAGEMENT STRATEGIQUE (Université Clermont Auvergne) | 2024 | 36 | 86.11 |  |
| mm:1601186VHYG4 | Institut polytechnique de Grenoble | MARKETING, VENTE | MARKETING, VENTE (Institut polytechnique de Grenoble) | 2024 | 80 | 65 |  |
| mm:1800296XJ314 | Université de Reims Champagne-Ardenne | MONNAIE, BANQUE, FINANCE, ASSURANCE | MONNAIE, BANQUE, FINANCE, ASSURANCE (Université de Reims Champagne-Ardenne) | 2024 | 39 | 71.79 |  |
| mm:1604338RYAM5 | Université Paris 1 - Panthéon Sorbonne | SCIENCES ECONOMIQUES ET SOCIALES | SCIENCES ECONOMIQUES ET SOCIALES (Université Paris 1 - Panthéon Sorbonne) | 2024 | 24 | 62.5 |  |
| mm:2000233DSYIG | Université Paris Nanterre | STATISTIQUE ET ECONOMIE DU RISQUE | STATISTIQUE ET ECONOMIE DU RISQUE (Université Paris Nanterre) | 2024 | 33 | 57.58 |  |
| mm:1502054TDNSE | Université de Perpignan Via Domitia | TOURISME | TOURISME (Université de Perpignan Via Domitia) | 2024 | 51 | 76.47 |  |

Réponse : ok (la règle passe aussi pour l'éco-gestion) ou les lignes fausses.

## 7. Métiers par mention : 40 mentions dont les métiers sont à relire

Source : Onisep, Idéo-Fiches métiers du 15/09/2026 (ODbL) ; le sens est « l'Onisep cite ce diplôme comme formation minimale pour exercer le métier ». Les licences Économie, Gestion et Économie et gestion sont déjà relues (11546).

### licence Administration économique et sociale

58 formations de la base ; formation Onisep [FOR.12680](https://www.onisep.fr/http/redirection/formation/slug/FOR.12680).

- administrateur/trice territorial/e (MET.122), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.122)
- chargé/e de clientèle banque (MET.671), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.671)
- attaché/e d'administration de l'État (MET.687), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.687)
- rédacteur/trice territorial/e (MET.776), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.776) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- assistant/e de gestion en PME (MET.797), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.797)
- assistant/e en ressources humaines (MET.798), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.798)

Réponse : ok / non / métiers à retirer.

### licence Droit

20 formations de la base ; formation Onisep [FOR.9722](https://www.onisep.fr/http/redirection/formation/slug/FOR.9722).

- attaché/e territorial/e (MET.441), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.441)
- secrétaire de mairie (MET.523), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.523) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- attaché/e d'administration de l'État (MET.687), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.687)
- rédacteur/trice territorial/e (MET.776), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.776) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- directeur/trice des services pénitentiaires (MET.807), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.807)
- secrétaire juridique (MET.819), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.819)
- greffier/ère administratif/ve (MET.8201), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8201)

Réponse : ok / non / métiers à retirer.

### licence Géographie et aménagement

3 formations de la base ; formation Onisep [FOR.11621](https://www.onisep.fr/http/redirection/formation/slug/FOR.11621).

- géomaticien/ne (MET.192), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.192)
- animateur/trice nature (MET.77), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.77)
- horairiste (MET.8096), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8096)
- agent/e de développement local (MET.922), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.922)

Réponse : ok / non / métiers à retirer.

### licence Histoire

2 formations de la base ; formation Onisep [FOR.11622](https://www.onisep.fr/http/redirection/formation/slug/FOR.11622).

- animateur/trice du patrimoine (MET.445), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.445)

Réponse : ok / non / métiers à retirer.

### licence Langues étrangères appliquées

16 formations de la base ; formation Onisep [FOR.10343](https://www.onisep.fr/http/redirection/formation/slug/FOR.10343).

- chargé/e des relations publiques (MET.314), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.314)
- commercial/e export (MET.453), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.453)
- acheteur/euse (MET.571), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.571)
- agent/e d'escale et relation client (MET.597), accès Onisep bac + 1, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.597) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**

Réponse : ok / non / métiers à retirer.

### licence Philosophie

2 formations de la base ; formation Onisep [FOR.11463](https://www.onisep.fr/http/redirection/formation/slug/FOR.11463).

- écrivain/e (MET.463), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.463)
- secrétaire de mairie (MET.523), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.523) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- assistant/e en ressources humaines (MET.798), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.798)
- chargé/e d'orientation et d'insertion profesionnelle (MET.8191), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8191)

Réponse : ok / non / métiers à retirer.

### licence Science politique

2 formations de la base ; formation Onisep [FOR.9721](https://www.onisep.fr/http/redirection/formation/slug/FOR.9721).

- attaché/e territorial/e (MET.441), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.441)
- secrétaire de mairie (MET.523), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.523) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- attaché/e d'administration de l'État (MET.687), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.687)
- rédacteur/trice territorial/e (MET.776), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.776) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**

Réponse : ok / non / métiers à retirer.

### licence Sociologie

2 formations de la base ; formation Onisep [FOR.10833](https://www.onisep.fr/http/redirection/formation/slug/FOR.10833).

- développeur/euse rural/e humanitaire (MET.100), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.100)
- conseiller/ère en insertion sociale et professionnelle (MET.342), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.342)
- assistant/e en ressources humaines (MET.798), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.798)
- chargé/e d'orientation et d'insertion profesionnelle (MET.8191), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8191)
- agent/e de développement local (MET.922), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.922)

Réponse : ok / non / métiers à retirer.

### master Administration économique et sociale

20 formations de la base ; formation Onisep [FOR.10221](https://www.onisep.fr/http/redirection/formation/slug/FOR.10221).

- attaché/e territorial/e (MET.441), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.441)
- consultant/e (MET.457), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.457)
- chargé/e d'études ressources humaines (MET.898), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.898)
- juriste en droit social (MET.92), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.92)
- agent/e de développement local (MET.922), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.922)

Réponse : ok / non / métiers à retirer.

### master Commerce et distribution

7 formations de la base ; formation Onisep [FOR.4894](https://www.onisep.fr/http/redirection/formation/slug/FOR.4894).

- spécialiste pricing (tarification) (MET.8010), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8010)
- directeur/trice de magasin de sport (MET.953), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.953)
- e-merchandiser (marchandiseur/euse) en mode (MET.967), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.967)

Réponse : ok / non / métiers à retirer.

### master Comptabilité-contrôle-audit

76 formations de la base ; formation Onisep [FOR.12679](https://www.onisep.fr/http/redirection/formation/slug/FOR.12679).

- chef/fe comptable (MET.195), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.195)
- responsable de la rémunération (payroll manager) (MET.196), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.196)
- inspecteur/trice de banque (MET.222), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.222)
- analyste financier/ère et ESG (MET.397), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.397)
- contrôleur/euse de gestion (MET.410), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.410)
- credit manager (responsable du crédit) (MET.458), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.458)
- auditeur/trice externe (MET.591), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.591)
- auditeur/trice interne (MET.81), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.81)
- administrateur/trice de mission humanitaire (MET.816), accès Onisep bac + 4, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.816)
- comptable fonds d’investissement (MET.8211), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8211)
- gestionnaire reporting (rapports financiers) (MET.8212), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8212)

Réponse : ok / non / métiers à retirer.

### master Contrôle de gestion et audit organisationnel

55 formations de la base ; formation Onisep [FOR.12694](https://www.onisep.fr/http/redirection/formation/slug/FOR.12694).

- contrôleur/euse de gestion (MET.410), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.410)
- credit manager (responsable du crédit) (MET.458), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.458)
- auditeur/trice externe (MET.591), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.591)
- spécialiste pricing (tarification) (MET.8010), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8010)
- auditeur/trice interne (MET.81), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.81)
- administrateur/trice de mission humanitaire (MET.816), accès Onisep bac + 4, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.816)

Réponse : ok / non / métiers à retirer.

### master Économétrie, statistiques

8 formations de la base ; formation Onisep [FOR.10312](https://www.onisep.fr/http/redirection/formation/slug/FOR.10312).

- statisticien/ne en analyse sensorielle (MET.230), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.230)
- consultant/e web analytique (MET.338), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.338)
- statisticien/ne (MET.461), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.461)
- économètre statisticien/ne (MET.468), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.468)
- souscripteur/trice (MET.483), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.483)
- data scientist (experte en mégadonnées) (MET.512), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.512)
- chargé/e d'études en marketing (mercatique) (MET.540), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.540)
- data manager (gestionnaire des données) (MET.613), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.613)
- chargé/e d'études économiques (MET.667), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.667)
- architecte big data (mégadonnées) (MET.848), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.848)

Réponse : ok / non / métiers à retirer.

### master Économie

21 formations de la base ; formation Onisep [FOR.10302](https://www.onisep.fr/http/redirection/formation/slug/FOR.10302).

- contrôleur/euse de gestion (MET.410), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.410)
- chargé/e d'études économiques (MET.667), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.667)
- producteur/trice (MET.833), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.833)

Réponse : ok / non / métiers à retirer.

### master Économie appliquée

26 formations de la base ; formation Onisep [FOR.10311](https://www.onisep.fr/http/redirection/formation/slug/FOR.10311).

- halieute (MET.620), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.620)
- chargé/e d'études économiques (MET.667), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.667)
- spécialiste pricing (tarification) (MET.8010), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8010)

Réponse : ok / non / métiers à retirer.

### master Économie de l'entreprise et des marchés

15 formations de la base ; formation Onisep [FOR.9765](https://www.onisep.fr/http/redirection/formation/slug/FOR.9765).

- salesman (vendeur/euse salle de marché) (MET.346), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.346)
- analyste financier/ère et ESG (MET.397), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.397)

Réponse : ok / non / métiers à retirer.

### master Économie de l'environnement, de l'énergie et des transports

11 formations de la base ; formation Onisep [FOR.9750](https://www.onisep.fr/http/redirection/formation/slug/FOR.9750).

- ingénieur/e recherche et développement en énergies renouvelables (MET.303), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.303)
- ingénieur/e environnement (MET.433), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.433)
- économe de flux (MET.60), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.60)
- expert/e bilan carbone (MET.632), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.632)
- ingénieur/e fluides, énergies, réseaux, environnement (MET.725), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.725)
- ingénieur/e en énergie solaire (MET.894), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.894)
- gestionnaire de flux reverse logistic (logistique inversée) (MET.958), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.958)

Réponse : ok / non / métiers à retirer.

### master Économie des organisations

14 formations de la base ; formation Onisep [FOR.9749](https://www.onisep.fr/http/redirection/formation/slug/FOR.9749).

- directeur/trice d'agence bancaire (MET.544), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.544)
- manager/euse d'unité opérationnelle (MET.7996), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.7996)

Réponse : ok / non / métiers à retirer.

### master Économie du développement

15 formations de la base ; formation Onisep [FOR.10310](https://www.onisep.fr/http/redirection/formation/slug/FOR.10310).

- analyste de crédit (MET.661), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.661)
- chargé/e d'études économiques (MET.667), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.667)

Réponse : ok / non / métiers à retirer.

### master Économie du travail et des ressources humaines

5 formations de la base ; formation Onisep [FOR.9726](https://www.onisep.fr/http/redirection/formation/slug/FOR.9726).

- référent/e handicap (MET.134), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.134)
- responsable de la rémunération (payroll manager) (MET.196), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.196)
- chargé/e de recherche en recrutement (MET.209), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.209)
- responsable des ressources humaines (MET.697), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.697)
- responsable du recrutement (MET.756), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.756)
- assistant/e en ressources humaines (MET.798), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.798)
- chargé/e de recrutement en agence d'emploi (MET.8006), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8006)
- chargé/e d'études ressources humaines (MET.898), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.898)

Réponse : ok / non / métiers à retirer.

### master Économie et management publics

4 formations de la base ; formation Onisep [FOR.10300](https://www.onisep.fr/http/redirection/formation/slug/FOR.10300).

- auditeur/trice interne (MET.81), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.81)

Réponse : ok / non / métiers à retirer.

### master Économie et pilotage des entreprises

4 formations de la base ; formation Onisep [FOR.4858](https://www.onisep.fr/http/redirection/formation/slug/FOR.4858).

- consultant/e (MET.457), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.457)

Réponse : ok / non / métiers à retirer.

### master Finance

62 formations de la base ; formation Onisep [FOR.7519](https://www.onisep.fr/http/redirection/formation/slug/FOR.7519).

- conseiller/ère en fusion-acquisition (MET.101), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.101)
- gestionnaire de patrimoine (MET.213), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.213)
- inspecteur/trice de banque (MET.222), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.222)
- salesman (vendeur/euse salle de marché) (MET.346), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.346)
- analyste financier/ère et ESG (MET.397), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.397)
- contrôleur/euse de gestion (MET.410), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.410)
- credit manager (responsable du crédit) (MET.458), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.458)
- manager/euse de risques (risk manager) (MET.555), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.555)
- auditeur/trice externe (MET.591), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.591)
- collecteur/trice de fonds (MET.614), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.614)
- gérant/e de portefeuille (MET.660), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.660)
- analyste de crédit (MET.661), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.661)
- trader (opérateur/trice de marché) (MET.757), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.757)
- responsable du back-office (service d'appui) (MET.758), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.758)
- spécialiste pricing (tarification) (MET.8010), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8010)
- auditeur/trice interne (MET.81), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.81)
- gestionnaire actif/passif (MET.815), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.815)
- administrateur/trice de mission humanitaire (MET.816), accès Onisep bac + 4, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.816)
- comptable fonds d’investissement (MET.8211), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8211)
- gestionnaire reporting (rapports financiers) (MET.8212), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8212)
- ingénieur/e financier/ère (MET.8220), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8220)
- responsable des produits structurés actions (MET.830), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.830)
- actuaire (MET.861), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.861)
- gestionnaire de contrats d'assurance (MET.867), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.867)

Réponse : ok / non / métiers à retirer.

### master Gestion de patrimoine

15 formations de la base ; formation Onisep [FOR.12711](https://www.onisep.fr/http/redirection/formation/slug/FOR.12711).

- gestionnaire de patrimoine (MET.213), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.213)
- juriste en droit immobilier (MET.749), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.749)

Réponse : ok / non / métiers à retirer.

### master Gestion de production, logistique, achats

45 formations de la base ; formation Onisep [FOR.12712](https://www.onisep.fr/http/redirection/formation/slug/FOR.12712).

- ingénieur/e production en aéronautique (MET.211), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.211)
- ingénieur/e production en mécanique (MET.242), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.242)
- acheteur/euse (MET.571), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.571)
- responsable approvisionnement (MET.730), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.730)
- ingénieur/e logistique (MET.733), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.733)
- responsable des achats (MET.8004), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8004)
- demand planner (prévisionniste des ventes) (MET.8086), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8086)
- responsable du soutien logistique intégré (MET.842), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.842)
- gestionnaire de flux reverse logistic (logistique inversée) (MET.958), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.958)

Réponse : ok / non / métiers à retirer.

### master Gestion des ressources humaines

70 formations de la base ; formation Onisep [FOR.12713](https://www.onisep.fr/http/redirection/formation/slug/FOR.12713).

- référent/e handicap (MET.134), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.134)
- responsable de la rémunération (payroll manager) (MET.196), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.196)
- chargé/e de recherche en recrutement (MET.209), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.209)
- responsable de formation (MET.30), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.30)
- consultant/e (MET.457), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.457)
- responsable des ressources humaines (MET.697), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.697)
- responsable du recrutement (MET.756), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.756)
- assistant/e en ressources humaines (MET.798), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.798)
- chargé/e de recrutement en agence d'emploi (MET.8006), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8006)
- chargé/e d'études ressources humaines (MET.898), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.898)

Réponse : ok / non / métiers à retirer.

### master Innovation, entreprise et société

28 formations de la base ; formation Onisep [FOR.11881](https://www.onisep.fr/http/redirection/formation/slug/FOR.11881).

- chargé/e de valorisation de la recherche (MET.284), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.284)

Réponse : ok / non / métiers à retirer.

### master Intelligence économique

6 formations de la base ; formation Onisep [FOR.9727](https://www.onisep.fr/http/redirection/formation/slug/FOR.9727).

- chargé/e d'études économiques (MET.667), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.667)
- veilleur/euse stratégique (MET.788), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.788)

Réponse : ok / non / métiers à retirer.

### master Management

82 formations de la base ; formation Onisep [FOR.12714](https://www.onisep.fr/http/redirection/formation/slug/FOR.12714).

- chef/fe de rayon (MET.299), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.299)
- contrôleur/euse de gestion (MET.410), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.410)
- auditeur/trice externe (MET.591), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.591)
- chargé/e d'études média (MET.657), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.657)
- manager/euse d'unité opérationnelle (MET.7996), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.7996)
- auditeur/trice interne (MET.81), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.81)

Réponse : ok / non / métiers à retirer.

### master Management de l'innovation

40 formations de la base ; formation Onisep [FOR.12715](https://www.onisep.fr/http/redirection/formation/slug/FOR.12715).

- consultant/e en management de l'innovation (MET.218), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.218)
- chargé/e de valorisation de la recherche (MET.284), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.284)
- scrum master (animateur/trice d'équipe Agile) (MET.7959), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.7959)

Réponse : ok / non / métiers à retirer.

### master Management des systèmes d'information

24 formations de la base ; formation Onisep [FOR.12686](https://www.onisep.fr/http/redirection/formation/slug/FOR.12686).

- consultant/e en systèmes d'information (MET.212), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.212)
- chef/fe de projet web-mobile (MET.490), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.490)
- data scientist (experte en mégadonnées) (MET.512), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.512)
- ingénieur/e technico-commercial/e (MET.74), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.74)
- gestionnaire reporting (rapports financiers) (MET.8212), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8212)
- ingénieur/e machine learning (apprentissage automatique) (MET.8232), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8232)

Réponse : ok / non / métiers à retirer.

### master Management et administration des entreprises

41 formations de la base ; formation Onisep [FOR.12685](https://www.onisep.fr/http/redirection/formation/slug/FOR.12685).

- contrôleur/euse de gestion (MET.410), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.410)
- consultant/e (MET.457), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.457)
- administrateur/trice de mission humanitaire (MET.816), accès Onisep bac + 4, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.816)

Réponse : ok / non / métiers à retirer.

### master Management et commerce international

64 formations de la base ; formation Onisep [FOR.12683](https://www.onisep.fr/http/redirection/formation/slug/FOR.12683).

- commercial/e export (MET.453), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.453)
- chef/fe des ventes (MET.541), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.541)

Réponse : ok / non / métiers à retirer.

### master Management public

24 formations de la base ; formation Onisep [FOR.12717](https://www.onisep.fr/http/redirection/formation/slug/FOR.12717).

- préfet/ète (MET.7928), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.7928)
- auditeur/trice interne (MET.81), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.81)

Réponse : ok / non / métiers à retirer.

### master Management stratégique

19 formations de la base ; formation Onisep [FOR.12718](https://www.onisep.fr/http/redirection/formation/slug/FOR.12718).

- chef/fe de rayon (MET.299), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.299)
- consultant/e (MET.457), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.457)
- chef/fe de produit marketing (mercatique) (MET.539), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.539)
- auditeur/trice externe (MET.591), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.591)
- auditeur/trice interne (MET.81), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.81)

Réponse : ok / non / métiers à retirer.

### master Marketing, vente

131 formations de la base ; formation Onisep [FOR.12682](https://www.onisep.fr/http/redirection/formation/slug/FOR.12682).

- marchandiseur/euse (MET.150), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.150)
- chef/fe de produit technique en informatique (MET.229), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.229)
- chef/fe de rayon (MET.299), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.299)
- consultant/e web analytique (MET.338), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.338)
- yield manager (gestionnaire de rendement) (MET.352), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.352)
- responsable e-CRM (gestion de la relation client digitale) (MET.353), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.353)
- acheteur/euse d'espaces publicitaires (MET.432), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.432)
- consultant/e (MET.457), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.457)
- traffic manager (responsable de la promotion en ligne) (MET.489), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.489)
- chef/fe de produit marketing (mercatique) (MET.539), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.539)
- chargé/e d'études en marketing (mercatique) (MET.540), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.540)
- acheteur/euse (MET.571), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.571)
- collecteur/trice de fonds (MET.614), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.614)
- chargé/e d'études média (MET.657), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.657)
- responsable de la promotion des ventes (MET.659), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.659)
- chef/fe de produit touristique (MET.753), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.753)
- chef/fe de publicité (MET.8), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8)
- spécialiste pricing (tarification) (MET.8010), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8010)
- chef/fe de projet communication digitale (MET.802), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.802)
- chef/fe de produit marketing (mercatique) mode (MET.8077), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8077)
- responsable de marketing sportif (MET.8112), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8112)
- responsable de marque (MET.8113), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8113)
- responsable marketing (mercatique) (mode) (MET.8118), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8118)
- responsable e-commerce (MET.854), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.854)
- directeur/trice de magasin de sport (MET.953), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.953)
- e-merchandiser (marchandiseur/euse) en mode (MET.967), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.967)

Réponse : ok / non / métiers à retirer.

### master Monnaie, banque, finance, assurance

90 formations de la base ; formation Onisep [FOR.9746](https://www.onisep.fr/http/redirection/formation/slug/FOR.9746).

- conseiller/ère en fusion-acquisition (MET.101), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.101)
- gestionnaire de patrimoine (MET.213), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.213)
- inspecteur/trice de banque (MET.222), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.222)
- expert/e en assurances (MET.329), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.329)
- salesman (vendeur/euse salle de marché) (MET.346), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.346)
- analyste financier/ère et ESG (MET.397), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.397)
- agent/e général/e d'assurances (MET.409), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.409)
- souscripteur/trice (MET.483), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.483)
- directeur/trice d'agence bancaire (MET.544), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.544)
- auditeur/trice externe (MET.591), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.591)
- gérant/e de portefeuille (MET.660), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.660)
- analyste de crédit (MET.661), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.661)
- chargé/e de clientèle banque (MET.671), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.671)
- trader (opérateur/trice de marché) (MET.757), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.757)
- responsable du back-office (service d'appui) (MET.758), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.758)
- auditeur/trice interne (MET.81), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.81)
- gestionnaire actif/passif (MET.815), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.815)
- ingénieur/e financier/ère (MET.8220), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8220)
- responsable des produits structurés actions (MET.830), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.830)
- gestionnaire de contrats d'assurance (MET.867), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.867)
- conseiller/ère en assurances (MET.909), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.909)
- courtier/ère (MET.925), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.925)
- conseiller/ère microcrédit (MET.96), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.96)

Réponse : ok / non / métiers à retirer.

### master Sciences économiques et sociales

11 formations de la base ; formation Onisep [FOR.10299](https://www.onisep.fr/http/redirection/formation/slug/FOR.10299).

- démographe (MET.179), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.179)
- sociologue (MET.180), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.180)

Réponse : ok / non / métiers à retirer.

### master Statistique et économie du risque

4 formations de la base ; formation Onisep [FOR.11865](https://www.onisep.fr/http/redirection/formation/slug/FOR.11865).

- manager/euse de risques (risk manager) (MET.555), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.555)
- analyste de crédit (MET.661), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.661)
- actuaire (MET.861), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.861)

Réponse : ok / non / métiers à retirer.

### master Tourisme

46 formations de la base ; formation Onisep [FOR.10361](https://www.onisep.fr/http/redirection/formation/slug/FOR.10361).

- directeur/trice d'hôtel (MET.2), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.2)
- directeur/trice d'office de tourisme (MET.434), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.434)
- chef/fe de produit touristique (MET.753), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.753)
- agent/e de développement touristique (MET.919), accès Onisep bac + 5, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.919)
- guide-conférencier/ière (MET.941), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.941)

Réponse : ok / non / métiers à retirer.

## 8. BUT et DCG : 14 parcours ou diplômes reliés à leur formation Onisep, et leurs métiers

Même règle que les BUT d'informatique (table relue en 11824) : une fiche de BUT est reliée aux parcours que la cartographie Parcoursup lui donne (sinon à tous ceux du diplôme), le DCG à sa formation Onisep par son nom exact. Réponds pour la ligne (le parcours est-il le bon ?) et pour ses métiers. La marque R1 y est appliquée par analogie : ta règle du 05/10 visait les licences et les masters ; dis si elle vaut aussi pour un BUT et le DCG.

### BUT gestion administrative et commerciale des organisations parcours management commercial et marketing omnicanal

Filière Parcoursup « Gestion administrative et commerciale des organisations » (26 formations) ; [FOR.8020](https://www.onisep.fr/http/redirection/formation/slug/FOR.8020).

- assistant/e commercial/e (MET.28), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.28) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- secrétaire (office-manager) (MET.670), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.670) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- assistant/e de gestion en PME (MET.797), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.797)
- conseiller/ère microcrédit (MET.96), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.96)

Réponse : ok / non / métiers à retirer.

### BUT gestion administrative et commerciale des organisations parcours management des activités culturelles, artistiques, sportives et de tourisme

Filière Parcoursup « Gestion administrative et commerciale des organisations » (26 formations) ; [FOR.8022](https://www.onisep.fr/http/redirection/formation/slug/FOR.8022).

- agent/e de développement sportif (MET.137), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.137)
- assistant/e commercial/e (MET.28), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.28) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- chargé/e de projet événementiel (MET.473), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.473)
- assistant/e de gestion en PME (MET.797), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.797)

Réponse : ok / non / métiers à retirer.

### BUT gestion administrative et commerciale des organisations parcours management des fonctions support

Filière Parcoursup « Gestion administrative et commerciale des organisations » (26 formations) ; [FOR.8023](https://www.onisep.fr/http/redirection/formation/slug/FOR.8023).

- assistant/e de direction (MET.319), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.319)
- assistant/e de gestion en PME (MET.797), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.797)
- assistant/e en ressources humaines (MET.798), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.798)
- conseiller/ère microcrédit (MET.96), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.96)

Réponse : ok / non / métiers à retirer.

### BUT gestion administrative et commerciale des organisations parcours management responsable de projet et entrepreneuriat

Filière Parcoursup « Gestion administrative et commerciale des organisations » (26 formations) ; [FOR.8541](https://www.onisep.fr/http/redirection/formation/slug/FOR.8541).

- assistant/e commercial/e (MET.28), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.28) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- assistant/e de direction (MET.319), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.319)
- assistant/e de gestion en PME (MET.797), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.797)
- assistant/e en ressources humaines (MET.798), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.798)
- manager/euse de proximité (MET.7995), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.7995)

Réponse : ok / non / métiers à retirer.

### BUT gestion des entreprises et des administrations parcours contrôle de gestion et pilotage de la performance

Filière Parcoursup « Gestion des entreprises et des administrations » (105 formations) ; [FOR.7884](https://www.onisep.fr/http/redirection/formation/slug/FOR.7884).

- comptable (MET.11), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.11)
- assistant/e de gestion en PME (MET.797), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.797)

Réponse : ok / non / métiers à retirer.

### BUT gestion des entreprises et des administrations parcours gestion comptable, fiscale et financière

Filière Parcoursup « Gestion des entreprises et des administrations » (105 formations) ; [FOR.7885](https://www.onisep.fr/http/redirection/formation/slug/FOR.7885).

- comptable (MET.11), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.11)
- administrateur/trice de biens (MET.396), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.396)
- chargé/e de clientèle banque (MET.671), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.671)
- collaborateur/rice de cabinet d'expertise comptable (MET.7772), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.7772)
- assistant/e de gestion en PME (MET.797), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.797)

Réponse : ok / non / métiers à retirer.

### BUT gestion des entreprises et des administrations parcours gestion entrepreneuriat et management d'activités

Filière Parcoursup « Gestion des entreprises et des administrations » (105 formations) ; [FOR.7886](https://www.onisep.fr/http/redirection/formation/slug/FOR.7886).

- administrateur/trice de biens (MET.396), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.396)
- chargé/e de clientèle banque (MET.671), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.671)
- assistant/e de gestion en PME (MET.797), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.797)

Réponse : ok / non / métiers à retirer.

### BUT gestion des entreprises et des administrations parcours gestion et pilotage des ressources humaines

Filière Parcoursup « Gestion des entreprises et des administrations » (105 formations) ; [FOR.7887](https://www.onisep.fr/http/redirection/formation/slug/FOR.7887).

- référent/e handicap (MET.134), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.134)
- responsable de la rémunération (payroll manager) (MET.196), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.196)
- assistant/e en ressources humaines (MET.798), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.798)
- chargé/e de recrutement en agence d'emploi (MET.8006), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8006)

Réponse : ok / non / métiers à retirer.

### BUT techniques de commercialisation parcours business développement et management de la relation client

Filière Parcoursup « Techniques de commercialisation » (117 formations) ; [FOR.7952](https://www.onisep.fr/http/redirection/formation/slug/FOR.7952).

- vendeur/euse d'articles de sport (MET.135), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.135) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- marchandiseur/euse (MET.150), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.150)
- commerçant/e en alimentation (MET.16), accès Onisep CAP ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.16) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- assistant/e commercial/e (MET.28), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.28) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- chef/fe de rayon (MET.299), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.299)
- agent/e général/e d'assurances (MET.409), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.409)
- commercial/e export (MET.453), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.453)
- chef/fe des ventes (MET.541), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.541)
- directeur/trice de magasin à grande surface (MET.542), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.542)
- technico-commercial/e en agroalimentaire (MET.548), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.548)
- vendeur/euse en micro-informatique et multimédia (MET.594), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.594)
- agent/e d'escale et relation client (MET.597), accès Onisep bac + 1, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.597) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- conseiller/ère en voyages (MET.604), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.604)
- responsable de la promotion des ventes (MET.659), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.659)
- chargé/e de clientèle banque (MET.671), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.671)
- conseiller/ère relation client à distance (MET.762), accès Onisep CAP ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.762) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- commercial/e itinérant/e (MET.8011), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8011) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- commercial/e sédentaire (MET.8012), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8012) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- commercial/e transport (MET.8083), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8083)
- vendeur/euse en magasin (MET.860), accès Onisep CAP ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.860) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- gestionnaire de contrats d'assurance (MET.867), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.867)
- courtier/ère (MET.925), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.925)
- directeur/trice de magasin de sport (MET.953), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.953)
- conseiller/ère microcrédit (MET.96), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.96)

Réponse : ok / non / métiers à retirer.

### BUT techniques de commercialisation parcours business international : achat et vente

Filière Parcoursup « Techniques de commercialisation » (117 formations) ; [FOR.7953](https://www.onisep.fr/http/redirection/formation/slug/FOR.7953).

- vendeur/euse d'articles de sport (MET.135), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.135) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- marchandiseur/euse (MET.150), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.150)
- commerçant/e en alimentation (MET.16), accès Onisep CAP ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.16) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- assistant/e commercial/e (MET.28), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.28) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- chef/fe de rayon (MET.299), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.299)
- agent/e général/e d'assurances (MET.409), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.409)
- commercial/e export (MET.453), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.453)
- chef/fe des ventes (MET.541), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.541)
- directeur/trice de magasin à grande surface (MET.542), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.542)
- technico-commercial/e en agroalimentaire (MET.548), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.548)
- vendeur/euse en micro-informatique et multimédia (MET.594), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.594)
- agent/e d'escale et relation client (MET.597), accès Onisep bac + 1, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.597) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- conseiller/ère en voyages (MET.604), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.604)
- responsable de la promotion des ventes (MET.659), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.659)
- chargé/e de clientèle banque (MET.671), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.671)
- conseiller/ère relation client à distance (MET.762), accès Onisep CAP ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.762) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- acheteur/euse (mode) (MET.8066), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8066)
- vendeur/euse en magasin (MET.860), accès Onisep CAP ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.860) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- gestionnaire de contrats d'assurance (MET.867), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.867)
- courtier/ère (MET.925), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.925)
- directeur/trice de magasin de sport (MET.953), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.953)
- conseiller/ère microcrédit (MET.96), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.96)

Réponse : ok / non / métiers à retirer.

### BUT techniques de commercialisation parcours marketing digital, e-business et entrepreneuriat

Filière Parcoursup « Techniques de commercialisation » (117 formations) ; [FOR.7954](https://www.onisep.fr/http/redirection/formation/slug/FOR.7954).

- vendeur/euse d'articles de sport (MET.135), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.135) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- marchandiseur/euse (MET.150), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.150)
- commerçant/e en alimentation (MET.16), accès Onisep CAP ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.16) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- assistant/e commercial/e (MET.28), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.28) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- chef/fe de rayon (MET.299), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.299)
- agent/e général/e d'assurances (MET.409), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.409)
- commercial/e export (MET.453), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.453)
- chef/fe des ventes (MET.541), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.541)
- directeur/trice de magasin à grande surface (MET.542), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.542)
- technico-commercial/e en agroalimentaire (MET.548), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.548)
- vendeur/euse en micro-informatique et multimédia (MET.594), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.594)
- agent/e d'escale et relation client (MET.597), accès Onisep bac + 1, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.597) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- conseiller/ère en voyages (MET.604), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.604)
- responsable de la promotion des ventes (MET.659), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.659)
- chargé/e de clientèle banque (MET.671), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.671)
- conseiller/ère relation client à distance (MET.762), accès Onisep CAP ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.762) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- vendeur/euse en magasin (MET.860), accès Onisep CAP ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.860) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- gestionnaire de contrats d'assurance (MET.867), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.867)
- courtier/ère (MET.925), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.925)
- directeur/trice de magasin de sport (MET.953), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.953)

Réponse : ok / non / métiers à retirer.

### BUT techniques de commercialisation parcours marketing et management du point de vente

Filière Parcoursup « Techniques de commercialisation » (117 formations) ; [FOR.7955](https://www.onisep.fr/http/redirection/formation/slug/FOR.7955).

- vendeur/euse d'articles de sport (MET.135), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.135) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- marchandiseur/euse (MET.150), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.150)
- commerçant/e en alimentation (MET.16), accès Onisep CAP ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.16) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- assistant/e commercial/e (MET.28), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.28) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- chef/fe de rayon (MET.299), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.299)
- agent/e général/e d'assurances (MET.409), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.409)
- commercial/e export (MET.453), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.453)
- chef/fe des ventes (MET.541), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.541)
- directeur/trice de magasin à grande surface (MET.542), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.542)
- technico-commercial/e en agroalimentaire (MET.548), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.548)
- vendeur/euse en micro-informatique et multimédia (MET.594), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.594)
- agent/e d'escale et relation client (MET.597), accès Onisep bac + 1, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.597) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- conseiller/ère en voyages (MET.604), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.604)
- responsable de la promotion des ventes (MET.659), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.659)
- chargé/e de clientèle banque (MET.671), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.671)
- conseiller/ère relation client à distance (MET.762), accès Onisep CAP ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.762) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- vendeur/euse de matériel médical, paramédical (MET.8203), accès Onisep CAP ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.8203) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- vendeur/euse en magasin (MET.860), accès Onisep CAP ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.860) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- gestionnaire de contrats d'assurance (MET.867), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.867)
- courtier/ère (MET.925), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.925)
- directeur/trice de magasin de sport (MET.953), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.953)
- conseiller/ère microcrédit (MET.96), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.96)

Réponse : ok / non / métiers à retirer.

### BUT techniques de commercialisation parcours stratégie de marque et événementiel

Filière Parcoursup « Techniques de commercialisation » (117 formations) ; [FOR.7956](https://www.onisep.fr/http/redirection/formation/slug/FOR.7956).

- vendeur/euse d'articles de sport (MET.135), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.135) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- marchandiseur/euse (MET.150), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.150)
- commerçant/e en alimentation (MET.16), accès Onisep CAP ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.16) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- assistant/e commercial/e (MET.28), accès Onisep bac ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.28) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- chef/fe de rayon (MET.299), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.299)
- agent/e général/e d'assurances (MET.409), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.409)
- commercial/e export (MET.453), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.453)
- chargé/e de projet événementiel (MET.473), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.473)
- chef/fe des ventes (MET.541), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.541)
- directeur/trice de magasin à grande surface (MET.542), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.542)
- technico-commercial/e en agroalimentaire (MET.548), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.548)
- vendeur/euse en micro-informatique et multimédia (MET.594), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.594)
- agent/e d'escale et relation client (MET.597), accès Onisep bac + 1, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.597) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- conseiller/ère en voyages (MET.604), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.604)
- responsable de la promotion des ventes (MET.659), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.659)
- chargé/e de clientèle banque (MET.671), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.671)
- conseiller/ère relation client à distance (MET.762), accès Onisep CAP ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.762) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- vendeur/euse en magasin (MET.860), accès Onisep CAP ou équivalent, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.860) **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**
- gestionnaire de contrats d'assurance (MET.867), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.867)
- courtier/ère (MET.925), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.925)
- directeur/trice de magasin de sport (MET.953), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.953)
- conseiller/ère microcrédit (MET.96), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.96)

Réponse : ok / non / métiers à retirer.

### diplôme de comptabilité et de gestion

Filière Parcoursup « Diplôme de Comptabilité et de Gestion » (200 formations) ; [FOR.351](https://www.onisep.fr/http/redirection/formation/slug/FOR.351).

- comptable (MET.11), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.11)
- responsable de la rémunération (payroll manager) (MET.196), accès Onisep bac + 3, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.196)
- collaborateur/rice de cabinet d'expertise comptable (MET.7772), accès Onisep bac + 2, [fiche Onisep](https://www.onisep.fr/http/redirection/metier/slug/MET.7772)

Réponse : ok / non / métiers à retirer.

## 9. À trancher (repris des sections 7 et 8)

Métiers sous bac + 2, retirés par ta règle R1 du 05/10. Critère mécanique, écrit avant la liste.

- rédacteur/trice territorial/e (MET.776) par licence Administration économique et sociale, accès Onisep bac ou équivalent : reco retirer (R1)
- secrétaire de mairie (MET.523) par licence Droit, accès Onisep bac ou équivalent : reco retirer (R1)
- rédacteur/trice territorial/e (MET.776) par licence Droit, accès Onisep bac ou équivalent : reco retirer (R1)
- agent/e d'escale et relation client (MET.597) par licence Langues étrangères appliquées, accès Onisep bac + 1 : reco retirer (R1)
- secrétaire de mairie (MET.523) par licence Philosophie, accès Onisep bac ou équivalent : reco retirer (R1)
- secrétaire de mairie (MET.523) par licence Science politique, accès Onisep bac ou équivalent : reco retirer (R1)
- rédacteur/trice territorial/e (MET.776) par licence Science politique, accès Onisep bac ou équivalent : reco retirer (R1)
- assistant/e commercial/e (MET.28) par BUT gestion administrative et commerciale des organisations parcours management commercial et marketing omnicanal, accès Onisep bac ou équivalent : reco retirer (R1)
- secrétaire (office-manager) (MET.670) par BUT gestion administrative et commerciale des organisations parcours management commercial et marketing omnicanal, accès Onisep bac ou équivalent : reco retirer (R1)
- assistant/e commercial/e (MET.28) par BUT gestion administrative et commerciale des organisations parcours management des activités culturelles, artistiques, sportives et de tourisme, accès Onisep bac ou équivalent : reco retirer (R1)
- assistant/e commercial/e (MET.28) par BUT gestion administrative et commerciale des organisations parcours management responsable de projet et entrepreneuriat, accès Onisep bac ou équivalent : reco retirer (R1)
- vendeur/euse d'articles de sport (MET.135) par BUT techniques de commercialisation parcours business développement et management de la relation client, accès Onisep bac ou équivalent : reco retirer (R1)
- commerçant/e en alimentation (MET.16) par BUT techniques de commercialisation parcours business développement et management de la relation client, accès Onisep CAP ou équivalent : reco retirer (R1)
- assistant/e commercial/e (MET.28) par BUT techniques de commercialisation parcours business développement et management de la relation client, accès Onisep bac ou équivalent : reco retirer (R1)
- agent/e d'escale et relation client (MET.597) par BUT techniques de commercialisation parcours business développement et management de la relation client, accès Onisep bac + 1 : reco retirer (R1)
- conseiller/ère relation client à distance (MET.762) par BUT techniques de commercialisation parcours business développement et management de la relation client, accès Onisep CAP ou équivalent : reco retirer (R1)
- commercial/e itinérant/e (MET.8011) par BUT techniques de commercialisation parcours business développement et management de la relation client, accès Onisep bac ou équivalent : reco retirer (R1)
- commercial/e sédentaire (MET.8012) par BUT techniques de commercialisation parcours business développement et management de la relation client, accès Onisep bac ou équivalent : reco retirer (R1)
- vendeur/euse en magasin (MET.860) par BUT techniques de commercialisation parcours business développement et management de la relation client, accès Onisep CAP ou équivalent : reco retirer (R1)
- vendeur/euse d'articles de sport (MET.135) par BUT techniques de commercialisation parcours business international : achat et vente, accès Onisep bac ou équivalent : reco retirer (R1)
- commerçant/e en alimentation (MET.16) par BUT techniques de commercialisation parcours business international : achat et vente, accès Onisep CAP ou équivalent : reco retirer (R1)
- assistant/e commercial/e (MET.28) par BUT techniques de commercialisation parcours business international : achat et vente, accès Onisep bac ou équivalent : reco retirer (R1)
- agent/e d'escale et relation client (MET.597) par BUT techniques de commercialisation parcours business international : achat et vente, accès Onisep bac + 1 : reco retirer (R1)
- conseiller/ère relation client à distance (MET.762) par BUT techniques de commercialisation parcours business international : achat et vente, accès Onisep CAP ou équivalent : reco retirer (R1)
- vendeur/euse en magasin (MET.860) par BUT techniques de commercialisation parcours business international : achat et vente, accès Onisep CAP ou équivalent : reco retirer (R1)
- vendeur/euse d'articles de sport (MET.135) par BUT techniques de commercialisation parcours marketing digital, e-business et entrepreneuriat, accès Onisep bac ou équivalent : reco retirer (R1)
- commerçant/e en alimentation (MET.16) par BUT techniques de commercialisation parcours marketing digital, e-business et entrepreneuriat, accès Onisep CAP ou équivalent : reco retirer (R1)
- assistant/e commercial/e (MET.28) par BUT techniques de commercialisation parcours marketing digital, e-business et entrepreneuriat, accès Onisep bac ou équivalent : reco retirer (R1)
- agent/e d'escale et relation client (MET.597) par BUT techniques de commercialisation parcours marketing digital, e-business et entrepreneuriat, accès Onisep bac + 1 : reco retirer (R1)
- conseiller/ère relation client à distance (MET.762) par BUT techniques de commercialisation parcours marketing digital, e-business et entrepreneuriat, accès Onisep CAP ou équivalent : reco retirer (R1)
- vendeur/euse en magasin (MET.860) par BUT techniques de commercialisation parcours marketing digital, e-business et entrepreneuriat, accès Onisep CAP ou équivalent : reco retirer (R1)
- vendeur/euse d'articles de sport (MET.135) par BUT techniques de commercialisation parcours marketing et management du point de vente, accès Onisep bac ou équivalent : reco retirer (R1)
- commerçant/e en alimentation (MET.16) par BUT techniques de commercialisation parcours marketing et management du point de vente, accès Onisep CAP ou équivalent : reco retirer (R1)
- assistant/e commercial/e (MET.28) par BUT techniques de commercialisation parcours marketing et management du point de vente, accès Onisep bac ou équivalent : reco retirer (R1)
- agent/e d'escale et relation client (MET.597) par BUT techniques de commercialisation parcours marketing et management du point de vente, accès Onisep bac + 1 : reco retirer (R1)
- conseiller/ère relation client à distance (MET.762) par BUT techniques de commercialisation parcours marketing et management du point de vente, accès Onisep CAP ou équivalent : reco retirer (R1)
- vendeur/euse de matériel médical, paramédical (MET.8203) par BUT techniques de commercialisation parcours marketing et management du point de vente, accès Onisep CAP ou équivalent : reco retirer (R1)
- vendeur/euse en magasin (MET.860) par BUT techniques de commercialisation parcours marketing et management du point de vente, accès Onisep CAP ou équivalent : reco retirer (R1)
- vendeur/euse d'articles de sport (MET.135) par BUT techniques de commercialisation parcours stratégie de marque et événementiel, accès Onisep bac ou équivalent : reco retirer (R1)
- commerçant/e en alimentation (MET.16) par BUT techniques de commercialisation parcours stratégie de marque et événementiel, accès Onisep CAP ou équivalent : reco retirer (R1)
- assistant/e commercial/e (MET.28) par BUT techniques de commercialisation parcours stratégie de marque et événementiel, accès Onisep bac ou équivalent : reco retirer (R1)
- agent/e d'escale et relation client (MET.597) par BUT techniques de commercialisation parcours stratégie de marque et événementiel, accès Onisep bac + 1 : reco retirer (R1)
- conseiller/ère relation client à distance (MET.762) par BUT techniques de commercialisation parcours stratégie de marque et événementiel, accès Onisep CAP ou équivalent : reco retirer (R1)
- vendeur/euse en magasin (MET.860) par BUT techniques de commercialisation parcours stratégie de marque et événementiel, accès Onisep CAP ou équivalent : reco retirer (R1)
