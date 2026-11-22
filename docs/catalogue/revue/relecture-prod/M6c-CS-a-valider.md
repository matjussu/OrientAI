# M6c : les 34 filières de certificats de spécialisation absentes du type « cs » (à valider par Matteo)

Ordre 2026-11-17-2011, PR base. Rédigé par Claudette 1 le 18/11/2026.

Le type « cs » rend les fiches reliées à un diplôme CS (B26, Matteo 11929). 442 fiches « Certificat de Spécialisation »
de la base servie (0cf2d76283bc) n'y sont pas, faute de ligne dans `data/reference/metiers/correspondance_for_lot4.csv`.
Une ligne n'entre dans le type que validée (statut `valide`), comme les 24 lignes CS déjà relues.

Rattachement par code exact : impossible. Les fiches Parcoursup ne portent aucun code de diplôme (ni dans le catalogue
2026 ni dans les jeux 2025, mesure du 18/11) ; seul l'Onisep en a un (« code diplôme Onisep » ci-dessous). Le
rattachement proposé se fait donc par le libellé, comme les lignes déjà validées.

Bilan : **21 filières (356 fiches) à relier**, libellé identique ; **1 à vérifier** (7 fiches) ; **12 sans CS de
l'Onisep au même nom** (79 fiches) : elles restent hors du type « cs », sauf décision de redéfinir le type par l'intitulé.

Une ligne = une filière Parcoursup. Pour valider : « ok pour les lignes relier », et dire ce que tu fais de la ligne à
vérifier.

| Filière Parcoursup | Fiches | Proposition | Diplôme Onisep | FOR | Code diplôme Onisep | Pourquoi |
|---|---|---|---|---|---|---|
| Encadrement secteur sportif option multi-activités physiques ou sportives pour tous | 78 | relier | CS encadrement secteur sportif option multi-activités physiques ou sportives pour tous | FOR.12310 | 46133506 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Techn. en énergies renouvelables opt. a énergie électrique | 45 | relier | CS technicien en énergies renouvelables option A énergie électrique | FOR.5353 | 46122704 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Constructions paysagères | 44 | relier | CS constructions paysagères  | FOR.6895 | 46321407 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Arboriste-élagueur | 36 | ne pas relier |  |  |  | aucun CS de l'Onisep au même nom (le plus proche : « CS arboriste grimpeur », 33% des mots) |
| Techn. en énergies renouvelables opt. b énergie thermique | 32 | relier | CS technicien en énergies renouvelables option B énergie thermique | FOR.5354 | 46122705 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Conduite d'un élevage bovin lait | 29 | relier | CS conduite d'un élevage bovin lait | FOR.976 | 46321220 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Production, transformation et commercialisation des produits fermiers | 19 | relier | CS production, transformation et commercialisation des produits fermiers | FOR.1726 | 46321213 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Pilotage de machines agricoles et travaux mécanisés à haute technicité | 19 | relier | CS pilotage de machines agricoles et travaux mécanisés à haute technicité | FOR.9652 | 46321007 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Organisateur de réception | 17 | relier | CS organisateur de réceptions | FOR.2524 | 46133412 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Conduite d’un élevage bovin viande | 11 | relier | CS conduite d'un élevage bovin viande | FOR.319 | 46321222 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Education et travail des jeunes équidés | 10 | ne pas relier |  |  |  | aucun CS de l'Onisep au même nom (le plus proche : « CS solier », 0% des mots) |
| Conduite d'un élevage ovin viande | 10 | relier | CS conduite d'un élevage ovin viande | FOR.3631 | 46321223 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Peinture décoration | 9 | ne pas relier |  |  |  | aucun CS de l'Onisep au même nom (le plus proche : « CS solier », 0% des mots) |
| Sols sportifs engazonnés | 9 | relier | CS sols sportifs engazonnés  | FOR.6897 | 46321408 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Arrosage automatique : espaces verts et sols sportifs | 7 | ne pas relier |  |  |  | aucun CS de l'Onisep au même nom (le plus proche : « CS sols sportifs engazonnés  », 29% des mots) |
| Responsable d’une unité de méthanisation agricole | 7 | ne pas relier |  |  |  | aucun CS de l'Onisep au même nom (le plus proche : « CS responsable technico-commercial en agroéquipements », 14% des mots) |
| Conduites de productions maraîchères | 7 | relier | CS conduite de productions maraîchères  | FOR.6598 | 46321108 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Travaux mécanisés de génie écologique en apprentissage | 7 | à vérifier | CS travaux mécanisés de génie écologique | FOR.7764 | 46321303 | libellé proche (80% des mots en commun) |
| Conduite d'un élevage caprin | 6 | relier | CS conduite d'un élevage caprin | FOR.1052 | 46321221 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Conduite de l'élevage porcin | 6 | relier | CS conduite d'un élevage porcin | FOR.975 | 46321224 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Pilote de machines de bûcheronnage | 6 | relier | CS pilote de machines de bûcheronnage | FOR.4171 | 46321006 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Agent de contrôle non destructif | 5 | relier | CS agent de contrôle non destructif | FOR.519 | 46122001 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Conduite d'un élevage de production avicole | 4 | relier | CS conduite d'un élevage de production avicole | FOR.10797 | 46321225 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Technicien spécialisé en transformation laitière | 3 | relier | CS technicien spécialisé en transformation laitière | FOR.939 | 46322104 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Techniques cynégétiques | 3 | relier | CS techniques cynégétiques | FOR.10796 | 46321304 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Première Main Haute Couture | 2 | ne pas relier |  |  |  | aucun CS de l'Onisep au même nom (le plus proche : « CS pilotage de machines agricoles et travaux mécanisés à haute technicité », 10% des mots) |
| Conduite de la production de plantes à parfum, aromatiques et médicinale | 2 | relier | CS conduite de la production de plantes à parfum, aromatiques et médicinales | FOR.1095 | 46321107 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Commercialisation des vins | 2 | ne pas relier |  |  |  | aucun CS de l'Onisep au même nom (le plus proche : « CS production, transformation et commercialisation des produits fermiers », 17% des mots) |
| Tourisme vert, accueil et animation en milieu rural | 2 | ne pas relier |  |  |  | aucun CS de l'Onisep au même nom (le plus proche : « CS accueil réception », 14% des mots) |
| Encadrement secteur sportif opt. activités aquatiques& de la natation | 1 | ne pas relier |  |  |  | aucun CS de l'Onisep au même nom (le plus proche : « CS encadrement secteur sportif option multi-activités physiques ou sportives pour tous », 42% des mots) |
| Apiculture | 1 | relier | CS apiculture | FOR.3389 | 46321218 | même libellé, mots pour mots (pluriel et abréviations « techn. », « opt. » mis à part) |
| Commercialisation du bétail : acheteur-estimateur | 1 | ne pas relier |  |  |  | aucun CS de l'Onisep au même nom (le plus proche : « CS production, transformation et commercialisation des produits fermiers », 12% des mots) |
| Agent de collecte approvisionnement | 1 | ne pas relier |  |  |  | aucun CS de l'Onisep au même nom (le plus proche : « CS agent de contrôle non destructif », 17% des mots) |
| Conduite de productions en arboriculture fruitière | 1 | ne pas relier |  |  |  | aucun CS de l'Onisep au même nom (le plus proche : « CS conduite de productions maraîchères  », 40% des mots) |
