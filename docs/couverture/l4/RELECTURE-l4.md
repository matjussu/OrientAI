# Relecture groupée du lot L4 (formations spécifiques), pour Matteo

Une séance, sept sections. Réponds section par section : « ok » (toutes les recos) ou les lignes à changer. Rien de ce qui suit n'est montré à un élève avant ta réponse (rangements et rattachements proposés) ; elle est recopiée dans les tables avec son numéro. Détail : `relecture/*.csv`.

Fiches neuves du lot : bpjeps 147, cs 846, dejeps 3, deust 103, dn_made 329, dna 57, dsp 4, ecole_art 36, ecole_ingenieur 550, efts 450, iep 46, titre_pro 406 (2977).

## 1. Types rangés d'un bloc : 5 types, 1018 formations

Un poste par type, pour les types d'un seul domaine. Une école d'ingénieurs reste en ingénieur quelle que soit sa spécialité (section 5).

| type | fiches | domaine | raison | reco |
|---|---|---|---|---|
| dn_made | 329 | Arts, design et image | arts ; groupe 134 (autres disciplines artistiques et spécialités artistiques plurivalentes), le DN MADE couvre plusieurs métiers d'art et du design | valider |
| dna | 57 | Arts, design et image | arts ; groupe 134, comme le DN MADE | valider |
| ecole_art | 36 | Arts, design et image | arts ; groupe 134, comme le DN MADE | valider |
| ecole_ingenieur | 550 | Sciences de l'ingénieur | ingénieur ; secteur SISE 41 (formation générale aux métiers de l'ingénieur) ; la spécialité de l'école est lue à part (conception, section 3) | valider |
| iep | 46 | Droit | droit ; groupe 128 (droit, sciences politiques) | valider |

Réponse : ok / autre domaine.

## 2. Spécialités rapprochées du RNCP : 137 spécialités, 1960 formations

Chaque spécialité Parcoursup est rapprochée d'une fiche du RNCP de France compétences (export du 05/10/2026) par l'intitulé égal, normé (marques de type, de niveau, de genre et option retirées des deux côtés) ; son code NSF donne le groupe, le groupe donne le domaine. Échantillon de 20 rapprochements et toutes les options relus à l'œil le 27/10, tous justes. Résumé par type et domaine (liste complète dans le CSV) :

| type | domaine | fiches |
|---|---|---|
| bpjeps | Sport | 147 |
| cs | Sciences de l'ingénieur | 348 |
| cs | Tourisme, hôtellerie et restauration | 188 |
| cs | Sciences de la vie | 167 |
| cs | Sport | 105 |
| cs | Économie et gestion | 19 |
| cs | Transport et logistique | 18 |
| cs | Lettres, langues et communication | 1 |
| dejeps | Sport | 3 |
| deust | Santé | 89 |
| deust | Sport | 9 |
| deust | Lettres, langues et communication | 2 |
| deust | Économie et gestion | 1 |
| deust | Sciences de l'ingénieur | 1 |
| deust | Sciences de la vie | 1 |
| dsp | Informatique | 2 |
| dsp | Sciences de l'ingénieur | 2 |
| efts | Sciences humaines | 450 |
| titre_pro | Économie et gestion | 153 |
| titre_pro | Transport et logistique | 119 |
| titre_pro | Informatique | 39 |
| titre_pro | Sciences de l'ingénieur | 36 |
| titre_pro | Lettres, langues et communication | 22 |
| titre_pro | Tourisme, hôtellerie et restauration | 18 |
| titre_pro | Arts, design et image | 16 |
| titre_pro | Sciences humaines | 3 |
| titre_pro | Sécurité | 1 |

Recos : « valider » pour 117 spécialités ; « à trancher » pour 20 (domaine d'affichage du groupe encore proposé, CSV).

Réponse : ok / lignes à changer.

## 3. Formations laissées dehors : 459 fiches des types du lot

Aucune fiche RNCP de même intitulé, ou des fiches de groupes NSF différents : rien n'est deviné. Les FCIL sont des certifications locales, sans fiche nationale. Le CSV donne chaque spécialité, avec les groupes en présence.

| type | cause | fiches | reco |
|---|---|---|---|
| titre_pro | fiches RNCP aux groupes NSF | 119 | dehors pour ce lot |
| fcil | type sans famille RNCP (certification locale, aucune fiche nationale) | 102 | dehors pour ce lot |
| titre_pro | aucune fiche RNCP de même intitulé | 82 | dehors pour ce lot |
| deust | fiches RNCP aux groupes NSF | 50 | dehors pour ce lot |
| cs | aucune fiche RNCP de même intitulé | 44 | dehors pour ce lot |
| cs | fiches RNCP aux groupes NSF | 42 | dehors pour ce lot |
| dsp | aucune fiche RNCP de même intitulé | 7 | dehors pour ce lot |
| dsp | fiches RNCP aux groupes NSF | 7 | dehors pour ce lot |
| deust | aucune fiche RNCP de même intitulé | 5 | dehors pour ce lot |
| bpjeps | fiches RNCP aux groupes NSF | 1 | dehors pour ce lot |

Réponse : ok / spécialités à ranger (dire le domaine).

## 4. Spécialité des écoles d'ingénieurs : 550 fiches

Source : les diplômes d'ingénieur qu'Onisep publie à la même UAI (`mesures/specialites_ingenieur.csv`). Un seul : sa spécialité ; plusieurs : tous listés, aucun choisi ; aucun : dit. Rien n'est lu dans l'intitulé de la fiche.

| verdict | fiches |
|---|---|
| plusieurs | 94 |
| un | 285 |
| aucun | 120 |
| bachelor | 51 |

Réponse : ok / non.

## 5. Insertion d'une école d'ingénieurs : règle du diplôme unique (140 fiches)

Une formation post-bac d'école d'ingénieurs est reliée au taux InserSup du seul diplôme d'ingénieur que son établissement publie (même établissement, contrôle T-INGENIEUR-UNIQUE). Les intitulés diffèrent par construction : la règle est proposée, aucun taux n'est montré avant ta réponse. Reco : valider (le diplôme est le seul de l'école ; plusieurs diplômes ou aucun : non disponible, avec sa raison).

Réponse : ok / non.

## 6. Fiches déjà en base de type « autre » que les types neufs désignent : 13

Elles gardent leur type et leur rangement validé (règles « autre » de regles_par_type.csv) ; les retyper change le type d'une fiche servie : avec la version P1 de src/v2, qui apprend les types neufs.

| id | type_actuel | intitule | reco |
|---|---|---|---|
| psup:24753 | autre | FCIL - Secrétariat médical | retyper avec la version P1 de src/v2 |
| psup:24759 | autre | FCIL - secrétariat médical | retyper avec la version P1 de src/v2 |
| psup:24762 | autre | FCIL - secrétariat médical | retyper avec la version P1 de src/v2 |
| psup:24858 | autre | FCIL - secrétariat médical | retyper avec la version P1 de src/v2 |
| psup:25349 | autre | FCIL - secrétariat médical | retyper avec la version P1 de src/v2 |
| psup:27790 | autre | FCIL - secrétariat médical | retyper avec la version P1 de src/v2 |
| psup:32300 | autre | DSP - Développement et exploitation de parcs informatiques | retyper avec la version P1 de src/v2 |
| psup:35901 | autre | FCIL - secrétariat médical | retyper avec la version P1 de src/v2 |
| psup:39835 | autre | DEUST - Infrastructures numériques | retyper avec la version P1 de src/v2 |
| psup:40080 | autre | DN MADE - Graphisme - Design numérique/ motion design - DATA design | retyper avec la version P1 de src/v2 |
| psup:48695 | autre | FCIL - secrétariat médical | retyper avec la version P1 de src/v2 |
| psup:50085 | autre | FCIL - Vendeurs en parapharmacie | retyper avec la version P1 de src/v2 |
| psup_app:49935 | autre | DSP - Développement et exploitation de parcs informatiques - en apprentissage | retyper avec la version P1 de src/v2 |

Réponse : ok / non.

## 6 bis. Doubles neufs : 2

Entrés avec les licences Sciences et technologies tranchées en 13655. Le rangement refuse un principal supplémentaire sur une double : ils restent rangés par la mention de leur fiche, proposés, jusqu'à ta réponse.

| id | intitule | reco |
|---|---|---|
| psup:19206 | Double licence - Sciences et technologies / Musicologie - Physique et musicologie | double Sciences et technologies + Musicologie : deux principaux, sans le principal supplémentaire (maths) de la licence Sciences et technologies |
| psup:28459 | Double licence - SCIENCES - MUSICOLOGIE | à trancher |

Réponse : ok / autre.

## 7. Constats sans décision (BACKLOG)

- Suite et métiers : aucun lien pour les types du lot (complétude, `mesures/completude_l4.json`) ; métiers par la table de correspondance Onisep des spécialités, chaînes de procédure (droit, travail social, écoles d'art, IEP).
- Insertion : aucune source ouverte par formation pour l'EFTS, le DN MADE, le DNA, les écoles d'art, les IEP, le BPJEPS ; apprentissage absent des jeux utilisés (CS, titres pro, DEUST, EFTS).
- « Droit et maths » (13655) : aucune double licence Droit-Mathématiques dans Parcoursup 2025 (0 intitulé, mesure du 27/10) ; ce que les outils rendent est au test d'accès.
- Insertion des doubles de L3 : 164 fiches gardent leur rattachement d'établissement proposé après la recopie de 13655, qui portait sur leur rangement. La règle de prudence (« la ligne de la source ne décrit peut-être qu'une des deux mentions ») ne se lève que lien par lien (`liens_releves.csv`). La relecture L3 (section 6) l'annonçait levée par la recopie : c'était imprécis. Question pour toi : valider ces rattachements, ou les garder cachés (B217).

## Réponse de Matteo (13693, 28/10/2026, 07h17), relayée par Jarvis

Recopiée le 28/10 (ordre 2026-10-28-0840), texte de Jarvis dans le session-resume du 28/10 :

- **a) Droit-Maths** (section 7, troisième constat) : constat compris. La double demandée n'existe pas dans Parcoursup 2025 ; ce que l'outil rend sur cette demande reste B229.
- **b) Insertion des 164 doubles de L3** (section 7, quatrième constat) : gardés cachés (B217) ; à débloquer en P2 lien par lien (`liens_releves.csv`), jamais en bloc.
- **c) Règle du diplôme d'ingénieur unique** (section 5, 140 fiches, T-INGENIEUR-UNIQUE) : validée. Recopie dans la construction : statut `valide` et relecteur « Matteo (13693) » sur les liens de la règle `diplome_unique_ecole_ingenieur`, à la base de P2 (B224).

Sections 1, 2, 3, 4, 6 et 6 bis : la réponse relayée ne les nomme pas (Jarvis : son point 13690 n'avait présenté que a, b et c) ; posées à Matteo le 28/10, réponse ci-dessous.

## Réponse de Matteo (13712, 28/10/2026, 08h54, « Ok 1-6 », sur les recos de Jarvis 13711), relayée par Jarvis

Recopiée le 28/10 dans les tables par `recopier_relecture_13712.py` (état d'avant vérifié ligne par ligne) :

1. **Types rangés d'un bloc** (1 018) : validés tels quels (DN MADE, DNA, écoles d'art en Arts, design et image ; écoles d'ingénieurs en Sciences de l'ingénieur ; IEP en Droit). `specifiques_nsf.csv`, 5 lignes.
2. **Spécialités RNCP** : les 117 « valider » validées. Les 20 « à trancher » : les 19 du groupe 335 en Sport (ligne d'affichage `nsf;grp;335` validée), SAUF « BPJEPS Spécialité Animateur - Mention Animation socio-éducative ou culturelle » (1 fiche) en Sciences humaines (poste décidé : groupe 332, affiché en Sciences humaines) ; « Titre Professionnel - Formateur Professionnel d'Adultes (Bac + 2) » (2 fiches) en Enseignement et éducation (ligne `nsf;grp;333`). Mesure du 28/10 sur la base L4 : les groupes 335 et 333 ne rangent que les fiches de ces lignes (264 et 2).
3. **Les 459 dehors ne restent pas dehors** (couverture totale) : un rangement proposé pour chacune pendant P2, relecture groupée soumise à Matteo par Jarvis ; les FCIL sans domaine sûr entrent avec « domaine non précisé », jamais un domaine deviné. BACKLOG B263.
4. **Spécialité des écoles d'ingénieurs** (550) : validée (un diplôme : affiché ; plusieurs : tous listés sans choix ; aucun : dit). Entre avec les suites des formations spécifiques (B225).
6. **Les 13 fiches « autre »** : retypées dans la version P2 (v2s), rangement inchangé (`base_etape_c.fiche_postbac`, `graphe_domaines._par_type`).
6 bis. **psup:19206 et psup:28459** : deux principaux (Sciences et technologies + Musicologie), sans le principal supplémentaire maths (`doubles_licences.csv`).

La section 5 (règle du diplôme d'ingénieur unique) est validée par 13693 c, ci-dessus : `data/reference/debouches/regles_relues.csv`.
