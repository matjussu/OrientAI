# Banc démo, 10 questions posées à la prod (03/10/2026)

Ordre 2026-10-03-2132 (questions validées par Matteo, 11339). Une passe sur la prod, sans reformulation, sans juge, par la même requête que le front. Réponses brutes : `reponses.json` ; inventaire de la base : `inventaire.json` (écrit et commité avant le passage : commit 46b72498, daté avant le premier tour).

- Prod avant : {"ok": true, "version": "v2f", "modele": "zai-glm-5-3", "modele_filtre": "mistral-small-2603", "serveur": "https://api.eu.mistral.ai", "prompt": "v4", "prompt_fichier_sha": "380505e5c9ff", "src_v2_sha": "54c2ee199c5c", "base_sha_fichier": "43bd6039c36d", "corpus_sha": "fd3d2ac321f1", "config_index": "page", "seuil_cosinus": 0.82, "base_empreinte": "204770a60d9b", "memoire_ttl_s": 7200.0, "conversations_actives": 0, "instances_attendues": 1}
- Prod après : {"ok": true, "version": "v2f", "modele": "zai-glm-5-3", "modele_filtre": "mistral-small-2603", "serveur": "https://api.eu.mistral.ai", "prompt": "v4", "prompt_fichier_sha": "380505e5c9ff", "src_v2_sha": "54c2ee199c5c", "base_sha_fichier": "43bd6039c36d", "corpus_sha": "fd3d2ac321f1", "config_index": "page", "seuil_cosinus": 0.82, "base_empreinte": "204770a60d9b", "memoire_ttl_s": 7200.0, "conversations_actives": 10, "instances_attendues": 1}
- Passe : 2026-10-03T19:36:44Z à 2026-10-03T19:39:19Z ; coût total 0.5874 USD (garde 2.8) ; arrêt : aucun
- Base inventoriée : 43bd6039c36d ; aucun lien d'une formation vers une formation suivante ni vers un métier (natures de lien : affiche_comme, rangee_dans, releve_de, sous_domaine_de ; types de noeud : diplome_etablissement, domaine, etablissement, filiere, formation, national ; champs métier : 0)

## Vue d'ensemble

| Q | latence client (s) | coût (USD) | outils | formations désignées | sources | « après » dans la base (chiffres) |
|---|---|---|---|---|---|---|
| Q1.1 | 12.45 | 0.034804 | 1 | 0 | 0 | partiel 2/554 |
| Q2.1 | 22.33 | 0.084306 | 4 | 0 | 5 | non 0/165 ; partiel 2/116 |
| Q3.1 | 13.9 | 0.054442 | 4 | 0 | 2 | partiel 2/116 ; non 0/180 |
| Q4.1 | 9.13 | 0.034803 | 2 | 0 | 3 | partiel 19/50 ; partiel 15/65 |
| Q5.1 | 20.45 | 0.0562 | 6 | 9 | 9 | oui 21/21 ; oui 20/20 ; oui 2/2 |
| Q6.1 | 7.16 | 0.030483 | 2 | 0 | 3 | oui 287/287 ; oui 513/513 |
| Q7.1 | 11.21 | 0.053005 | 4 | 0 | 2 | non 0/344 |
| Q8.1 | 17.54 | 0.093385 | 6 | 4 | 4 | non 0/6 |
| Q9.1 | 7.75 | 0.032332 | 3 | 0 | 1 | partiel 140/416 |
| Q10.1 | 4.71 | 0.025508 | 1 | 0 | 0 | partiel 19/50 ; partiel 140/416 ; non 0/57 |
| Q10.2 | 15.53 | 0.069063 | 4 | 0 | 2 |  |
| Q10.3 | 6.3 | 0.019038 | 0 | 0 | 0 |  |

Lecture de la dernière colonne : nombre de fiches concernées qui ont au moins un chiffre d'après (emploi, poursuite, salaire, réussite en santé) exposé par la vue `fait_expose`, sur le nombre de fiches de l'ensemble. La base n'a, en plus, 0 lien d'une formation vers une formation suivante ou un métier.

## Constats (mesurés dans les deux fichiers)

- Tours qui désignent au moins une formation : 2 sur 12 (Q5.1, Q8.1).
- Tours sans aucun outil qui lit les fiches de la base (chercher_formations, chercher_masters, comparer, lire_fiche, lister_valeurs, trouver_commune, trouver_formation) : 9 sur 12 (Q1.1, Q2.1, Q4.1, Q6.1, Q7.1, Q9.1, Q10.1, Q10.2, Q10.3). Leur réponse vient des procédures officielles (chercher_connaissance) ou du modèle seul.
- Tours avec des chiffres vérifiés contre la base : Q5.1 (12), Q8.1 (13).
- Appels d'outil en erreur : Q8.1 : chercher_masters filtre_invalide.
- Base : 0 lien d'une formation vers une formation suivante ou vers un métier ; les seuls « après » sont des chiffres (insertion, poursuite, réussite en santé), voir la dernière colonne.
- Latence : sur les 12 tours, la latence du serveur (trame done) dépasse celle mesurée par le client (rapport de 1.043 à 1.05), ce qui ne devrait pas arriver ; cause non cherchée (horloges supposées), les deux sont données.

## Q1

### Réponse de la prod

**Message 1** : « J'aime les maths, je ne sais pas quoi faire après le bac. Quelles options ? »

- Latence : 12.45 s côté client, 13.0 s côté serveur ; coût 0.034804 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 0 pages de procédure, ouvrir=False

Appels d'outils (1) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |

Formations désignées (0) :

- aucune

Sources (0) :

- aucune

Réponse complète :

> Aimer les maths, ça ouvre beaucoup de portes. Voici les grandes voies après le bac :
>
> **Les voies les plus « maths »**
> - **Licence de mathématiques** à l'université : 3 ans, la voie la plus théorique, puis master (2 ans) pour aller vers la recherche, l'enseignement, la data science ou la finance.
> - **CPGE scientifique** (2 ans, en lycée) : prépa intensive en maths et physique, puis concours pour intégrer une école d'ingénieurs.
> - **École d'ingénieurs avec prépa intégrée** : 5 ans après le bac, on entre directement, sans concours après une prépa séparée.
>
> **Les voies plus appliquées**
> - **BUT** (3 ans, en IUT) : par exemple informatique ou data, avec des maths appliquées et beaucoup de pratique.
> - **BTS** (2 ans, en lycée) : plus court et plus concret, mais moins de maths pures.
> - **Licence maths-éco ou maths-info** : pour combiner les maths avec un domaine d'application.
>
> **Côté débouchés** : recherche, enseignement, data science, intelligence artificielle, cryptographie, finance, actuariat, statistiques... Les profils solides en maths sont recherchés presque partout.
>
> Pour t'aider à cibler, deux questions :
>
> 1. Qu'est-ce qui t'attire dans les maths : la théorie et la recherche, ou plutôt les applications (données, informatique, finance, enseignement) ?
>
> 2. Tu es en quelle filière et avec quelles spécialités (ex. maths expertes + physique, maths + NSI, maths + SES) ?

### Ce que la base contient

| ensemble (cadrage écrit avant le passage) | formations | par type | chiffres d'après (base) | liens releve_de |
|---|---|---|---|---|
| domaine principal Maths (tous types) | 554 | master 180, licence 165, cpge 165, but 15, autre 13, cupge 11, ecole_ingenieur 5 | **partiel** 2/554 | exact_code 1 (1 fiches), rejete 6 (6 fiches), valide 1 (1 fiches) |

- domaine principal Maths (tous types) : taux d'emploi salarié en France (InserSup) 6 mois (portée diplome_etablissement) : 2 fiches; taux d'emploi salarié en France (InserSup) 12 mois (portée diplome_etablissement) : 2 fiches; taux d'emploi salarié en France (InserSup) 18 mois (portée diplome_etablissement) : 2 fiches; taux d'emploi stable 12 mois (portée diplome_etablissement) : 2 fiches. Admission : taux_acces 1227 dispo / 75 non.
  Insertion non disponible : insertion des masters non collectée (l'étape B-1 couvre le post-bac) (180); une classe préparatoire ne délivre pas de diplôme : aucun dispositif d'insertion ne la couvre (165); aucune source d'insertion par formation rattachée pour ce type de formation (24)

## Q2

### Réponse de la prod

**Message 1** : « Prépa MP ou licence de maths, qu'est-ce qui change pour la suite ? »

- Latence : 22.33 s côté client, 23.4 s côté serveur ; coût 0.084306 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 5 pages de procédure, ouvrir=False

Appels d'outils (4) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |
| 2 | `chercher_connaissance` | je cherche dans les procédures officielles : l'admission | 4 | 4 extraits trouvés dans les pages officielles |
| 3 | `chercher_connaissance` | je cherche encore dans les procédures officielles : l'admission | 4 | 4 extraits trouvés dans les pages officielles |
| 4 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |

Formations désignées (0) :

- aucune

Sources (5) :

- procédure : Ministère de l'Enseignement supérieur ; Classes préparatoires aux grandes écoles (CPGE) | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/classes-preparatoires-aux-grandes-ecoles-cpge-46496
- procédure : Légifrance ; Arrêté du 10 février 1995 fixant l'organisation générale des études et les horaires des classes préparatoires scientifiques aux grandes écoles, accessibles aux titulaires d'un baccalauréat ou d'un titre admis en équivalence ou d'une dispense - Légifrance https://www.legifrance.gouv.fr/loda/id/JORFTEXT000000734373
- procédure : Ministère de l'Enseignement supérieur ; La licence | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/la-licence-46163
- procédure : MonMaster ; Qui peut candidater sur Mon Master ? — La plateforme nationale des masters https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/
- procédure : Légifrance ; Article L612-6 - Code de l'éducation - Légifrance https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000046774869

Réponse complète :

> Bonne question : ces deux voies ne mènent pas du tout au même rythme d'études, ni à la même suite logique. Voici ce qui change.
>
> **Le principe de chaque voie**
>
> - **La prépa MP** (2 ans) est une voie de concours : la filière scientifique des CPGE prépare aux concours des écoles normales supérieures, des écoles d'ingénieurs, des écoles vétérinaires et militaires, organisés en 8 grandes banques d'épreuves (X-ENS et inter-ENS, Mines-Ponts, Centrale-Supélec, CCINP, e3a Polytech, banque PT, agro-véto, G2E), qui se subdivisent en plus d'une vingtaine de concours (Ministère de l'Enseignement supérieur). Tu y entres d'abord en MPSI ou MP2I, puis la seconde année MP (ou MPI/PSI) se choisit à la fin de la première année (Légifrance).
> - **La licence de maths** (3 ans) est une voie universitaire : elle commence par un socle pluridisciplinaire commun, puis se spécialise progressivement, pour te laisser mûrir ton orientation, y compris vers une licence professionnelle (Ministère de l'Enseignement supérieur).
>
> **Ce qui change pour la suite**
>
> - **Le diplôme** : la prépa ne délivre pas de diplôme, elle est faite pour décrocher une école en 2 ans. La licence, elle, est un diplôme national bac+3 à part entière : tu n'es jamais « les mains vides » si tu changes d'avis en cours de route.
> - **La suite naturelle** : après une licence, la voie directe est le master. La plateforme MonMaster est ouverte à tout titulaire (ou futur titulaire) d'un diplôme bac+3, et le diplôme national de licence confère le grade de licence qui permet de candidater (MonMaster). Et si tu es titulaire d'une licence et refusé partout en master malgré plusieurs demandes, tu as droit à une proposition d'inscription en master adaptée à ton projet (Légifrance).
> - **L'évaluation** : en prépa, tout est noté en continu et ta place aux concours se joue sur des épreuves écrites et orales. En licence, tu valides tes années par examens, avec plus de latitude dans ton rythme de travail.
> - **Les écoles d'ingénieurs après licence** : c'est possible dans la réalité (les écoles recrutent aussi des diplômés du premier cycle), mais je n'ai pas de section vérifiée sur ces modalités précises dans ma base — renseigne-toi directement sur les sites des écoles ou des concours qui t'intéressent.
>
> **En résumé** : la prépa MP est un pari à 2 ans sur les concours, très cadré, avec les écoles d'ingénieurs et les ENS en ligne de mire. La licence de maths est plus progressive, débouche naturellement sur le master (recherche, enseignement, data, etc.), et te laisse un diplôme à chaque étape.
>
> Deux questions pour t'aider plus concrètement : tu en es où aujourd'hui (terminale, bac déjà obtenu) ? Et tu vises plutôt ingénieur, ou plutôt maths appliquées à la recherche ou à la data ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Classes préparatoires aux grandes écoles (CPGE) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/classes-preparatoires-aux-grandes-ecoles-cpge-46496 (relevé le 2026-09-27)
> - Légifrance : « Arrêté du 10 février 1995 fixant l'organisation générale des études et les horaires des classes préparatoires scientifiques aux grandes écoles, accessibles aux titulaires d'un baccalauréat ou d'un titre admis en équivalence ou d'une dispense - Légifrance », https://www.legifrance.gouv.fr/loda/id/JORFTEXT000000734373 (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « La licence | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/la-licence-46163 (relevé le 2026-09-27)
> - MonMaster : « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/ (relevé le 2026-09-27)
> - Légifrance : « Article L612-6 - Code de l'éducation - Légifrance », https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000046774869 (relevé le 2026-09-27)

### Ce que la base contient

| ensemble (cadrage écrit avant le passage) | formations | par type | chiffres d'après (base) | liens releve_de |
|---|---|---|---|---|
| CPGE MPSI et MP2I (première année qui mène à MP) | 165 | cpge 165 | **non** 0/165 | aucun |
| licence, mention Mathématiques | 116 | licence 116 | **partiel** 2/116 | exact_code 1 (1 fiches), valide 1 (1 fiches) |

- CPGE MPSI et MP2I (première année qui mène à MP) : aucun chiffre d'après exposé. Admission : taux_acces 491 dispo / 4 non, places 491 dispo / 4 non.
  Insertion non disponible : une classe préparatoire ne délivre pas de diplôme : aucun dispositif d'insertion ne la couvre (165)
- licence, mention Mathématiques : taux d'emploi salarié en France (InserSup) 6 mois (portée diplome_etablissement) : 2 fiches; taux d'emploi salarié en France (InserSup) 12 mois (portée diplome_etablissement) : 2 fiches; taux d'emploi salarié en France (InserSup) 18 mois (portée diplome_etablissement) : 2 fiches; taux d'emploi stable 12 mois (portée diplome_etablissement) : 2 fiches. Admission : taux_acces 313 dispo / 35 non, places 313 dispo / 35 non.
  Insertion non disponible : InserSup ne diffuse aucun taux pour ce diplôme dans cet établissement (2 sortants, effectif trop faible) (16); InserSup ne diffuse aucun taux pour ce diplôme dans cet établissement (1 sortant, effectif trop faible) (13); établissement de la formation non identifié dans la cartographie Parcoursup (11)

## Q3

### Réponse de la prod

**Message 1** : « Après une licence de maths, je peux faire quoi ? »

- Latence : 13.9 s côté client, 14.6 s côté serveur ; coût 0.054442 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : rien
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 2 pages de procédure, ouvrir=False

Appels d'outils (4) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 3 | 3 extraits trouvés dans les pages officielles |
| 2 | `lister_valeurs` | je regarde les secteurs de master | 22 |  |
| 3 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 0 | aucune page officielle ne couvre la question |
| 4 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |

Formations désignées (0) :

- aucune

Sources (2) :

- procédure : Ministère de l'Enseignement supérieur ; La licence | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/la-licence-46163
- procédure : Ministère de l'Éducation nationale ; La réforme de la formation initiale des professeurs | Ministère de l'Education nationale https://www.education.gouv.fr/la-reforme-de-la-formation-initiale-des-professeurs-462747

Réponse complète :

> Bonne question : une licence de maths ouvre beaucoup de portes. Voici les grandes suites possibles.
>
> ## Le master, la suite la plus courante
> La licence permet de solliciter une inscription en cursus master (Ministère de l'Enseignement supérieur) : c'est 2 ans après la licence, en général via la plateforme MonMaster. Dans ma base (session 2025), un profil maths peut viser par exemple :
> - **Mathématiques** (145 masters recensés) : recherche, maths fondamentales ou appliquées ;
> - **Informatique** (300 masters) : data science, IA, développement ;
> - **Mathématique et informatique** (19 masters) ;
> - **Mathématiques appliquées et sciences sociales** (16 masters) : économie, finance, statistiques.
>
> ## L'enseignement
> - **Professeur des écoles** : le concours de recrutement (CRPE) est accessible à bac+3 dès la session 2026, avec des épreuves portant notamment sur les mathématiques et le français (Ministère de l'Éducation nationale). Une licence « professorat des écoles » (LPE) dédiée est annoncée pour la rentrée 2026 — c'est prévu mais pas encore en vigueur (Ministère de l'Éducation nationale).
> - **Second degré** : les concours de type Capes, CPE, Capet et CAPLP sont désormais accessibles à bac+3 (Ministère de l'Éducation nationale).
>
> ## La licence professionnelle
> C'est un débouché naturel depuis une licence, via des parcours adaptés dès la 2e année, si tu veux une insertion plus rapide et plus appliquée (Ministère de l'Enseignement supérieur).
>
> ## L'insertion directe
> La licence prépare à la fois à la poursuite d'études et à l'insertion professionnelle (Ministère de l'Enseignement supérieur) — mais avec une licence générale de maths, la plupart des débouchés métiers passent plutôt par un master.
>
> ## Les écoles d'ingénieurs
> Beaucoup d'étudiants y pensent après une licence, mais je n'ai pas d'information vérifiée dans ma base sur les modalités d'entrée à ce niveau : renseigne-toi directement sur les sites des écoles ou du ministère de l'Enseignement supérieur.
>
> Deux questions pour t'aider à préciser :
> 1. Qu'est-ce qui t'attire le plus (data et IA, finance et statistiques, enseignement, recherche) ?
> 2. Dans quelle ville ou région voudrais-tu étudier ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « La licence | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/la-licence-46163 (relevé le 2026-09-27)
> - Ministère de l'Éducation nationale : « La réforme de la formation initiale des professeurs | Ministère de l'Education nationale », https://www.education.gouv.fr/la-reforme-de-la-formation-initiale-des-professeurs-462747 (relevé le 2026-09-27)

### Ce que la base contient

| ensemble (cadrage écrit avant le passage) | formations | par type | chiffres d'après (base) | liens releve_de |
|---|---|---|---|---|
| licence, mention Mathématiques | 116 | licence 116 | **partiel** 2/116 | exact_code 1 (1 fiches), valide 1 (1 fiches) |
| masters de domaine principal Maths (suites possibles présentes dans la base) | 180 | master 180 | **non** 0/180 | aucun |

- licence, mention Mathématiques : taux d'emploi salarié en France (InserSup) 6 mois (portée diplome_etablissement) : 2 fiches; taux d'emploi salarié en France (InserSup) 12 mois (portée diplome_etablissement) : 2 fiches; taux d'emploi salarié en France (InserSup) 18 mois (portée diplome_etablissement) : 2 fiches; taux d'emploi stable 12 mois (portée diplome_etablissement) : 2 fiches. Admission : taux_acces 313 dispo / 35 non.
  Insertion non disponible : InserSup ne diffuse aucun taux pour ce diplôme dans cet établissement (2 sortants, effectif trop faible) (16); InserSup ne diffuse aucun taux pour ce diplôme dans cet établissement (1 sortant, effectif trop faible) (13); établissement de la formation non identifié dans la cartographie Parcoursup (11)
- masters de domaine principal Maths (suites possibles présentes dans la base) : aucun chiffre d'après exposé. Admission : taux_acces 165 dispo / 15 non.
  Insertion non disponible : insertion des masters non collectée (l'étape B-1 couvre le post-bac) (180)

## Q4

### Réponse de la prod

**Message 1** : « BUT info ou licence info, et derrière ça mène à quoi ? »

- Latence : 9.13 s côté client, 9.6 s côté serveur ; coût 0.034803 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : rien
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 3 pages de procédure, ouvrir=False

Appels d'outils (2) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |
| 2 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les diplômes et concours | 2 | 2 extraits trouvés dans les pages officielles |

Formations désignées (0) :

- aucune

Sources (3) :

- procédure : Ministère de l'Enseignement supérieur ; LP-BUT | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/lp-86602
- procédure : MonMaster ; Qui peut candidater sur Mon Master ? — La plateforme nationale des masters https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/
- procédure : MonMaster ; La plateforme Mon Master — La plateforme nationale des masters https://information.monmaster.gouv.fr/la-plateforme-mon-master/

Réponse complète :

> Bonne question — ce sont les deux grandes voies vers l'informatique après le bac, et elles ne mènent pas tout à fait aux mêmes portes.
>
> **Ce que c'est**
>
> - **BUT informatique** : 3 ans en IUT. C'est un diplôme de licence professionnelle à 180 ECTS, qui confère le grade de licence ; le DUT est délivré en cours de route comme diplôme intermédiaire à 120 crédits (Ministère de l'Enseignement supérieur). La formation repose sur l'approche par compétences : des mises en situation professionnelle en mode projet et des semaines de stage en plus des cours (Ministère de l'Enseignement supérieur). Elle couvre des parcours comme la réalisation d'applications, le déploiement d'applications sécurisées, l'administration et l'exploitation des données, ou l'intégration d'applications et le management du système d'information (Ministère de l'Enseignement supérieur).
> - **Licence informatique** : 3 ans à l'université. Plus théorique (algorithmique, maths, systèmes…), moins encadrée, et pensée comme la première marche d'un cursus long.
>
> **Ce que ça mène**
>
> - **Après un BUT** : tu peux t'insérer directement sur le marché du travail (développeur, administrateur réseaux/systèmes, etc.), c'est sa vocation première. Mais la poursuite d'études est ouverte : le BUT confère le grade de licence, donc tu peux candidater en master sur MonMaster (MonMaster). Une nuance à connaître : le dispositif de « droit à la poursuite d'études » (saisine du recteur si toutes tes candidatures en master échouent) est réservé aux titulaires du diplôme national de licence — pas au BUT ni à la licence professionnelle (MonMaster).
> - **Après une licence** : la voie naturelle est le master (2 ans), accessible via MonMaster, ouvert aux titulaires ou étudiants en cours d'obtention d'un bac+3 (MonMaster). Une licence seule, sans master, reste possible mais mène moins directement à l'emploi en informatique.
>
> **En résumé** : BUT = pratique, encadré, stages, débouché direct possible avec la porte master en plus. Licence = théorique, autonomie, conçue pour continuer en master. Les deux se rejoignent d'ailleurs : un BUT peut postuler en master comme un licencié.
>
> Pour t'aider à choisir et te sortir des vraies formations avec leurs chiffres (taux d'accès, places), deux questions :
>
> 1. Tu es en terminale générale, et avec quelles spécialités (par exemple maths + NSI) ?
> 2. Tu veux étudier dans quelle ville ou quelle région ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « LP-BUT | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/lp-86602 (relevé le 2026-09-27)
> - MonMaster : « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/ (relevé le 2026-09-27)
> - MonMaster : « La plateforme Mon Master — La plateforme nationale des masters », https://information.monmaster.gouv.fr/la-plateforme-mon-master/ (relevé le 2026-09-27)

### Ce que la base contient

| ensemble (cadrage écrit avant le passage) | formations | par type | chiffres d'après (base) | liens releve_de |
|---|---|---|---|---|
| BUT Informatique | 50 | but 50 | **partiel** 19/50 | exact_code 19 (19 fiches) |
| licence, mention Informatique | 65 | licence 65 | **partiel** 15/65 | exact_code 15 (15 fiches), rejete 3 (3 fiches) |

- BUT Informatique : taux d'emploi salarié en France (InserSup) 6 mois (portée diplome_etablissement) : 19 fiches; taux d'emploi salarié en France (InserSup) 12 mois (portée diplome_etablissement) : 19 fiches; taux d'emploi salarié en France (InserSup) 18 mois (portée diplome_etablissement) : 19 fiches; taux d'emploi stable 12 mois (portée diplome_etablissement) : 19 fiches. Admission : taux_acces 146 dispo / 1 non, repartition_admis_bac_general 49 dispo / 0 non.
  Insertion non disponible : InserSup ne publie pas ce diplôme pour cet établissement (effectif trop faible ou diplôme absent du dispositif) (4); InserSup ne diffuse aucun taux pour ce diplôme dans cet établissement (14 sortants, effectif trop faible) (4); InserSup ne diffuse aucun taux pour ce diplôme dans cet établissement (12 sortants, effectif trop faible) (4)
- licence, mention Informatique : taux d'emploi salarié en France (InserSup) 6 mois (portée diplome_etablissement) : 15 fiches; taux d'emploi salarié en France (InserSup) 12 mois (portée diplome_etablissement) : 15 fiches; taux d'emploi salarié en France (InserSup) 18 mois (portée diplome_etablissement) : 15 fiches; taux d'emploi stable 12 mois (portée diplome_etablissement) : 15 fiches. Admission : taux_acces 181 dispo / 14 non, repartition_admis_bac_general 65 dispo / 0 non.
  Insertion non disponible : établissement de la formation non identifié dans la cartographie Parcoursup (8); InserSup ne diffuse aucun taux pour ce diplôme dans cet établissement (8 sortants, effectif trop faible) (7); pas de chiffre officiel publié pour ce double diplôme (3)

## Q5

### Réponse de la prod

**Message 1** : « Je suis à Lyon, je veux faire médecine : PASS ou LAS ? »

- Latence : 20.45 s côté client, 21.4 s côté serveur ; coût 0.0562 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : code_insee, commune, interets
- Vérification (trame done) : 12 chiffres vérifiés, 10 fiches, 2 pages de procédure, ouvrir=False

Appels d'outils (6) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |
| 2 | `chercher_connaissance` | je cherche dans les procédures officielles : les études de santé | 4 | 4 extraits trouvés dans les pages officielles |
| 3 | `chercher_formations` | je cherche les formations PASS à Lyon | 0 | aucune formation ne passe ces filtres |
| 4 | `chercher_formations` | je cherche les formations LAS à Lyon | 2 | 2 formations trouvées |
| 5 | `chercher_formations` | je cherche les formations PASS dans le département 69 | 10 | 10 formations trouvées |
| 6 | `chercher_formations` | je cherche les formations LAS dans le département 69 | 7 | 7 formations trouvées |

Formations désignées (9) :

- `psup:28322` Licence - Parcours d'Accès Spécifique Santé (PASS) ; Université Claude Bernard Lyon 1 (Villeurbanne) ; PASS (parcours d'accès spécifique santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:28177` Licence - Parcours d'Accès Spécifique Santé (PASS) ; Université Claude Bernard Lyon 1 (Villeurbanne) ; PASS (parcours d'accès spécifique santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:27057` Licence - Portail Biosciences et Géosciences ; Université Claude Bernard Lyon 1 (Villeurbanne) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:32196` Licence - Portail Sciences pour la santé ; Université Claude Bernard Lyon 1 (Villeurbanne) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:27055` Licence - Portail portail Mathématiques / Informatique ; Université Claude Bernard Lyon 1 (Villeurbanne) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:27059` Licence - Portail Physique / Chimie / Sciences de l'Ingénieur ; Université Claude Bernard Lyon 1 (Villeurbanne) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:35991` Licence - Portail Sciences et Techniques des Activités Physiques et Sportives - Licence STAPS - portail unique ; Université Claude Bernard Lyon 1 (Villeurbanne) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:27793` Licence - Portail Sciences de la vie - Majeure Biologie Mineure Humanités ; Institut Catholique de Lyon (Lyon) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:28564` Licence - Portail Droit - Droit. ; Université Jean Moulin Lyon 3 (Lyon) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés

Sources (9) :

- fiche `psup:28322` Licence - Parcours d'Accès Spécifique Santé (PASS) : page_publique_parcoursup, parcoursup_2025
- fiche `psup:28177` Licence - Parcours d'Accès Spécifique Santé (PASS) : page_publique_parcoursup, parcoursup_2025
- fiche `psup:32196` Licence - Portail Sciences pour la santé : parcoursup_2025, page_publique_parcoursup
- fiche `psup:27057` Licence - Portail Biosciences et Géosciences : page_publique_parcoursup, parcoursup_2025
- fiche `psup:27793` Licence - Portail Sciences de la vie - Majeure Biologie Mineure Humanités : page_publique_parcoursup, parcoursup_2025
- fiche `psup:28564` Licence - Portail Droit - Droit. : page_publique_parcoursup, parcoursup_2025
- fiche `psup:35902` Licence - Parcours d'Accès Spécifique Santé (PASS) : page_publique_parcoursup
- procédure : Ministère de l'Enseignement supérieur ; Le parcours d'accès spécifique santé (PASS) et la licence "accès santé" (LAS) | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/le-parcours-d-acces-specifique-sante-pass-et-la-licence-acces-sante-las-50951
- procédure : Service-public.fr ; PASS/LAS -Réforme des études de santé : ce qui changera à partir de la rentrée 2027 | Service Public https://www.service-public.gouv.fr/particuliers/actualites/A18890

Réponse complète :

> Les deux voies mènent aux formations de santé dites MPOM (médecine, maïeutique, odontologie, pharmacie), mais elles fonctionnent très différemment.
>
> **Le PASS : une année santé, sans filet**
> - C'est une première année entièrement tournée vers la santé. Après validation d'au moins 60 crédits ECTS, tu peux te présenter à la sélection pour les formations MPOM (Ministère de l'Enseignement supérieur).
> - Point crucial : on ne peut pas redoubler son année de PASS. Si tu ne valides pas les 60 ECTS, tu peux toutefois te réorienter vers un autre parcours de licence (Ministère de l'Enseignement supérieur).
> - Si tu valides mais que tu n'es pas pris, tu peux poursuivre en 2e année de LAS pour tenter une seconde fois ta chance, ou en 2e année de licence si tu abandonnes l'idée santé (Ministère de l'Enseignement supérieur).
>
> **La LAS : une vraie licence + une option santé**
> - C'est une licence à part entière (biologie, droit, maths…) avec une option santé de 10 ECTS. Avec tes 60 ECTS de 1re année, tu peux candidater aux épreuves de sélection MPOM (Ministère de l'Enseignement supérieur).
> - Tu peux aussi ne valider que la moitié de tes ECTS santé et ne tenter ta première chance qu'en 2e année, ou ne pas candidater tout de suite et le faire en 2e ou 3e année (Ministère de l'Enseignement supérieur).
>
> **⚠️ La réforme à connaître avant de choisir**
> À partir de la rentrée 2027, le système PASS/LAS sera remplacé par un cursus unique : une même première année pour toutes les filières santé (médecine, maïeutique, odontologie, pharmacie, kinésithérapie), organisée en 3 blocs (santé, disciplinaire, transversal). C'est une mesure annoncée, pas encore en vigueur (Service-public.fr). Concrètement : rentrée 2026 → PASS/LAS ; rentrée 2027 → voie unique.
>
> **Ce qui existe autour de chez toi (session 2025)**
> - **PASS** : dans ma base, tous les PASS du Rhône sont à l'Université Claude Bernard Lyon 1 (Villeurbanne), avec 10 parcours au total. Les plus gros : (710 places, taux d'accès 29 %) et (325 places, taux d'accès 21 %).
> - **LAS** : à Lyon 1, plusieurs portails — Biosciences (150 places, taux d'accès 40 %), Sciences pour la santé (70 places, 21 %), Maths/Info, Physique/Chimie, STAPS — plus la licence Sciences de la vie de l'Institut Catholique de Lyon (80 places, taux d'accès 58 %) et le portail Droit de Lyon 3 (60 places, 33 %).
>
> Attention : le taux d'accès est la part des candidats qui ont reçu une proposition, jusqu'au rang du dernier appelé — ce n'est pas ta probabilité d'être admis.
>
> **En résumé**
> - PASS si tu es certain·e de la médecine et prêt·e à une année intense, sans redoublement possible.
> - LAS si tu veux une discipline de secours solide (droit, bio…) ou espacer tes tentatives sur plusieurs années.
>
> Deux questions pour affiner : en quelle rentrée entrerais-tu dans le supérieur (2026 ou 2027) ? Et as-tu une discipline de secours qui t'attire, au cas où (droit, biologie, maths…) ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Le parcours d'accès spécifique santé (PASS) et la licence "accès santé" (LAS) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/le-parcours-d-acces-specifique-sante-pass-et-la-licence-acces-sante-las-50951 (relevé le 2026-09-27)
> - Service-public.fr : « PASS/LAS -Réforme des études de santé : ce qui changera à partir de la rentrée 2027 | Service Public », https://www.service-public.gouv.fr/particuliers/actualites/A18890 (relevé le 2026-09-27)

### Ce que la base contient

| ensemble (cadrage écrit avant le passage) | formations | par type | chiffres d'après (base) | liens releve_de |
|---|---|---|---|---|
| PASS de l'académie de Lyon | 21 | pass 21 | **oui** 21/21 | exact_code 55 (21 fiches) |
| LAS de l'académie de Lyon | 20 | las 20 | **oui** 20/20 | exact_code 45 (20 fiches) |
| PASS et LAS à Lyon même (commune) | 2 | las 2 | **oui** 2/2 | exact_code 4 (2 fiches) |

- PASS de l'académie de Lyon : passage en santé en 1 an (national) (portée filiere) : 21 fiches; passage en santé en 1 ou 2 ans (national) (portée filiere) : 21 fiches. Admission : places 56 dispo / 7 non, taux_acces 56 dispo / 7 non.
  Insertion non disponible : l'insertion professionnelle n'est pas mesurée pour une première année d'accès aux études de santé (21)
- LAS de l'académie de Lyon : passage en santé en 1 an (national) (portée filiere) : 20 fiches; passage en santé en 1 ou 2 ans (national) (portée filiere) : 20 fiches. Admission : places 59 dispo / 1 non, taux_acces 59 dispo / 1 non.
  Insertion non disponible : l'insertion d'une LAS n'est pas mesurée en tant que telle : elle ouvre l'accès aux études de santé, et InserSup ne distingue pas la licence suivie avec l'option santé (20)
- PASS et LAS à Lyon même (commune) : passage en santé en 1 an (national) (portée filiere) : 2 fiches; passage en santé en 1 ou 2 ans (national) (portée filiere) : 2 fiches. Admission : places 6 dispo / 0 non, taux_acces 6 dispo / 0 non.
  Insertion non disponible : l'insertion d'une LAS n'est pas mesurée en tant que telle : elle ouvre l'accès aux études de santé, et InserSup ne distingue pas la licence suivie avec l'option santé (2)

## Q6

### Réponse de la prod

**Message 1** : « Si je rate PASS, qu'est-ce que je peux faire ? »

- Latence : 7.16 s côté client, 7.5 s côté serveur ; coût 0.030483 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : rien
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 3 pages de procédure, ouvrir=False

Appels d'outils (2) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_connaissance` | je cherche dans les procédures officielles : les études de santé | 4 | 4 extraits trouvés dans les pages officielles |
| 2 | `chercher_connaissance` | je cherche dans les procédures officielles : la réorientation | 1 | 1 extrait trouvé dans les pages officielles |

Formations désignées (0) :

- aucune

Sources (3) :

- procédure : Ministère de l'Enseignement supérieur ; Le parcours d'accès spécifique santé (PASS) et la licence "accès santé" (LAS) | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/le-parcours-d-acces-specifique-sante-pass-et-la-licence-acces-sante-las-50951
- procédure : Service-public.fr ; Un étudiant peut-il se réorienter pendant la première année d'université ? | Service Public https://www.service-public.gouv.fr/particuliers/vosdroits/F31063
- procédure : Service-public.fr ; PASS/LAS -Réforme des études de santé : ce qui changera à partir de la rentrée 2027 | Service Public https://www.service-public.gouv.fr/particuliers/actualites/A18890

Réponse complète :

> Bonne question, et il faut d'abord distinguer deux cas, car « rater le PASS » peut vouloir dire deux choses.
>
> **Cas 1 : tu ne valides pas les 60 crédits ECTS du PASS**
>
> - Tu ne peux pas redoubler ton année de PASS (Ministère de l'Enseignement supérieur).
> - Mais tu peux te réorienter vers un autre parcours de formation conduisant à un diplôme national de licence (Ministère de l'Enseignement supérieur).
> - Concrètement, deux portes existent : en général, l'université permet de se réorienter en fin de 1er semestre de 1re année de licence, en s'adressant au secrétariat de l'université avant la fin du mois de décembre pour connaître la procédure ; et si tu veux te réorienter plus tard dans l'année, tu peux passer par la procédure Parcoursup pour reprendre une nouvelle formation à la rentrée suivante (Service-public.fr). Certaines universités proposent aussi des ateliers d'aide à la réorientation (Service-public.fr).
>
> **Cas 2 : tu valides le PASS, mais tu n'obtiens pas de place en médecine, maïeutique, odontologie, pharmacie ou kiné (MMOPK)**
>
> - Avec tes 60 crédits ECTS, tu peux poursuivre en deuxième année de LAS pour tenter une seconde fois l'accès aux formations MMOPK (Ministère de l'Enseignement supérieur).
> - Ou, si tu ne vises plus ces formations, poursuivre en deuxième année de licence (Ministère de l'Enseignement supérieur).
>
> **À garder en tête : la réforme annoncée**
>
> Une réforme annoncée prévoit la fin du PASS et du LAS à partir de la rentrée 2027, remplacés par une voie unique : une même première année harmonisée au niveau national, divisée en 3 blocs (santé, disciplinaire, transversal) (Service-public.fr). Elle prévoit aussi des passerelles élargies pour les titulaires d'une licence complète et un renforcement des passerelles paramédicales (Service-public.fr). C'est une mesure annoncée, pas encore en vigueur : si tu entres en PASS avant, les règles ci-dessus s'appliquent pour toi.
>
> Tu es en PASS cette année, ou tu prépares tes vœux Parcoursup ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Le parcours d'accès spécifique santé (PASS) et la licence "accès santé" (LAS) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/le-parcours-d-acces-specifique-sante-pass-et-la-licence-acces-sante-las-50951 (relevé le 2026-09-27)
> - Service-public.fr : « Un étudiant peut-il se réorienter pendant la première année d'université ? | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F31063 (relevé le 2026-09-27)
> - Service-public.fr : « PASS/LAS -Réforme des études de santé : ce qui changera à partir de la rentrée 2027 | Service Public », https://www.service-public.gouv.fr/particuliers/actualites/A18890 (relevé le 2026-09-27)

### Ce que la base contient

| ensemble (cadrage écrit avant le passage) | formations | par type | chiffres d'après (base) | liens releve_de |
|---|---|---|---|---|
| PASS (toute la France) | 287 | pass 287 | **oui** 287/287 | exact_code 690 (287 fiches) |
| LAS (seconde voie vers la santé, toute la France) | 513 | las 513 | **oui** 513/513 | exact_code 1 126 (513 fiches) |

- PASS (toute la France) : passage en santé en 1 an (national) (portée filiere) : 287 fiches; passage en santé en 1 ou 2 ans (national) (portée filiere) : 287 fiches. Admission : places 815 dispo / 46 non.
  Insertion non disponible : l'insertion professionnelle n'est pas mesurée pour une première année d'accès aux études de santé (287)
- LAS (seconde voie vers la santé, toute la France) : passage en santé en 1 an (national) (portée filiere) : 513 fiches; passage en santé en 1 ou 2 ans (national) (portée filiere) : 513 fiches. Admission : places 1464 dispo / 75 non.
  Insertion non disponible : l'insertion d'une LAS n'est pas mesurée en tant que telle : elle ouvre l'accès aux études de santé, et InserSup ne distingue pas la licence suivie avec l'option santé (513)

## Q7

### Réponse de la prod

**Message 1** : « Infirmier : comment on y entre, et après ? »

- Latence : 11.21 s côté client, 11.7 s côté serveur ; coût 0.053005 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : rien
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 2 pages de procédure, ouvrir=False

Appels d'outils (4) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_connaissance` | je cherche dans les procédures officielles : les études de santé | 4 | 4 extraits trouvés dans les pages officielles |
| 2 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les études de santé | 4 | 4 extraits trouvés dans les pages officielles |
| 3 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les études de santé | 4 | 4 extraits trouvés dans les pages officielles |
| 4 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les études de santé | 4 | 4 extraits trouvés dans les pages officielles |

Formations désignées (0) :

- aucune

Sources (2) :

- procédure : Légifrance ; Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance https://www.legifrance.gouv.fr/loda/id/JORFTEXT000053568913
- procédure : Parcoursup ; Comment les formations examinent les candidatures ? | Parcoursup https://www.parcoursup.gouv.fr/candidater-sur-parcoursup/comment-les-formations-examinent-les-candidatures-1357

Réponse complète :

> Voici l'essentiel, sourcé des textes officiels.
>
> ## Comment on y entre
>
> **Les conditions d'entrée** : être titulaire du baccalauréat (ou d'une équivalence/dispense) et avoir au moins 17 ans au 31 décembre de l'année d'entrée en formation. La formation se fait par la voie de la formation initiale (dont l'apprentissage) ou de la formation professionnelle continue (Légifrance).
>
> **La sélection** : les IFSI sont des formations sélectives sur Parcoursup. Une commission examine et classe les candidatures à partir de critères définis à l'avance et affichés aux candidats ; certaines formations organisent en plus (ou à la place) des épreuves écrites et/ou orales, dont les modalités sont indiquées dans la fiche formation. Des candidatures peuvent être refusées sans être classées, et les places sont ensuite proposées en suivant l'ordre d'appel (Parcoursup). Dans un IFSI, c'est la commission d'admission de l'institut qui joue ce rôle : elle définit les critères d'examen des candidatures et publie un rapport des critères utilisés l'année précédente (Légifrance).
>
> ## La formation
>
> C'est un diplôme d'État de 3 ans, préparé en IFSI, en lien avec l'université. Il s'acquiert par la validation de cinq domaines de compétences, il est délivré par les universités accréditées, et il est enregistré au niveau 6 du cadre national des certifications professionnelles — il confère le grade de licence (Légifrance).
>
> À savoir : un nouvel arrêté du 20 février 2026 s'applique aux étudiants entrant en formation à compter de septembre 2026 ; ceux qui ont commencé avant restent sous l'ancien cadre (Légifrance).
>
> ## Des passerelles existent aussi en cours de route
>
> - Les étudiants d'une autre formation d'auxiliaire médical (niveau 6) peuvent entrer en 1re ou 2e année, après avis de la commission d'admission (Légifrance).
> - Les étudiants de 1re année de PASS ou de LAS peuvent accéder au 2e semestre de la 1re année (Légifrance).
> - Ceux qui ont validé la 1re année de PASS/LAS sans poursuivre en médecine, maïeutique, pharmacie ou odontologie peuvent entrer en 2e année avec un parcours spécifique (Légifrance) ; idem pour ceux qui ont validé la 2e ou 3e année du premier cycle de ces filières.
>
> ## Après le diplôme
>
> Le DE infirmier étant un diplôme de niveau licence, il permet de poursuivre vers un master (Légifrance). Pour les spécialisations après le DE (infirmier anesthésiste, puériculture, infirmier de pratique avancée, cadre de santé…), je n'ai pas d'information vérifiée dans mes sources : renseigne-toi auprès de l'Onisep ou du site du ministère de la Santé.
>
> Si tu veux, je peux te chercher les IFSI près de chez toi avec leurs chiffres (places, taux d'accès). Tu es en quelle classe, et dans quelle ville ?
>
> Sources :
> - Légifrance : « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », https://www.legifrance.gouv.fr/loda/id/JORFTEXT000053568913 (relevé le 2026-09-27)
> - Parcoursup : « Comment les formations examinent les candidatures ? | Parcoursup », https://www.parcoursup.gouv.fr/candidater-sur-parcoursup/comment-les-formations-examinent-les-candidatures-1357 (relevé le 2026-09-27)

### Ce que la base contient

| ensemble (cadrage écrit avant le passage) | formations | par type | chiffres d'après (base) | liens releve_de |
|---|---|---|---|---|
| IFSI | 344 | ifsi 344 | **non** 0/344 | aucun |

- IFSI : aucun chiffre d'après exposé. Admission : places 1025 dispo / 7 non, taux_acces 1025 dispo / 7 non, candidats_ont_postule 336 dispo / 8 non.
  Insertion non disponible : aucune source nationale récente ne publie l'insertion par institut pour les formations paramédicales (344)

## Q8

### Réponse de la prod

**Message 1** : « Quel master info a la meilleure insertion près de Bordeaux ? »

- Latence : 17.54 s côté client, 18.4 s côté serveur ; coût 0.093385 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : formations_citees
- Vérification (trame done) : 13 chiffres vérifiés, 4 fiches, 0 pages de procédure, ouvrir=False

Appels d'outils (6) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_masters` | je cherche les masters informatique | None ERREUR filtre_invalide | recherche refusée, je la reformule |
| 2 | `lister_valeurs` | je regarde les secteurs de master | 22 |  |
| 3 | `chercher_masters` | je cherche les masters | 0 | aucune formation ne passe ces filtres |
| 4 | `chercher_masters` | je cherche les masters informatique | 4 | 4 formations trouvées |
| 5 | `lire_fiche` | je lis 4 fiches | 4 | 4 fiches lues |
| 6 | `lire_fiche` | je lis encore 4 fiches | 4 | 4 fiches lues |

Formations désignées (4) :

- `mm:1601877WG3VE` METHODES INFORMATIQUES APPLIQUEES A LA GESTION DES ENTREPRISES-MIAGE - Sciences du numérique et management ; Université de Bordeaux (Talence) ; Master ; domaines : Informatique ; 3 chiffres affichés
- `mm:1603218DIU47` INFORMATIQUE - Informatique ; Université de Bordeaux (Talence) ; Master ; domaines : Informatique ; 3 chiffres affichés
- `mm:1603218DH2WG` INFORMATIQUE - Cryptologie et sécurité informatique ; Université de Bordeaux (Talence) ; Master ; domaines : Informatique ; 3 chiffres affichés
- `mm:1602849CF8Z5` MATHEMATIQUES ET APPLICATIONS - Cryptologie et sécurité informatique ; Université de Bordeaux (Talence) ; Master ; domaines : Maths ; 3 chiffres affichés

Sources (4) :

- fiche `mm:1601877WG3VE` METHODES INFORMATIQUES APPLIQUEES A LA GESTION DES ENTREPRISES-MIAGE - Sciences du numérique et management : page_publique_monmaster, monmaster_2025
- fiche `mm:1603218DIU47` INFORMATIQUE - Informatique : page_publique_monmaster, monmaster_2025
- fiche `mm:1602849CF8Z5` MATHEMATIQUES ET APPLICATIONS - Cryptologie et sécurité informatique : monmaster_2025, page_publique_monmaster
- fiche `mm:1603218DH2WG` INFORMATIQUE - Cryptologie et sécurité informatique : monmaster_2025, page_publique_monmaster

Réponse complète :

> Je ne peux pas te donner ce classement : pour les masters, l'insertion professionnelle n'est pas publiée dans ma base (elle indique que l'insertion des masters n'y est pas collectée). Ce n'est pas un taux à zéro, c'est une donnée absente — je ne peux donc pas te dire lequel insère le mieux, et je ne veux pas l'inventer.
>
> Voici ce que j'ai trouvé d'utile : 4 masters avec « informatique » dans l'intitulé, à moins de 100 km de Bordeaux, tous à l'Université de Bordeaux (Talence, 6,3 km) :
>
> - **MIAGE – Sciences du numérique et management** : 51 admis (session 2025) ; taux d'accès 25 % — part des candidats qui ont reçu une proposition, campagne précédente — pour 830 candidatures ; 11,8 % des admis venaient de BUT, 78,4 % d'une licence générale.
> - **Informatique – Informatique** : 109 admis (session 2025) ; taux d'accès 27 % (campagne précédente) pour 1 655 candidatures ; 89,9 % des admis venaient d'une licence générale, 0 % de BUT.
> - **Informatique – Cryptologie et sécurité informatique** : 13 admis (session 2025) ; taux d'accès 13 % (campagne précédente) ; 92,3 % des admis venaient d'une licence générale.
> - **Mathématiques et applications – Cryptologie et sécurité informatique** : 9 admis (session 2025) ; taux d'accès 34 % (campagne précédente).
>
> Aucune des 4 n'existe en alternance (session 2025).
>
> Deux mises en garde :
> - Ma recherche portait sur le mot « informatique » dans l'intitulé : des masters proches (IA, données, réseaux…) peuvent exister sous d'autres noms autour de Bordeaux, je ne les ai pas tous balayés.
> - Pour l'insertion, la source officielle à consulter, ce sont les fiches publiques MonMaster et les enquêtes d'insertion de l'Université de Bordeaux.
>
> Tu viens d'une licence info ou d'un BUT info ? (ça change les repères : le MIAGE est le seul des 4 à avoir recruté des BUT en 2025)

### Ce que la base contient

| ensemble (cadrage écrit avant le passage) | formations | par type | chiffres d'après (base) | liens releve_de |
|---|---|---|---|---|
| masters de domaine principal Informatique, académie de Bordeaux | 6 | master 6 | **non** 0/6 | aucun |

- masters de domaine principal Informatique, académie de Bordeaux : aucun chiffre d'après exposé. Admission : taux_acces 5 dispo / 1 non, capacite_accueil 6 dispo / 6 non.
  Insertion non disponible : insertion des masters non collectée (l'étape B-1 couvre le post-bac) (6)

## Q9

### Réponse de la prod

**Message 1** : « Je suis en bac pro, je peux faire un BTS informatique puis continuer ? »

- Latence : 7.75 s côté client, 8.1 s côté serveur ; coût 0.032332 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : statut, voie_bac
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 1 pages de procédure, ouvrir=False

Appels d'outils (3) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |
| 2 | `chercher_connaissance` | je cherche dans les procédures officielles : l'admission | 4 | 4 extraits trouvés dans les pages officielles |
| 3 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |

Formations désignées (0) :

- aucune

Sources (1) :

- procédure : Ministère de l'Enseignement supérieur ; Brevet de technicien supérieur (BTS) | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/brevet-de-technicien-superieur-bts-45915

Réponse complète :

> Oui, tout à fait ! Voici comment ça marche :
>
> **Le BTS après un bac pro : c'est possible**
> L'accès à un BTS est conditionné à l'obtention du baccalauréat — professionnel, technologique ou général — donc ton bac pro te qualifie (Ministère de l'Enseignement supérieur). La formation dure en principe deux ans, avec un ou plusieurs stages en entreprise, par voie scolaire ou par apprentissage (Ministère de l'Enseignement supérieur). En informatique, le BTS le plus courant est le BTS SIO (Services informatiques aux organisations).
>
> **Et oui, tu peux continuer après le BTS**
> Le BTS s'inscrit dans le système Licence-Master-Doctorat et son obtention te donne 120 crédits européens, ce qui facilite les passerelles (Ministère de l'Enseignement supérieur). Après un BTS, tu peux notamment :
> - rejoindre une licence professionnelle ou une formation de type LP-BUT dans un domaine compatible avec ton diplôme ;
> - intégrer une classe préparatoire scientifique aux grandes écoles (ATS) ;
> - être admis dans certaines écoles d'ingénieurs, après un concours spécial, un entretien et/ou un examen du dossier (Ministère de l'Enseignement supérieur).
>
> Autrement dit : BTS (2 ans) → licence pro ou école d'ingénieurs, c'est un parcours classique et encouragé.
>
> Pour te trouver des BTS informatique concrets près de chez toi, il me manque deux choses :
> 1. Quelle est ta spécialité de bac pro (par exemple CIEL, SNEC...) ?
> 2. Dans quelle ville ou région veux-tu étudier ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Brevet de technicien supérieur (BTS) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/brevet-de-technicien-superieur-bts-45915 (relevé le 2026-09-27)

### Ce que la base contient

| ensemble (cadrage écrit avant le passage) | formations | par type | chiffres d'après (base) | liens releve_de |
|---|---|---|---|---|
| BTS de domaine principal Informatique | 416 | bts 416 | **partiel** 140/416 | exact_code 271 (140 fiches) |

- BTS de domaine principal Informatique : taux de poursuite d'études (portée diplome_etablissement) : 140 fiches; taux d'emploi (InserJeunes) 6 mois (portée diplome_etablissement) : 27 fiches; taux d'emploi (InserJeunes) 12 mois (portée diplome_etablissement) : 27 fiches. Admission : repartition_admis_bac_pro 171 dispo / 1 non, taux_acces 513 dispo / 3 non.
  Insertion non disponible : l'insertion des formations en apprentissage n'est pas dans les jeux ouverts utilisés (InserJeunes lycée ne couvre que la voie scolaire) (244); InserJeunes ne diffuse aucun taux pour ce BTS dans ce lycée (effectif trop faible) (17); InserJeunes ne publie pas ce BTS pour ce lycée (effectif trop faible ou lycée hors dispositif) (15)

## Q10

### Réponse de la prod

**Message 1** : « Je suis en terminale spé maths et physique, j'aime coder et je ne veux pas faire des études trop longues. »

- Latence : 4.71 s côté client, 4.9 s côté serveur ; coût 0.025508 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets, niveau_actuel, specialites, statut, voie_bac
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 0 pages de procédure, ouvrir=False

Appels d'outils (1) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |

Formations désignées (0) :

- aucune

Sources (0) :

- aucune

Réponse complète :

> Bien noté : terminale, maths-physique, tu aimes coder, et tu veux des études courtes. Avec ce profil, trois grandes voies collent bien :
>
> - **BTS** (2 ans, le plus souvent en lycée) : le plus court, très concret, avec des débouchés directs en informatique (développement, réseaux, cybersécurité). Tu peux ensuite travailler, ou poursuivre en licence pro ou école d'ingénieurs si tu changes d'avis.
> - **BUT** (3 ans, en IUT) : le meilleur compromis entre pratique et poursuite d'études. Le BUT Informatique est très demandé, mais ton profil maths-physique y est bien vu.
> - **Licence informatique** (3 ans, à l'université) : plus théorique, moins encadrée, avec un taux d'échec plus élevé en 1re année qu'en BTS/BUT.
>
> Les écoles d'ingénieurs avec prépa intégrée (5 ans) ou la CPGE + école (5 ans au total) sont probablement trop longues pour ce que tu cherches — même si elles restent une option si tu veux un diplôme d'ingénieur.
>
> Deux questions pour te proposer des formations concrètes :
>
> 1. Dans quelle ville ou région veux-tu étudier ?
> 2. L'alternance te tente-t-elle, ou tu préfères la voie classique ?

**Message 2** : « Et ensuite, après ça ? »

- Latence : 15.53 s côté client, 16.3 s côté serveur ; coût 0.069063 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets, niveau_actuel, specialites, statut, voie_bac
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 2 pages de procédure, ouvrir=False

Appels d'outils (4) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 1 | 1 extrait trouvé dans les pages officielles |
| 2 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les diplômes et concours | 3 | 3 extraits trouvés dans les pages officielles |
| 3 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |
| 4 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les diplômes et concours | 2 | 2 extraits trouvés dans les pages officielles |

Formations désignées (0) :

- aucune

Sources (2) :

- procédure : Ministère de l'Enseignement supérieur ; Brevet de technicien supérieur (BTS) | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/brevet-de-technicien-superieur-bts-45915
- procédure : MonMaster ; La plateforme Mon Master — La plateforme nationale des masters https://information.monmaster.gouv.fr/la-plateforme-mon-master/

Réponse complète :

> Bonne question — et c'est justement le point fort de ces voies courtes : elles ne t'enferment pas. Chaque diplôme te laisse le choix entre travailler tout de suite ou continuer.
>
> **Après un BTS (bac+2)**
> Le BTS vise l'insertion professionnelle immédiate, mais tu peux poursuivre : une classe préparatoire ATS (adaptée aux grandes écoles), une licence professionnelle ou un BUT dans un domaine compatible, ou certaines écoles d'ingénieurs via concours spécial, entretien ou dossier (Ministère de l'Enseignement supérieur). Le BTS te donne 120 crédits européens, ce qui facilite les passerelles (Ministère de l'Enseignement supérieur).
>
> **Après un BUT (bac+3)**
> Même logique : tu peux travailler directement, ou continuer vers un master (2 ans, via la plateforme MonMaster) ou une école d'ingénieurs. À savoir : le dispositif qui garantit trois propositions de master aux étudiants sans réponse positive ne concerne que les titulaires d'une licence nationale — les titulaires d'un BUT n'en bénéficient pas (MonMaster). Ça n'empêche pas d'être admis en master, mais il n'y a pas ce filet de sécurité.
>
> **Après une licence info (bac+3)**
> C'est la voie la plus ouverte vers le master : tout titulaire d'une licence nationale qui le souhaite doit se voir proposer une poursuite d'études en master (MonMaster).
>
> En résumé : BTS → tu peux t'arrêter à bac+2 et travailler, ou monter jusqu'à bac+5 si tu changes d'avis. BUT → bac+3, avec les mêmes portes ouvertes. Aucune de ces voies ne te condamne à des études longues, mais aucune ne te ferme la porte si tu veux aller plus loin.
>
> Pour te proposer des formations concrètes, il me manque encore ta ville ou ta région — tu veux étudier où ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Brevet de technicien supérieur (BTS) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/brevet-de-technicien-superieur-bts-45915 (relevé le 2026-09-27)
> - MonMaster : « La plateforme Mon Master — La plateforme nationale des masters », https://information.monmaster.gouv.fr/la-plateforme-mon-master/ (relevé le 2026-09-27)

**Message 3** : « Ça mène à quels métiers ? »

- Latence : 6.3 s côté client, 6.6 s côté serveur ; coût 0.019038 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets, niveau_actuel, specialites, statut, voie_bac
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 0 pages de procédure, ouvrir=False

Appels d'outils (0) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

Aucun appel d'outil.

Formations désignées (0) :

- aucune

Sources (0) :

- aucune

Réponse complète :

> Sans surprise, c'est surtout l'informatique — mais le niveau du diplôme change le type de poste. Voici le panorama, de bac+2 à bac+5 :
>
> **Après un BTS (bac+2)**
> Des postes de technicien : technicien support et maintenance, technicien réseaux, développeur junior, webmaster, administrateur systèmes junior. C'est le niveau d'entrée le plus basique dans le secteur : tu travailles vite, mais souvent sous la direction d'un ingénieur ou d'un chef de projet.
>
> **Après un BUT informatique (bac+3)**
> Développeur d'applications ou web/mobile, administrateur systèmes et réseaux, technicien en cybersécurité, testeur qualité, data analyst junior. Le BUT a des parcours spécialisés (développement, administration/réseaux, etc.) qui orientent directement vers ces métiers. En pratique, beaucoup de diplômés travaillent comme développeur.
>
> **Après une licence info (bac+3)**
> Même famille de métiers, mais la licence est surtout conçue pour continuer : la majorité des étudiants visent un master. Ceux qui s'arrêtent à bac+3 partent en général comme développeur junior ou intégrateur.
>
> **Si tu poursuis jusqu'à bac+5 (master ou école d'ingénieurs)**
> Les postes montent en responsabilité et en spécialisation : ingénieur logiciel, architecte technique, expert cybersécurité, data scientist, DevOps, chef de projet informatique.
>
> En résumé : bac+2 → technicien ; bac+3 → développeur / admin ; bac+5 → ingénieur et postes spécialisés. Et dans l'informatique, l'expérience compte énormément : après 2-3 ans de travail, le diplôme pèse moins que ce que tu sais faire.
>
> Si tu me dis dans quelle ville ou région tu veux étudier, je peux te montrer des formations concrètes avec leurs chiffres (places, taux d'accès, insertion après le diplôme). Tu vises où ?

### Ce que la base contient

| ensemble (cadrage écrit avant le passage) | formations | par type | chiffres d'après (base) | liens releve_de |
|---|---|---|---|---|
| BUT Informatique | 50 | but 50 | **partiel** 19/50 | exact_code 19 (19 fiches) |
| BTS de domaine principal Informatique | 416 | bts 416 | **partiel** 140/416 | exact_code 271 (140 fiches) |
| titres professionnels (bac+2, bac+3) | 57 | titre_pro 57 | **non** 0/57 | aucun |

- BUT Informatique : taux d'emploi salarié en France (InserSup) 6 mois (portée diplome_etablissement) : 19 fiches; taux d'emploi salarié en France (InserSup) 12 mois (portée diplome_etablissement) : 19 fiches; taux d'emploi salarié en France (InserSup) 18 mois (portée diplome_etablissement) : 19 fiches; taux d'emploi stable 12 mois (portée diplome_etablissement) : 19 fiches. Admission : taux_acces 146 dispo / 1 non, alternance 49 dispo / 0 non.
  Insertion non disponible : InserSup ne publie pas ce diplôme pour cet établissement (effectif trop faible ou diplôme absent du dispositif) (4); InserSup ne diffuse aucun taux pour ce diplôme dans cet établissement (14 sortants, effectif trop faible) (4); InserSup ne diffuse aucun taux pour ce diplôme dans cet établissement (12 sortants, effectif trop faible) (4)
- BTS de domaine principal Informatique : taux de poursuite d'études (portée diplome_etablissement) : 140 fiches; taux d'emploi (InserJeunes) 6 mois (portée diplome_etablissement) : 27 fiches; taux d'emploi (InserJeunes) 12 mois (portée diplome_etablissement) : 27 fiches. Admission : taux_acces 513 dispo / 3 non, alternance 172 dispo / 0 non.
  Insertion non disponible : l'insertion des formations en apprentissage n'est pas dans les jeux ouverts utilisés (InserJeunes lycée ne couvre que la voie scolaire) (244); InserJeunes ne diffuse aucun taux pour ce BTS dans ce lycée (effectif trop faible) (17); InserJeunes ne publie pas ce BTS pour ce lycée (effectif trop faible ou lycée hors dispositif) (15)
- titres professionnels (bac+2, bac+3) : aucun chiffre d'après exposé. Admission : taux_acces 0 dispo / 0 non, alternance 0 dispo / 0 non.
  Insertion non disponible : l'insertion des formations en apprentissage n'est pas dans les jeux ouverts utilisés (InserJeunes lycée ne couvre que la voie scolaire) (57)
