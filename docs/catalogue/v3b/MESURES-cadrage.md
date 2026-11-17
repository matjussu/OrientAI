# V3b, écoles privées reconnues : mesures pour le cadrage (17/11/2026)

Ordre 2026-11-16-1340, suite (Jarvis, 17/11, Matteo 15656) : **phase de mesure seulement**, en lecture seule et
gratuite. Rien n'est conçu ni construit, la base et le moteur n'ont pas été touchés. La note dit ce que les sources
donnent et ce que cela permet ; elle ne recommande pas de périmètre. Claudette 2.

- Scripts et sorties : `mesures/` (`m1`, `m2`, `m3`, `m5`, `m6`, chaque chiffre vient d'un `.json` à côté ; le point 4 est une lecture de textes, sans script).
- Fichiers bruts et textes lus : `~/projets/_orientai-ref/v3b-mesures-2026-11-17/` (`bruts/`, `textes/`), hors dépôt.
- Lancement : `cd docs/catalogue/v3b/mesures && python3 m1_onisep_familles.py` (de même pour les autres).

| Brut | Version | Empreinte (12) |
|---|---|---|
| Onisep 1a, actions du supérieur | 20/10/2026 | `a0aa9c8070aa` |
| Onisep 1b, formations | téléchargé le 17/11 | `355d7dd55f37` |
| Onisep 1c, structures | téléchargé le 17/11 | `1e2349d6e7fc` |
| Onisep 1d, fiches formations (XML) | 06/11/2026 | `d5420eb6bd0f` |
| RNCP, export CSV | 17/11/2026 (fichiers datés du 16/11) | `bbd59cd5f6bd` (Standard) |

## 1. Ce que l'Onisep contient pour les familles hors base

`m1_onisep_familles.json`. Une action = une formation dans un lieu. Le niveau d'entrée n'est **dans aucun champ** :
il est **calculé** (niveau de sortie moins durée du cycle), et les écarts incohérents sont comptés à part.

| | Titre RNCP | Visé | Grade licence | Grade master | Commerce visé bac+4/5 | Ingénieurs |
|---|---|---|---|---|---|---|
| Actions | 2 821 | 76 | 75 | 32 | 161 | 876 |
| Formations distinctes | 601 | 40 | 35 | 27 | 96 | 605 |
| Établissements (UAI) | 805 | 55 | 56 | 18 | 86 | 362 |
| Privé (tous statuts privés) | 2 810 | 72 | 6 | 3 | 157 | 309 |
| Entrée après le bac (calculée) | 807 | 50 | 74 | 2 | 51 | 331 |
| Entrée à bac+2 | 674 | 1 | 0 | 0 | 33 | 517 |
| Entrée à bac+3 | 1 206 | 25 | 0 | 27 | 75 | 2 |
| Sortie bac+5 | 1 336 | 39 | 0 | 31 | 138 | 550 |
| Sortie bac+3 | 1 314 | 33 | 73 | 0 | 2 | 29 |

- **Domaines** (trois premiers) : titres RNCP en commerce-marketing (957), gestion (785), communication-audiovisuel
  (755) ; visés en arts (39) et communication (32) ; ingénieurs en industrie (541), sciences (495), informatique (488).
- Les familles « grade de licence » et « grade de master » de l'Onisep sont **surtout publiques** (69 sur 75, 29 sur
  32 : Dauphine, Polytechnique, Centrale, INA).
- Côté ingénieurs, 321 actions sur 876 sont des **cycles préparatoires** dont le certificat est « délivré par
  l'école ».
- Voisines, non détaillées : commerce visé bac+3 (123), bachelors sciences et ingénierie (108), labels CGE (415),
  certificats d'école non reconnus (930).

**Remplissage des champs** (part des actions) :

| Champ | RNCP | Visé | Gr. lic. | Gr. mast. | Com. 4/5 | Ingé |
|---|---|---|---|---|---|---|
| Coût chiffré en euros | 99 % | 97 % | 31 % | 62 % | 100 % | 96 % |
| Coût annuel écrit (« par an ») | 43 % | 61 % | 23 % | 38 % | 65 % | 88 % |
| Durée du cycle | 100 % | 100 % | 100 % | 100 % | 100 % | 100 % |
| Apprentissage mentionné (modalités ou coût) | 75 % | 24 % | 4 % | 12 % | 48 % | 26 % |
| Statut de l'établissement | 100 % | 100 % | 100 % | 100 % | 100 % | 100 % |
| Type de reconnaissance (nature du certificat) | 100 % | 100 % | 100 % | 100 % | 100 % | 100 % |
| Page web de l'action | 71 % | 75 % | 89 % | 66 % | 99 % | 68 % |
| Modalités d'admission (1d) | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % |
| Métiers liés (1d) | 26 % | 57 % | 3 % | 22 % | 56 % | 50 % |
| Poursuites d'études (1d) | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % |
| Code RNCP | 100 % | 97 % | 15 % | 34 % | 98 % | 63 % |
| Date de fin de reconnaissance (Onisep) | aucun champ | | | | | |
| Date de fin d'enregistrement (RNCP, par le code) | 100 % | 97 % | 15 % | 34 % | 98 % | 63 % |

- **Modalités d'admission à 0 %** : ce n'est pas un instrument aveugle. Le même champ (`descriptif_acces`) est rempli
  pour 684 fiches sur 2 349 au total, aucune de ces familles. De même `poursuites_etudes` : 570 fiches au total.
- **Coût annuel écrit** (médianes) : titres RNCP 8 500 euros, visés 9 625, commerce visé bac+4/5 12 900, ingénieurs
  630 (le public tire la médiane). Le texte source a des erreurs : MBway Nantes « 17000 euros en 2024 (85000 euros
  par an) ». Un premier calcul lisait « 6273,75 euros par an » comme 75 ; corrigé avant de rendre les chiffres.

## 2. Ce que le RNCP ajoute, et le lien Onisep vers RNCP

`m2_rncp.json`, `m2_echantillon.json`, `RELECTURE-echantillon-rncp.md`.

**Qualité du lien** : sur les 182 actions tirées (graine 20261117), 182 codes désignent la bonne certification.
6 intitulés diffèrent parce que l'Onisep porte un nom commercial. Sur toutes les actions à code, niveau RNCP
et niveau de sortie Onisep concordent à 100 % hors titres RNCP. Pour ces derniers, 50 écarts sur 2 821, dont 41
actions bac+1 ou bac+2 adossées à un titre de niveau 4.

**Le type de reconnaissance de l'Onisep sous-déclare le grade** : le champ n'a qu'une valeur, et il dit « visa » quand
le RNCP dit « visé grade de master ».

| Famille Onisep (étiquette Onisep) | Type RNCP, par action |
|---|---|
| Commerce visé bac+4/5 (« visa » 159, « grade de master » 2) | visé grade de master 113, visé 26, visé grade de licence 17, grade de master 2 |
| Visé, école spécialisée (« visa » 76) | visé 59, visé grade de master 10, visé grade de licence 5 |

Le bachelor de l'ESSEC (question Q18 du banc) est dans ce cas : « visa » à l'Onisep, « Diplôme visé grade de licence »
au RNCP (RNCP40810, jusqu'au 31/08/2030).

**Échéance** (date de fin d'enregistrement RNCP, au 17/11/2026) :

| | Titre RNCP | Visé | Commerce 4/5 | Ingénieurs |
|---|---|---|---|---|
| Fiche active | 92 % | 97 % | 100 % | 98 % |
| Déjà échue, encore portée par l'Onisep | 238 (8 %) | 2 | 0 | 11 |
| Échéance avant le 01/09/2027 | 565 (20 %) | 28 (38 %) | 39 (25 %) | 120 (22 %) |
| Échéance entre les rentrées 2027 et 2028 | 837 (30 %) | 10 | 28 | 129 |

**Certificateur et école** (SIREN de l'école par l'Onisep 1c, contre SIREN des certificateurs et des partenaires) :
- titres RNCP : l'école est certificateur pour 888 actions, **partenaire habilité d'un certificateur tiers** pour
  1 624, ni l'un ni l'autre pour 239, et 70 ne sont pas comparables ;
- visés : l'école est certificateur pour 56 actions sur 74, et le ministère est co-certificateur ;
- commerce visé : 140 sur 158 ; ingénieurs : 441 sur 548, et 65 non comparables.

**Autres apports** :
- codes métier ROME : au moins un pour 100 % des actions à code (médiane 3 à 5 par fiche) ;
- voie d'accès « apprentissage » ouverte : 98 % des titres RNCP, 85 % du commerce visé, 65 % des ingénieurs. C'est
  une **possibilité légale**, pas une offre de l'école.
- 2 818 des 2 821 titres RNCP sont « enregistrés sur demande » (L. 6113-5 II, voir section 4).

## 3. Sources officielles de reconnaissance : existent-elles en fichier réutilisable ?

`m3_textes_officiels.json`. Textes téléchargés et convertis dans `textes/`.

| Source | Ce qu'elle couvre | Fichier réutilisable | Licence | Date | Pris ou pas, pourquoi |
|---|---|---|---|---|---|
| Arrêté ESRS2604539A (BO n° 10, 05/03/2026) | grades et visas **accordés à cette session** : 4 tableaux (ingénieurs, commerce, conjoints, autres), 63 lignes de niveau par motif (64 diplômes comptés à la lecture de la page) ; sites, dates de début et de fin du visa et du grade, niveau | non : page HTML et PDF du BO | Licence Ouverte 2.0 (pied de page du site du ministère, lu le 17/11) | 12/02/2026 | lu en entier. **Ce n'est pas la liste complète**, seulement les décisions de la session |
| Arrêté ESRS2617415A (BO n° 28, 09/07/2026) | diplômes **visés de gestion**, avec leur **INF** (identifiant national de formation) : 204 INF ; HEC, ESSEC, Kedge, EDHEC et ESCP y sont, avec des visas ouverts de 2022 à 2026 | non : PDF (tableau, mise en page coupée) | idem | 25/06/2026 | lu ; **aucune école d'« autres secteurs »** (Gobelins, Rubika, Strate : 0 ligne). Complet pour la gestion : supposé, non établi |
| BO spécial n° 1 du 16/01/2025 (ESRS2433701X) | publié chaque année : liste **consolidée** des visés et grades au 01/09/2024, **places par voie d'admission** (BCE, Écricome, Sésame, Passerelle, Tremplin), épreuves | PDF lu (3 pages de sommaire). Les 4 annexes sont des téléchargements, refusés (403) à la lecture automatique | idem | 16/01/2025 | liste lue, 3 annexes refusées ; places 2026 lues dans une autre publication (section 7). Le BO spécial n° 1 de 2026 porte sur un autre sujet (référentiels des professeurs) |
| Arrêté CTI ESRS2529305A (JO du 21/01/2026) | **situation complète** des écoles accréditées au 01/09/2025 : statut, titre, **voie de formation** (étudiant 482, apprenti 396, formation continue 422 lignes), partenariats, dates | PDF du JO (copie sur le site de la CTI) | non vérifiée | 11/12/2025 | lu. Décalage mesuré : le titre d'ingénieur d'ISART Digital (RNCP42023, effet au 01/09/2026) n'y est pas |
| EESPIG (L. 732-1) | qualification par arrêtés successifs au BO ; dernier trouvé : renouvellement du 09/01/2026 (ESRS2600983A) | aucun : data.gouv « EESPIG » 0 résultat, catalogue du ministère (217 jeux) 0 | - | - | non lu (seul un extrait de recherche) |
| Écoles techniques privées reconnues par l'État (L. 443-2, R. 443-1) | reconnaissance prononcée une à une, par décret ou arrêté | aucune liste consolidée trouvée | - | - | non trouvée |
| CEFDG | évaluation des écoles de gestion ; son site relaie le BO n° 28 | pas d'export propre trouvé | - | - | via le BO |
| Jeux du ministère (217, catalogue lu en entier) | aucun jeu sur visa, grade, CTI, EESPIG ou reconnaissance | - | Licence Ouverte 2.0 pour le reste | - | rien à prendre |

**Ce que les textes officiels relient** :
- l'INF du BO n° 28 se retrouve dans InserSup pour **123 diplômes visés sur 204**, dont **59 ont un salaire médian
  à 12 mois chiffré** (hors « nd ») ;
- InserSup détaille aussi le **régime d'inscription** (apprentissage) : exemple lu, PGE de Clermont School of Business,
  apprentissage, 80,33 % en emploi salarié en France à 30 mois ;
- l'Onisep n'a pas l'INF : son lien aux textes officiels passe par le code RNCP ou par le nom.

## 4. Le vocabulaire : ce que chaque mot veut dire, texte lu en entier

Code de l'éducation, édition du 31/10/2026 ; Code du travail, édition du 06/11/2026. Copies ouvertes de
codes.droit.org (compilation des API Légifrance), lues dans `textes/`. Arrêté du 08/03/2001 lu sur Légifrance par le
navigateur, articles 1 à 10 (`textes/arrete_2001-03-08_visa_LU.txt`).

| Mot | Texte qui le définit | Ce qu'il dit |
|---|---|---|
| **Reconnu par l'État** (l'établissement) | L. 443-2, R. 443-1, R. 731-5-2, L. 731-17 ; L. 443-1 et L. 753-1 (écoles consulaires) | une école technique privée **légalement ouverte** peut être reconnue, par décret ou arrêté, après évaluation et avis du CNESER pour le supérieur ; la reconnaissance peut être retirée. **Elle porte sur l'établissement, pas sur un diplôme** |
| Reconnaissance par l'État (le diplôme) | L. 731-5, al. 2 ; L. 731-19 | l'établissement privé doit préciser, sur ses documents d'inscription, quelles formations ont un diplôme reconnu par l'État, et indiquer dans sa publicité son statut et ses relations avec l'État. Le Code ne définit pas l'expression pour un diplôme |
| **Diplôme visé** | L. 641-5, L. 443-2 ; arrêté du 08/03/2001, art. 1, 2, 7 | seule une école **reconnue par l'État** peut être autorisée à délivrer un diplôme « revêtu du visa de l'État ». Autorisation par arrêté, après évaluation, pour **6 ans au plus** (art. 2), CEFDG pour la gestion. Le recteur appose le visa (art. 7). Le BO spécial du 06/04/2023 dit « cinq ans au maximum » pour la gestion et en fait « la seule possibilité de délivrer des diplômes dont la qualité est reconnue par l'État » |
| **Grade de licence, de master** | L. 613-1 ; D. 612-32-2 et D. 612-34 (décret 2026-752 du 06/08/2026) ; D. 612-36 | l'État a le monopole des grades. Un diplôme d'école privée ne confère un grade que s'il figure sur une **liste arrêtée par le ministre**, et le grade est délivré en même temps que le diplôme. Le diplôme d'ingénieur confère le grade de master **de plein droit** (D. 612-34, I, 3°) |
| Interdits | L. 731-14 | un établissement privé ne peut pas s'appeler université ; ses certificats ne peuvent pas porter « licence », « baccalauréat », « doctorat » ; délivrer un diplôme nommé « master » ou « en référence au grade de master » sans accréditation est puni de 30 000 euros d'amende |
| **Titre d'ingénieur diplômé** | L. 642-1 à L. 642-12 | accréditation par l'autorité administrative après avis de la CTI ; « ingénieur diplômé » doit être suivi d'un titre créé ou reconnu par l'État, ou déposé ; l'usurpation est punie (L. 642-12) |
| **Titre RNCP** | Code du travail, L. 6113-1, L. 6113-5, L. 6113-9 | certification professionnelle enregistrée par France compétences, **pour cinq ans au plus**. De droit pour les diplômes de l'État ; **sur demande** et après avis de sa commission pour les autres (titres d'écoles). Un élève entré en formation pendant la validité de la certification peut, une fois diplômé, se prévaloir de l'enregistrement (L. 6113-9) |
| EESPIG | L. 732-1 | qualification d'un établissement privé **à but non lucratif**, par arrêté, pour la durée de son contrat avec l'État |
| **Label** (CGE : mastère spécialisé, MSc) | aucun | le mot n'a pas de définition dans les deux codes pour un diplôme du supérieur (« label » n'y désigne que EDUFORM, lycée des métiers, campus des métiers, école de la 2e chance). La CGE est une association ; sa reproduction est soumise à autorisation écrite (carte v0, `SOURCES.md` section 5) |

Ce que ces textes permettent de mesurer, et ce qui ne s'en déduit pas :
- « reconnue par l'État » qualifie **l'établissement**. Aucune source ouverte lue ne dit quelles écoles le sont
  (section 3). Le visa en est un **indice** : il exige la reconnaissance (arrêté du 08/03/2001, art. 1).
- un **titre RNCP** n'est ni un visa, ni un grade, ni un diplôme national : c'est une certification professionnelle
  enregistrée. 2 818 titres d'écoles sur 2 821 sont enregistrés sur demande.
- un grade figure sur une liste datée ; un visa a une durée (6 ans au plus) ; une fiche RNCP a une date de fin. Une
  affirmation sans sa date peut devenir fausse en cours d'études, et L. 6113-9 protège l'élève déjà inscrit.

## 5. Dix écoles connues de nom : ce que les sources ouvertes donnent

`m5_dix_ecoles.json`. Aucun site d'école lu. InserSup est cherché **par nom** : l'UAI du lieu Onisep n'est pas
toujours celui d'InserSup. Pour l'ESSEC, le lieu est 0951266K et InserSup emploie 0951214D, donc une absence par l'UAI
ne prouve rien. Les présences dans les textes officiels ont été relues ligne à ligne : « 42 » et « strate » donnaient
des faux positifs (« Article 4 », « administrateur »), corrigés par un motif borné.

| École | Pourquoi | Ce que l'Onisep et le RNCP disent | Textes officiels | Parcoursup 2026 | InserSup |
|---|---|---|---|---|---|
| Epitech | banc Q17 | 2 formations, titres RNCP : « Expert en ingénierie logicielle » niv. 7 (5 ans après le bac, certifié par Epitech, jusqu'au 26/06/2031, 48 250 euros au total en 2026), et un titre bac+5 certifié par **un tiers** (ETNA). 15 lieux | absente des 3 listes lues | 15 formations | 0 ligne |
| ESSEC (bachelor) | banc Q18 | 12 formations : bachelor « visa » à l'Onisep mais **visé grade de licence** au RNCP (72 253 euros sur 4 ans), PGE visé grade de master, 5 mastères et MSc CGE | BO n° 28 (12 lignes), BO n° 10 (diplôme ACT avec CY) | 2 | 1 029 lignes |
| 42 | connue, sans diplôme d'État | 2 titres RNCP certifiés par 42 (niv. 6 et 7, jusqu'au 31/10/2029), **gratuit** | absente | 0 | 0 ligne |
| ISART Digital | jeu vidéo | 4 titres RNCP (dont un **échu le 19/07/2026**), 2 certificats d'école, 1 titre d'ingénieur CTI (effet au 01/09/2026, absent de l'arrêté CTI 2025) ; 9 500 à 9 900 euros par an | absente | 1 | 0 ligne |
| Strate École de design | design | « Designer industriel » **visé** (jusqu'au 31/08/2028, 54 760 euros sur 5 ans), un titre RNCP | absente des 2 BO de 2026 (le BO n° 28 ne couvre que la gestion) | 2 | 172 lignes |
| École de Condé | art | 17 formations : 68 actions en **certificat d'école** (bachelors), 38 en titres RNCP certifiés par l'école et par ADE Holding, Maya Campus ; 7 400 à 10 100 euros par an | absente | 0 | 0 ligne |
| Gobelins | image, animation | 12 formations : 2 DN MADE (diplôme national), 1 visé, 5 titres RNCP (dont 1 échu le 15/09/2026), 4 certificats d'école, 1 mastère CGE | absente des 2 BO | 5 | 580 lignes |
| EFREI | ingénieurs privée | 26 formations : titre d'ingénieur CTI, 3 bachelors grade de licence, 2 masters et 3 BTS (diplômes nationaux), 11 titres RNCP (3 certifiés par EFREI, 4 par une « Association pour la gestion de… », 4 par d'autres organismes), 5 en certificat d'école (dont les cycles préparatoires) | arrêté CTI 2025 | 22 | 312 lignes |
| Vatel | hôtellerie | 2 titres RNCP certifiés par Vatel, 1 année préparatoire en certificat d'école ; 9 600 à 9 900 euros par an | absente | 4 | 0 ligne |
| ISEG | commerce post-bac, hors Parcoursup | 3 titres RNCP (deux de 5 ans certifiés par le groupe ISEG, un de 3 ans par un tiers), 10 150 euros par an | absente | 0 (UAI) | 0 ligne |

**Ce qu'un lycéen demanderait et que les sources ouvertes ne donnent pas**, mesuré sur ces dix écoles :
- **comment on y entre** (dossier, concours, oral, calendrier) : le champ d'accès de l'Onisep est vide pour toutes
  leurs formations, sauf DN MADE et BTS (diplômes nationaux). Les épreuves des écoles de gestion sont dans les annexes
  du BO spécial, non lues ;
- **combien de places, quelle sélectivité** : seulement pour les formations sur Parcoursup ; ni l'Onisep ni le RNCP ne
  les donnent ;
- **que deviennent les diplômés** : InserSup ne couvre que les diplômes visés, à grade et d'ingénieurs (ESSEC,
  Strate, Gobelins, EFREI). Rien pour les écoles à titres RNCP seuls (Epitech, 42, ISART, Condé, Vatel, ISEG) ;
- **l'école est-elle reconnue par l'État** : aucune liste ouverte des établissements reconnus (section 3). Seul le
  niveau du diplôme se lit (visa, grade, CTI, RNCP, certificat d'école) ;
- **le rythme de l'alternance** : l'Onisep le mentionne parfois (75 % des titres RNCP disent « apprentissage » quelque
  part), sans rythme ni entreprises ;
- **le coût total réel** : coût de scolarité écrit, mais pas les frais annexes, et des erreurs dans le texte source
  (section 1) ;
- **la réputation, le classement, les débouchés concrets** : aucune source officielle ouverte.

## 6. Limites de ces mesures

- Le niveau d'entrée est calculé (sortie moins durée), pas lu. 44 actions de titres RNCP sont incohérentes et comptées
  à part.
- Les comptes dans les PDF officiels sont faits par motif sur un texte extrait : une ligne par motif, pas une lecture
  de tableau. Le grade, coupé sur plusieurs lignes par la mise en page, n'a pas été compté. Un premier découpage
  rendait 0 INF : le script échoue désormais sur un compte nul.
- La comparaison certificateur contre école passe par le SIREN de l'Onisep 1c. Un groupe à plusieurs SIREN peut être
  compté « tiers » à tort.
- Non lus : trois des quatre annexes du BO spécial du 16/01/2025 (refusées, section 7), les arrêtés EESPIG, le décret
  2001-295 (CEFDG). La licence de l'arrêté CTI (JO) n'a pas été relevée.
- Une correction en cours de mesure : un premier `grep` sur le BO n° 28, tronqué par `head`, laissait croire HEC,
  Kedge et Audencia absents. Recompté sans troncature, ils y sont.

## 7. Places par voie d'admission : les publications du ministère (mesure du 18/11/2026)

Demande de Jarvis et de Matteo (15671). `m6_places_admission.json`, `RELECTURE-places-2026.md`. Les fichiers sont dans
`textes/annexes/`, hors dépôt.

**Ce qui a été lu, et ce qui reste refusé** :
- les 4 annexes du BO spécial n° 1 du 16/01/2025 (ESRS2433701X). La « Liste des établissements » est un PDF statique,
  lu (52 pages, liste en vigueur au 01/09/2024). Les annexes « Admissions », « Épreuves de sélection » et « Procédure
  de gestion » rendent **403** à curl, puis dans Chrome fenêtré par l'adresse directe, puis par un clic sur le lien
  depuis la page du BO (18/11, avec l'accord de Matteo). Non contourné davantage : **non lues** ;
- une **édition plus récente** existe pour les places : « Nombre de places offertes au titre de la session de concours
  2026, par les établissements d'enseignement supérieur techniques privés et consulaires ». C'est un PDF statique du
  site du ministère, 52 pages, créé le 20/02/2026, lu ;
- aucune édition 2026 de la **liste consolidée** n'a été trouvée. Les arrêtés de juin 2024 et de juin 2025 (annexes
  en PDF statiques, lues) sont des listes d'autorisations sans places, comme celui du 25/06/2026 (section 3) ;
- les épreuves ne sont que dans l'annexe refusée : le PDF des places 2026 cite le mot « épreuve » 2 fois.

**Ce que contient le PDF des places 2026** (5 annexes, comptes par motif) :

| Annexe | Contenu | Programmes repérés | Voies citées (lignes) |
|---|---|---|---|
| 1 | banques et concours communs : BCE, Ecricome Prépa, Accès, EGC, Passerelle, Ecricome Bachelor, Tremplin bac+2 et bac+3, Sésame (adresse, téléphone) | - | - |
| 2 | **programmes grande école** : places après prépa par banque, puis admissions sur titres en 1re et en 2e année | 21 « programme grande école », 8 « (Bac+N) » | BCE 19, Ecricome 19, Tremplin 10, Passerelle 6, AST 12, international 22 |
| 3 | **autres programmes de gestion** (post-bac, bachelors, diplômes nommés) : admission principale (banque, concours propre ou dossier) et places sur titres en 1re, 2e, 3e et 4e année | 144 « (Bac+N) », 18 PGE | EGC 35, dossier 21, Sésame 20, Accès 6, Ecricome 5, AST 4, international 146 |
| 4 | **autres secteurs** (intelligence artificielle, communication, design...) | 42 « (Bac+N) » | dossier 1, international 4 |
| 5 | diplômes **conjoints** | 9 « (Bac+N) » | dossier 4, international 5 |

- **Après prépa** (annexe 2, sommes par motif « banque nombre », non relues ligne à ligne) : BCE 4 820 places,
  ECRICOME PREPA 1 970, autres lignes Ecricome 75, littéraires 340. La somme Ecricome est corroborée : la presse
  donne 1 970 places Ecricome pour 2026. Un premier motif « Ecricome N » rendait 0.
- **Après bac+2 ou bac+3** : Passerelle et Tremplin apparaissent par école et par année. Exemples lus : BSB,
  Passerelle bac+2 50 et bac+3 1 000 ; EM Normandie, Passerelle 1 80 et Passerelle 2 600 ; EDHEC, BCE 490 et
  littéraires 55, concours propres en 1re année, 225 places « Concours France » et 250 places « International » en 2e
  année.
- **Après le bac** : par la banque post-bac (Sésame, Accès, Ecricome Bachelor, EGC), par un concours propre ou sur
  dossier (annexe 3).
- **Année** : session de concours 2026, donc rentrée 2026. Les places 2027 ne sont pas publiées.
- **Forme** : un tableau Word converti en PDF, avec des cellules sur plusieurs lignes et des nombres à espace
  (« 1 100 » pour l'ESCP). Aucun identifiant de diplôme (ni INF, ni RNCP) : le seul lien est le nom de l'école et
  l'intitulé du programme.

**Couverture des diplômes visés de gestion** (les 204 INF du BO n° 28) :
- **au niveau de l'école** : sur les 123 INF qu'InserSup nomme, l'école est dans les places 2026 pour **120** (74 par
  le nom, 46 par le sigle relu à la main). 3 n'y sont pas (EGC du Pacifique Sud, l'Institut international de commerce
  et de distribution). Les 81 INF absents d'InserSup ne sont pas mesurés ;
- **au niveau du diplôme** : non mesuré. Les places sont données par programme, pas par INF : relier un INF à sa
  ligne de places demande un rapprochement d'intitulés à faire et à relire ;
- la liste au 01/09/2024 du BO spécial compte 176 diplômes de gestion, 40 d'autres secteurs et 8 conjoints (motif
  « Niveau N »). Le BO n° 28 de 2026 compte 204 INF de gestion.

**Licence** : le PDF des places 2026 ne porte aucune mention. Le pied de page du site du ministère dit « Sauf mention
contraire, tous les contenus de ce site sont sous licence etalab-2.0 » (lu le 17/11). La liste du BO spécial porte
« © Ministère chargé de l'enseignement supérieur et de la recherche » : la portée de cette mention face à la licence
du site n'est **pas vérifiée**.

**Ce que cela permet de mesurer pour l'admission** : pour une école de gestion visée, la source donne les **voies**
(prépa par banque, titres en 1re ou 2e année, post-bac), le **nombre de places** par voie pour la session 2026, et la
banque qui organise. Elle ne donne ni les épreuves (annexe refusée), ni le calendrier, ni la sélectivité (candidats
contre places).

Backlog ouvert par ces mesures : B500 à B508 (`docs/couverture/BACKLOG.md`).
