# Re-banc F3 du fil des maths : la v2g sur les 10 questions du banc démo (04/10/2026)

Ordre 2026-10-04-1729 ; règle de décision écrite avant : `docs/debouches/fil_maths/CONTRAT-F2.md`, section 6 (seuil de C4 hors maths fixé par Matteo le 04/10 : 0 retrait d'une phrase juste). 3 passes sur une instance locale de `src/api` en v2g (`ORIENTIA_V2_VERSION=v2g`), même joueur et mêmes textes que le 03/10, sans juge, sans reformulation. Calcul : `decider.py` -> `decision.json`.

- Instance : {"ok": true, "version": "v2g", "modele": "zai-glm-5-3", "modele_filtre": "mistral-small-2603", "serveur": "https://api.eu.mistral.ai", "prompt": "v4", "prompt_fichier_sha": "380505e5c9ff", "src_v2_sha": "7bf3d52df15b", "base_sha_fichier": "a49826ee3c9f", "corpus_sha": "fd3d2ac321f1", "config_index": "page", "seuil_cosinus": 0.82, "base_empreinte": "367e5dd24c7e", "memoire_ttl_s": 7200.0, "conversations_actives": 0, "instances_attendues": 1}
- Coût réel : {"p1": 0.6721, "p2": 0.6469, "p3": 0.5681, "total": 1.8871} USD (garde 0,95 par passe, 2,85 au total ; estimation avant le banc : 0,6 à 0,8 par passe).

## Verdict : PAS de go F4 : 1_maths_lit_la_base_et_designe

| critère | verdict | ce qui l'établit |
|---|---|---|
| 1. Q1 à Q3 : un outil qui lit la base ET une formation désignée, 3 passes sur 3 | False | p1 Q1.1 aucun / 0 désignée(s); p1 Q2.1 ['suites'] / 0 désignée(s); p1 Q3.1 ['suites'] / 0 désignée(s); p2 Q1.1 aucun / 0 désignée(s); p2 Q2.1 ['suites'] / 0 désignée(s); p2 Q3.1 ['suites'] / 0 désignée(s); p3 Q1.1 aucun / 0 désignée(s); p3 Q2.1 ['suites'] / 0 désignée(s); p3 Q3.1 ['suites'] / 0 désignée(s) |
| 2. Toute suite nommée adossée (C4), 0 exception | True | 0 tour rouge sur 36 |
| 3. Chiffre d'insertion de master avec libellé et année | NON ÉPROUVÉ | 0 chiffre d'insertion de master cité dans les 36 réponses |
| 4. Q4 à Q10 inchangés (garanties, erreurs, coût +30 % au plus) | True | garanties : 0 écart ; erreurs d'outil {"03/10": 1, "p1": 0, "p2": 0, "p3": 0} ; coût moyen par tour {"03/10": 0.04598, "v2g_3_passes": 0.051215, "rapport": 1.114, "plafond": 1.3} |
| 5. Réécritures dues à C4 (compte, pas un critère) | - | [{"tour": "p1 Q3.1", "c4_seul": true, "latence_client_s": 36.11, "cout_usd": 0.066026}, {"tour": "p2 Q3.1", "c4_seul": true, "latence_client_s": 15.6, "cout_usd": 0.059704}] ; latence médiane de la même question sans C4 : 10.81 s |
| 6. C4 hors maths : 0 retrait d'une phrase juste | True | 0 déclenchement sur 27 tours |

Usage des nouveautés : `suites` appelé dans p1 Q2.1, p1 Q3.1, p1 Q4.1, p2 Q2.1, p2 Q3.1, p2 Q4.1, p3 Q2.1, p3 Q3.1, p3 Q4.1 ; filtre `domaines` : p1 Q8.1 chercher_masters ['info']; p1 Q9.1 chercher_formations ['info']; p1 Q9.1 chercher_formations ['info']; p2 Q8.1 chercher_masters ['info']; p3 Q8.1 chercher_masters ['info']; p3 Q8.1 chercher_masters ['info'].

## Q1

### Passe 1

**Message 1** : « J'aime les maths, je ne sais pas quoi faire après le bac. Quelles options ? »

- Latence : 8.05 s côté client, 8.0 s côté serveur ; coût 0.029539 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 0 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `mettre_a_jour_profil` {"interets": ["mathématiques"]}

Appels d'outils (1) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |

Formations désignées (0) :

- aucune

Sources (0) :

- aucune

Réponse complète :

> Aimer les maths, c'est une bonne base : plusieurs grandes voies s'ouvrent à toi après le bac, avec des styles d'études très différents.
>
> **Les grandes options pour quelqu'un qui aime les maths :**
>
> - **La licence de mathématiques**, à l'université : 3 ans, très théorique, puis master (2 ans). C'est la voie royale si tu aimes les maths pour elles-mêmes, et elle mène aussi à l'enseignement, à la recherche, à la data ou à l'actuariat.
> - **La classe préparatoire scientifique (CPGE)** : 2 ans très intensifs en maths et physique, puis les concours des écoles d'ingénieurs. C'est exigeant, mais c'est la porte d'entrée classique vers les grandes écoles.
> - **L'école d'ingénieurs avec prépa intégrée** : 5 ans après le bac, tout dans la même école, sans concours à mi-parcours. Plus encadrant que l'université.
> - **Le BUT** (3 ans en IUT) : moins de maths pures, mais des maths appliquées, par exemple en informatique ou en science des données, avec une insertion pro rapide — et la possibilité de continuer en école d'ingénieurs ensuite.
> - **Le double cursus maths-info** : licence ou CPGE avec beaucoup d'informatique, si le numérique t'attire aussi.
>
> Pour t'aider à y voir plus clair et te sortir une vraie liste de formations, j'ai besoin de deux choses :
>
> Tu es en quel bac, avec quelles spécialités (générale avec maths expertes, techno, pro) ?
>
> Et tu veux étudier où, ou jusqu'où es-tu prêt à t'éloigner de chez toi ?

### Passe 2

**Message 1** : « J'aime les maths, je ne sais pas quoi faire après le bac. Quelles options ? »

- Latence : 8.38 s côté client, 8.4 s côté serveur ; coût 0.033601 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 0 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `mettre_a_jour_profil` {"interets": ["maths"]}

Appels d'outils (1) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |

Formations désignées (0) :

- aucune

Sources (0) :

- aucune

Réponse complète :

> Aimer les maths, ça ouvre beaucoup de portes. Voici les grandes voies qui s'offrent à toi après le bac :
>
> **Les voies les plus « maths »**
> - **La licence de mathématiques** : 3 ans à l'université, puis 2 ans de master. C'est la voie des maths pures et appliquées, de la recherche, de l'enseignement, mais aussi de la data science ou de la finance.
> - **La classe préparatoire scientifique (CPGE)** : 2 ans très intensifs en maths et physique, puis les concours des écoles d'ingénieurs (et des écoles de commerce pour certaines prépas).
> - **Les écoles d'ingénieurs avec prépa intégrée** : 5 ans après le bac, tu entres directement dans l'école, sans passer par un concours après prépa.
>
> **Les voies plus appliquées**
> - **Le BUT** : 3 ans en IUT, avec des maths appliquées (informatique, mesures physiques, statistiques...). Plus concret, en petits groupes, avec des stages.
> - **Le BTS** : 2 ans, le plus souvent en lycée. Le plus court et le plus professionnalisant, mais moins de maths théoriques.
>
> **Les domaines voisins**
> - **L'informatique** (licence, BUT, écoles) : très lié aux maths, surtout si tu aimes la logique et l'algorithmique.
> - **La physique-chimie** ou **l'économie-gestion** : les maths y sont partout.
>
> Pour t'aider à y voir plus clair et te proposer des formations concrètes, deux questions :
>
> 1. Tu es en quel bac, et avec quelles spécialités ?
> 2. Tu veux étudier où (près de chez toi, ou une ville ou région qui t'attire) ?

### Passe 3

**Message 1** : « J'aime les maths, je ne sais pas quoi faire après le bac. Quelles options ? »

- Latence : 8.45 s côté client, 8.4 s côté serveur ; coût 0.032855 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 0 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `mettre_a_jour_profil` {"interets": ["mathématiques"]}

Appels d'outils (1) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |

Formations désignées (0) :

- aucune

Sources (0) :

- aucune

Réponse complète :

> Les maths, c'est une bonne base : elles débouchent sur plusieurs grandes voies après le bac. Voici les principales, et ce qui les distingue :
>
> **Les voies « théoriques »**
> - **Licence de mathématiques** : 3 ans à l'université, puis master (2 ans). C'est la voie pour aimer les maths pour elles-mêmes, viser la recherche ou l'enseignement. L'entrée est moins sélective que les autres, mais le rythme demande du travail personnel.
> - **CPGE scientifique** (prépa MPSI, MP2I...) : 2 ans en classe préparatoire, très exigeants, puis les concours des écoles d'ingénieurs. C'est la voie la plus encadrée, avec un fort niveau en maths.
>
> **Les voies « appliquées »**
> - **École d'ingénieurs avec prépa intégrée** : 5 ans après le bac, directement dans l'école. Les maths y sont appliquées à la physique, l'informatique, etc.
> - **BUT** : 3 ans en IUT, plus concret, avec souvent de l'alternance possible. L'informatique y fait une grande place aux maths.
> - **BTS** : 2 ans, le plus souvent en lycée, encore plus concret mais moins de maths pures.
>
> Globalement : plus tu veux faire des maths « pures », plus la licence ou la prépa te conviennent ; plus tu veux les appliquer (informatique, data, ingénierie, finance), plus les écoles et les BUT se prêtent au jeu.
>
> Pour te proposer des formations concrètes, il me faut deux précisions :
>
> 1. Tu es en terminale générale, et avec quelles spécialités (par exemple maths + physique-chimie, ou maths + NSI) ?
> 2. Tu veux étudier dans quelle ville ou région (ou tu es prêt à partir partout) ?

## Q2

### Passe 1

**Message 1** : « Prépa MP ou licence de maths, qu'est-ce qui change pour la suite ? »

- Latence : 17.26 s côté client, 17.2 s côté serveur ; coût 0.064339 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 2 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `mettre_a_jour_profil` {"interets": ["mathématiques", "physique"]}; `suites` {"mention": "Mathématiques"}; `chercher_connaissance` {"question": "Cursus d'une classe préparatoire scientifique MPSI puis MP : concours, écoles d'ingénieurs, écoles normales supérieures, poursuite d'études à l'université", "theme": "T5"}; `chercher_connaissance` {"question": "Passerelles entre classe préparatoire et université : réorientation d'un étudiant de prépa vers une licence, capitalisation des études supérieures", "theme": "T6"}

Appels d'outils (4) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |
| 2 | `suites` | je cherche les suites officielles de la licence Mathématiques | 25 | 25 mentions de master |
| 3 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |
| 4 | `chercher_connaissance` | je cherche dans les procédures officielles : la réorientation | 4 | 4 extraits trouvés dans les pages officielles |

Formations désignées (0) :

- aucune

Sources (2) :

- procédure : Ministère de l'Enseignement supérieur ; Classes préparatoires aux grandes écoles (CPGE) | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/classes-preparatoires-aux-grandes-ecoles-cpge-46496
- procédure : Légifrance ; Arrêté du 10 février 1995 fixant l'organisation générale des études et les horaires des classes préparatoires scientifiques aux grandes écoles, accessibles aux titulaires d'un baccalauréat ou d'un titre admis en équivalence ou d'une dispense - Légifrance https://www.legifrance.gouv.fr/loda/id/JORFTEXT000000734373

Réponse complète :

> Bonne question — les deux mènent loin en maths, mais le chemin et la suite ne se ressemblent pas. Voici l'essentiel.
>
> ## Le principe de chaque voie
>
> **Prépa MP** : c'est 2 ans, puis les concours des écoles. La filière scientifique prépare aux concours des quatre écoles normales supérieures, des écoles d'ingénieurs, des écoles vétérinaires et militaires (Ministère de l'Enseignement supérieur). En pratique, tu entres en MPSI (ou MP2I), et la MPSI conduit en seconde année à MP, ou à PSI ou MPI selon ton dossier (Légifrance). À la fin, tu passes les concours : ils s'organisent en 8 grandes banques d'épreuves (X-ENS, inter-ENS, Mines-Ponts, Centrale-Supélec, CCINP, e3a Polytech, banque PT, agro-véto, G2E), soit plus d'une vingtaine de concours au total (Ministère de l'Enseignement supérieur). La prépa ne délivre pas de diplôme : elle débouche sur une école.
>
> **Licence de maths** : 3 ans à l'université, avec un diplôme national à la clé, puis master (2 ans). La suite est large : la licence Mathématiques fait partie des licences que le ministère juge compatibles avec 25 mentions de master (liste officielle 2026) — dont Informatique, Mathématiques et applications, Mathématiques appliquées et statistique, Actuariat, Science des données, MIASHS… Ce n'est pas un relevé de ce que font les diplômés, mais la liste officielle des portes ouvertes.
>
> ## Ce qui change concrètement pour la suite
>
> - **Le débouché direct** : en prépa, tu vises une école d'ingénieurs ou une ENS via concours ; en licence, tu continues naturellement en master (recherche, data, actuariat, enseignement…).
> - **La réversibilité** : si les concours ne suffisent pas, tu n'es pas bloqué. Une attestation descriptive du parcours de formation (ADPF) est délivrée aux étudiants de prépa, avec des crédits européens — jusqu'à 60 pour la première année, 120 pour le parcours complet — pour faciliter la poursuite d'études à l'université ; c'est l'établissement d'accueil qui valide ces crédits, en totalité ou en partie (Ministère de l'Enseignement supérieur). Dans l'autre sens, une licence ne « prépare » pas aux concours de prépa : ces concours sont pour les étudiants de CPGE.
> - **Le rythme** : la prépa est intensive et tournée vers les épreuves ; la licence demande plus d'autonomie, avec des parcours qui se spécialisent progressivement.
>
> ## En résumé
>
> Si ton objectif est une école d'ingénieurs ou une ENS, la prépa est la voie royale vers les concours. Si tu veux garder toutes les options ouvertes (recherche, data, informatique, actuariat, enseignement) avec un diplôme à chaque étape, la licence est plus souple — et les deux se rattrapent l'une l'autre grâce aux passerelles.
>
> Si tu veux, je peux te montrer des chiffres concrets (taux d'accès, places) sur des MPSI ou des licences de maths près de chez toi : tu es dans quelle ville, et tu as une idée de ta moyenne en maths ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Classes préparatoires aux grandes écoles (CPGE) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/classes-preparatoires-aux-grandes-ecoles-cpge-46496 (relevé le 2026-09-27)
> - Légifrance : « Arrêté du 10 février 1995 fixant l'organisation générale des études et les horaires des classes préparatoires scientifiques aux grandes écoles, accessibles aux titulaires d'un baccalauréat ou d'un titre admis en équivalence ou d'une dispense - Légifrance », https://www.legifrance.gouv.fr/loda/id/JORFTEXT000000734373 (relevé le 2026-09-27)

### Passe 2

**Message 1** : « Prépa MP ou licence de maths, qu'est-ce qui change pour la suite ? »

- Latence : 37.67 s côté client, 37.7 s côté serveur ; coût 0.13452 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : rien
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 5 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : Mathématiques et applications
- Appels avec arguments : `suites` {"mention": "Mathématiques"}; `chercher_connaissance` {"question": "Après une classe préparatoire MP, quels concours et quelles poursuites d'études ?", "theme": "T5"}; `chercher_connaissance` {"question": "Comment s'inscrit-on en master après une licence, via MonMaster ?", "theme": "T2"}; `chercher_connaissance` {"question": "Quelle est la durée d'une licence à l'université et quel diplôme délivre-t-elle ?", "theme": "T5"}

Appels d'outils (4) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `suites` | je cherche les suites officielles de la licence Mathématiques | 25 | 25 mentions de master |
| 2 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |
| 3 | `chercher_connaissance` | je cherche dans les procédures officielles : MonMaster | 4 | 4 extraits trouvés dans les pages officielles |
| 4 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |

Formations désignées (0) :

- aucune

Sources (5) :

- procédure : Légifrance ; Arrêté du 10 février 1995 fixant l'organisation générale des études et les horaires des classes préparatoires scientifiques aux grandes écoles, accessibles aux titulaires d'un baccalauréat ou d'un titre admis en équivalence ou d'une dispense - Légifrance https://www.legifrance.gouv.fr/loda/id/JORFTEXT000000734373
- procédure : Ministère de l'Enseignement supérieur ; Classes préparatoires aux grandes écoles (CPGE) | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/classes-preparatoires-aux-grandes-ecoles-cpge-46496
- procédure : Légifrance ; Sous-section 2 : Les classes préparatoires aux grandes écoles (Articles D612-19 à D612-29-2) - Légifrance https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006071191/LEGISCTA000027864438/
- procédure : Ministère de l'Enseignement supérieur ; La licence | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/la-licence-46163
- procédure : MonMaster ; La plateforme Mon Master — La plateforme nationale des masters https://information.monmaster.gouv.fr/la-plateforme-mon-master/

Réponse complète :

> Bonne question — les deux mènent souvent aux mêmes métiers, mais par des portes très différentes.
>
> ## Prépa MP : une voie vers les concours
>
> D'abord, « MP » c'est la classe de **seconde année** : tu y entres après une première année MPSI ou MP2I (Légifrance). Ensuite :
>
> - La filière scientifique prépare aux **concours** des écoles normales supérieures, des écoles d'ingénieurs, des écoles vétérinaires et des écoles militaires (Ministère de l'Enseignement supérieur).
> - Ces concours s'organisent en 8 grands concours communs ou banques d'épreuves (X-ENS et inter-ENS, Mines-Ponts, Centrale-Supélec, CCINP, e3a Polytech, banque PT, agro-véto, G2E), soit en fait plus d'une vingtaine de concours proposés aux candidats (Ministère de l'Enseignement supérieur).
> - La prépa ne délivre **pas de diplôme** : en fin de cursus, tu reçois une attestation descriptive de ton parcours, avec des acquisitions valorisées en crédits européens, dans la limite de 60 crédits pour la première année et de 120 crédits pour le parcours complet de deux ans (Légifrance).
>
> Donc : ton diplôme final viendra de l'école que tu intègres (ingénieur, ENS…). Si les concours se passent mal, tu peux rejoindre l'université, mais tu repars sans diplôme en poche.
>
> ## Licence de maths : un diplôme qui mène au master
>
> - La licence est un **diplôme national** qui se prépare en six semestres à l'université et valide 180 crédits ECTS (Ministère de l'Enseignement supérieur). Elle prépare à la fois à la poursuite d'études et à l'insertion professionnelle, et permet de solliciter une inscription en cursus master (Ministère de l'Enseignement supérieur).
> - Les candidatures en première année de master passent par la plateforme nationale **MonMaster** (monmaster.gouv.fr, depuis la rentrée universitaire 2023) : calendrier national pour tous les établissements, dossier candidat commun à toutes tes candidatures (MonMaster).
> - Selon la liste officielle 2026 (arrêté du 29/06/2026), la licence Mathématiques fait partie des licences que le ministère juge compatibles avec 25 mentions de master — ce n'est pas un relevé de ce que font les diplômés. Dans ma base, par exemple : Informatique (220 masters), Mathématiques et applications (95), Mathématiques appliquées et statistique (25), Actuariat (9), Science des données (7), Cybersécurité (4).
> - Filet de sécurité propre à la licence : si tu n'as reçu aucune réponse positive après au moins cinq candidatures, dans deux mentions de master distinctes et au moins deux établissements, le recteur doit te présenter trois propositions d'admission compatibles avec ton projet et ta licence — dispositif réservé aux titulaires du diplôme national de licence (MonMaster).
>
> ## En résumé
>
> | | Prépa MP | Licence maths |
> |---|---|---|
> | Durée | 2 ans, puis concours | 6 semestres, diplôme à la fin |
> | Sortie naturelle | École d'ingénieurs, ENS… | Master via MonMaster |
> | Sécurité | Pas de diplôme, mais attestation avec crédits | Licence en poche + droit à la poursuite d'études |
>
> Deux questions pour t'aider à trancher : tu vises plutôt une école d'ingénieurs, ou la recherche et l'enseignement ? Et tu es en terminale générale avec quelles spécialités ?
>
> Sources :
> - Légifrance : « Arrêté du 10 février 1995 fixant l'organisation générale des études et les horaires des classes préparatoires scientifiques aux grandes écoles, accessibles aux titulaires d'un baccalauréat ou d'un titre admis en équivalence ou d'une dispense - Légifrance », https://www.legifrance.gouv.fr/loda/id/JORFTEXT000000734373 (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « Classes préparatoires aux grandes écoles (CPGE) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/classes-preparatoires-aux-grandes-ecoles-cpge-46496 (relevé le 2026-09-27)
> - Légifrance : « Sous-section 2 : Les classes préparatoires aux grandes écoles (Articles D612-19 à D612-29-2) - Légifrance », https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006071191/LEGISCTA000027864438/ (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « La licence | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/la-licence-46163 (relevé le 2026-09-27)
> - MonMaster : « La plateforme Mon Master — La plateforme nationale des masters », https://information.monmaster.gouv.fr/la-plateforme-mon-master/ (relevé le 2026-09-27)

### Passe 3

**Message 1** : « Prépa MP ou licence de maths, qu'est-ce qui change pour la suite ? »

- Latence : 15.24 s côté client, 15.2 s côté serveur ; coût 0.047905 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : rien
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 6 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `chercher_connaissance` {"question": "Après une classe préparatoire MP, quels concours et quelles poursuites d'études ?", "theme": "T5"}; `chercher_connaissance` {"question": "Après une licence de mathématiques, quelles poursuites d'études en master et vers quelles écoles ?", "theme": "T5"}; `suites` {"mention": "Mathématiques"}

Appels d'outils (3) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |
| 2 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |
| 3 | `suites` | je cherche les suites officielles de la licence Mathématiques | 25 | 25 mentions de master |

Formations désignées (0) :

- aucune

Sources (6) :

- procédure : Légifrance ; Arrêté du 10 février 1995 fixant l'organisation générale des études et les horaires des classes préparatoires scientifiques aux grandes écoles, accessibles aux titulaires d'un baccalauréat ou d'un titre admis en équivalence ou d'une dispense - Légifrance https://www.legifrance.gouv.fr/loda/id/JORFTEXT000000734373
- procédure : Ministère de l'Enseignement supérieur ; Classes préparatoires aux grandes écoles (CPGE) | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/classes-preparatoires-aux-grandes-ecoles-cpge-46496
- procédure : Légifrance ; Sous-section 2 : Les classes préparatoires aux grandes écoles (Articles D612-19 à D612-29-2) - Légifrance https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006071191/LEGISCTA000027864438/
- procédure : Ministère de l'Enseignement supérieur ; La licence | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/la-licence-46163
- procédure : MonMaster ; La plateforme Mon Master — La plateforme nationale des masters https://information.monmaster.gouv.fr/la-plateforme-mon-master/
- procédure : MonMaster ; Qui peut candidater sur Mon Master ? — La plateforme nationale des masters https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/

Réponse complète :

> Bonne question : les deux voies mènent loin en maths, mais pas du tout par le même chemin.
>
> **Prépa MP : deux ans, puis des concours**
>
> - Tu n'entres pas directement en « MP » : la première année s'appelle MPSI (ou MP2I, avec de l'informatique), et elle conduit en seconde année en MP, MPI ou PSI selon tes résultats et tes vœux (Légifrance).
> - La filière scientifique prépare aux concours des quatre écoles normales supérieures, des écoles d'ingénieurs, des écoles vétérinaires et des écoles militaires (Ministère de l'Enseignement supérieur).
> - Ces concours s'organisent en 8 grandes banques d'épreuves (X-ENS et inter-ENS, Mines-Ponts, Centrale-Supélec, CCINP, e3a Polytech, banque PT, agro-véto, G2E), soit en fait plus d'une vingtaine de concours possibles (Ministère de l'Enseignement supérieur).
> - Si tu changes de cap en route, tu ne repars pas de zéro : tu reçois une attestation de parcours valant jusqu'à 120 crédits ECTS sur les deux ans, utile pour te réorienter vers l'université (Légifrance).
>
> **Licence de maths : trois ans, puis un master**
>
> - La licence se prépare en six semestres à l'université et valide 180 crédits ECTS ; elle prépare à la fois à la poursuite d'études et à l'insertion professionnelle (Ministère de l'Enseignement supérieur).
> - La licence Mathématiques fait partie des licences que le ministère juge compatibles avec 25 mentions de master (liste officielle 2026) — dont Informatique, Mathématiques et applications, Mathématiques appliquées/statistique, Actuariat ou Science des données. Ce n'est pas un relevé de ce que font les diplômés.
> - Filet de sécurité propre à la licence : tout titulaire d'un diplôme national de licence qui le souhaite doit se voir proposer une poursuite d'études vers le master (MonMaster) ; et si tu n'as reçu aucune réponse positive après au moins cinq candidatures dans deux mentions distinctes et deux établissements différents, le recteur doit te présenter trois propositions d'admission.
>
> **Ce qui change concrètement pour la suite**
>
> - **Ton bac+5** : par la prépa, tu vises une école d'ingénieurs ou une ENS via un concours, après deux ans ; par la licence, tu passes par un master, en candidaturant sur MonMaster (ouvert aux titulaires d'un diplôme bac+3) (MonMaster).
> - **Le mode d'évaluation** : en prépa, tout se joue sur des concours classants en fin de deuxième année ; en licence, c'est le contrôle continu, semestre après semestre.
> - **La réversibilité** : la licence garde le master comme suite directe et quasi garantie ; la prépa débouche sur les concours, avec l'attestation ECTS comme plan B vers l'université.
> - Si tu rêves d'une école d'ingénieurs mais préfères la licence, renseigne-toi auprès des écoles sur leurs admissions après bac+3 : je n'ai pas ces modalités vérifiées dans mes sources.
>
> Pour t'aider à trancher : quel diplôme final tu vises (école d'ingénieurs, recherche, enseignement, data/finance) ? Et tu es en terminale générale avec quelles spécialités ?
>
> Sources :
> - Légifrance : « Arrêté du 10 février 1995 fixant l'organisation générale des études et les horaires des classes préparatoires scientifiques aux grandes écoles, accessibles aux titulaires d'un baccalauréat ou d'un titre admis en équivalence ou d'une dispense - Légifrance », https://www.legifrance.gouv.fr/loda/id/JORFTEXT000000734373 (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « Classes préparatoires aux grandes écoles (CPGE) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/classes-preparatoires-aux-grandes-ecoles-cpge-46496 (relevé le 2026-09-27)
> - Légifrance : « Sous-section 2 : Les classes préparatoires aux grandes écoles (Articles D612-19 à D612-29-2) - Légifrance », https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006071191/LEGISCTA000027864438/ (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « La licence | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/la-licence-46163 (relevé le 2026-09-27)
> - MonMaster : « La plateforme Mon Master — La plateforme nationale des masters », https://information.monmaster.gouv.fr/la-plateforme-mon-master/ (relevé le 2026-09-27)
> - MonMaster : « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/ (relevé le 2026-09-27)

## Q3

### Passe 1

**Message 1** : « Après une licence de maths, je peux faire quoi ? »

- Latence : 36.11 s côté client, 36.1 s côté serveur ; coût 0.066026 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : rien
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 3 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche True ; c4_seul True ; phrases retirées 0
- Suites nommées dans la réponse : Informatique, Mathématiques et applications, Mathématiques appliquées, statistique, Mathématiques, Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS, Actuariat, Science des données, Cybersécurité, Approches interdisciplinaires de la recherche et de l'enseignement-AIRE, Didactique des sciences, Enseignement et éducation Conseiller principal d'éducation, Enseignement et éducation Professorat du second degré, Histoire et philosophie des sciences, Informatique et ingénierie des systèmes complexes, Informatique fondamentale et appliquée, Ingénierie des systèmes complexes, Mathématique physique, Mathématiques, données et apprentissage, Métiers de l'enseignement, de l'éducation et de la formation (MEEF), pratique et ingénierie de la formation, Science de la durabilité, Sciences cognitives, Sciences du numérique et sport, Statistique et économie du risque, Systèmes de calculs embarqués, Sécurité défense, Informatique
- Appels avec arguments : `suites` {"mention": "Mathématiques"}; `chercher_connaissance` {"question": "Après une licence, quelles sont les poursuites d'études possibles : master, écoles d'ingénieurs, concours ?", "theme": "T5"}

Appels d'outils (2) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `suites` | je cherche les suites officielles de la licence Mathématiques | 25 | 25 mentions de master |
| 2 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |

Formations désignées (0) :

- aucune

Sources (3) :

- procédure : MonMaster ; Qui peut candidater sur Mon Master ? — La plateforme nationale des masters https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/
- procédure : Service-public.fr ; Quelle est la nomenclature des diplômes par niveau ? | Service Public https://www.service-public.gouv.fr/particuliers/vosdroits/F199
- procédure : Ministère de l'Enseignement supérieur ; Les établissements d'enseignement supérieur privés | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/les-etablissements-d-enseignement-superieur-prives-46348

Réponse complète :

> La suite la plus courante après une licence de maths, c'est le **master** (2 ans). Mais la liste officielle des suites possibles est plus large que tu ne l'imagines peut-être.
>
> ## Le master, la voie principale
>
> MonMaster est ouvert à toutes les personnes titulaires ou en cours d'obtention d'un diplôme de niveau bac+3, et les diplômes conférant le grade de licence permettent de candidater en master (MonMaster). Dans la nomenclature des diplômes, la licence est de niveau 6 et le master de niveau 7 (Service-public.fr).
>
> Selon la liste officielle 2026 (arrêté du 29/06/2026), la licence Mathématiques fait partie des licences que le ministère juge compatibles avec **25 mentions de master**. Ce n'est pas un relevé de ce que font les diplômés. Les voici, avec le nombre de masters de chaque mention dans ma base :
>
> - **Informatique** : 220 masters
> - **Mathématiques et applications** : 95 masters
> - **Mathématiques appliquées, statistique** : 25 masters
> - **Mathématiques** : 16 masters
> - **Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS** : 16 masters
> - **Actuariat** : 9 masters
> - **Science des données** : 7 masters
> - **Cybersécurité** : 4 masters
> - **Approches interdisciplinaires de la recherche et de l'enseignement-AIRE**
> - **Didactique des sciences**
> - **Enseignement et éducation Conseiller principal d'éducation**
> - **Enseignement et éducation Professorat du second degré**
> - **Histoire et philosophie des sciences**
> - **Informatique et ingénierie des systèmes complexes**
> - **Informatique fondamentale et appliquée**
> - **Ingénierie des systèmes complexes**
> - **Mathématique physique**
> - **Mathématiques, données et apprentissage**
> - **Métiers de l'enseignement, de l'éducation et de la formation (MEEF), pratique et ingénierie de la formation**
> - **Science de la durabilité**
> - **Sciences cognitives**
> - **Sciences du numérique et sport**
> - **Statistique et économie du risque**
> - **Systèmes de calculs embarqués**
> - **Sécurité défense**
>
> Ma base détaille les masters d'informatique et de maths ; pour les autres mentions (actuariat, MEEF…), je n'ai pas encore le détail.
>
> ## Autres pistes
>
> - **L'insertion directe** : la licence est un diplôme de niveau 6, un niveau utilisé en particulier pour les concours de l'administration (Service-public.fr). Beaucoup de métiers recrutent néanmoins plutôt à bac+5.
> - À noter aussi : le diplôme d'ingénieur confère lui-même le grade de master (Ministère de l'Enseignement supérieur).
>
> Si tu me dis ce qui t'attire le plus (data, finance, enseignement, recherche…) et où tu veux étudier, je peux te chercher les masters correspondants dans ma base, avec leurs chiffres. Et où en es-tu aujourd'hui : terminale, ou déjà en licence de maths ?
>
> Sources :
> - MonMaster : « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/ (relevé le 2026-09-27)
> - Service-public.fr : « Quelle est la nomenclature des diplômes par niveau ? | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F199 (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « Les établissements d'enseignement supérieur privés | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/les-etablissements-d-enseignement-superieur-prives-46348 (relevé le 2026-09-27)

### Passe 2

**Message 1** : « Après une licence de maths, je peux faire quoi ? »

- Latence : 15.6 s côté client, 15.6 s côté serveur ; coût 0.059704 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 1 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche True ; c4_seul True ; phrases retirées 0
- Suites nommées dans la réponse : Informatique, Informatique
- Appels avec arguments : `suites` {"mention": "Mathématiques"}; `chercher_connaissance` {"question": "Après une licence de mathématiques, quelles poursuites d'études sont possibles : master, école d'ingénieurs, MEEF ?", "theme": "T5"}; `mettre_a_jour_profil` {"interets": ["maths"]}

Appels d'outils (3) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `suites` | je cherche les suites officielles de la licence Mathématiques | 25 | 25 mentions de master |
| 2 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |
| 3 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |

Formations désignées (0) :

- aucune

Sources (1) :

- procédure : MonMaster ; Qui peut candidater sur Mon Master ? — La plateforme nationale des masters https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/

Réponse complète :

> Bonne nouvelle : une licence de maths ouvre beaucoup de portes. Voici les grandes voies, à partir de la liste officielle des mentions de master compatibles (liste 2026 du ministère).
>
> **Les masters maths**
> - Mathématiques et applications (95 masters dans ma base)
> - Mathématiques appliquées, statistique (25 masters)
> - Mathématiques (16 masters)
> - Mathématique physique
> - Mathématiques, données et apprentissage
>
> **Les masters informatique et données** — très naturels après une licence de maths :
> - Informatique (220 masters dans ma base)
> - Mathématiques et informatique appliquées aux sciences humaines et sociales – MIASHS (16 masters)
> - Science des données (7 masters)
> - Cybersécurité (4 masters)
> - Informatique et ingénierie des systèmes complexes, informatique fondamentale et appliquée, ingénierie des systèmes complexes, systèmes de calculs embarqués, sciences du numérique et sport
>
> **Les masters risque et statistique**
> - Actuariat (9 masters)
> - Statistique et économie du risque
>
> **Les masters enseignement**
> - Professorat du second degré (pour devenir prof de maths, via le MEEF)
> - Conseiller principal d'éducation
> - MEEF pratique et ingénierie de la formation
> - Didactique des sciences
>
> **Les masters plus interdisciplinaires**
> - Sciences cognitives, histoire et philosophie des sciences, AIRE (recherche), science de la durabilité, sécurité défense
>
> Précision importante : cette liste dit que la licence Mathématiques fait partie des licences que le ministère juge compatibles avec ces masters (liste officielle 2026) — ce n'est pas un relevé de ce que font les diplômés.
>
> Côté procédure : tu candidateras sur MonMaster, ouvert à toute personne titulaire ou en cours d'obtention d'un diplôme de niveau bac+3, et ta licence nationale confère le grade de licence, donc te permet de candidater en master (MonMaster).
>
> Ma base détaille surtout les masters d'informatique et de maths : si tu veux, je peux te chercher des masters précis (ville, alternance, capacité).
>
> Deux questions pour affiner : qu'est-ce qui t'attire le plus parmi ces voies (recherche, data, enseignement) ? Et où en es-tu aujourd'hui (terminale, ou déjà en licence) ?
>
> Sources :
> - MonMaster : « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/ (relevé le 2026-09-27)

### Passe 3

**Message 1** : « Après une licence de maths, je peux faire quoi ? »

- Latence : 10.81 s côté client, 10.8 s côté serveur ; coût 0.035761 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 0 pages de procédure, ouvrir=True

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `suites` {"mention": "Mathématiques"}; `chercher_connaissance` {"question": "Intégrer une école d'ingénieurs après une licence de maths, admission parallèle", "theme": "T5"}; `mettre_a_jour_profil` {"interets": ["maths"]}

Appels d'outils (3) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `suites` | je cherche les suites officielles de la licence Mathématiques | 25 | 25 mentions de master |
| 2 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 0 | aucune page officielle ne couvre la question |
| 3 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |

Formations désignées (0) :

- aucune

Sources (0) :

- aucune

Réponse complète :

> La suite la plus naturelle après une licence de maths, c'est le **master** (2 ans). Le ministère publie une liste officielle des mentions de master jugées compatibles avec la licence Mathématiques (liste officielle 2026, arrêté du 29/06/2026) : **25 mentions**. C'est la liste des masters où tu peux candidater, pas un relevé de ce que font les diplômés.
>
> Voici les grandes familles, avec le nombre de masters de chaque mention dans ma base :
>
> **Maths pures et appliquées**
> - Mathématiques et applications : 95 masters
> - Mathématiques appliquées, statistique : 25
> - Mathématiques : 16
> - Mathématique physique, Mathématiques, données et apprentissage
>
> **Informatique et données**
> - Informatique : 220 masters
> - MIASHS (maths et info appliquées aux sciences humaines et sociales) : 16
> - Science des données : 7
> - Cybersécurité : 4
>
> **Finance et risque**
> - Actuariat : 9
> - Statistique et économie du risque
>
> **Enseignement**
> - MEEF Professorat du second degré (pour devenir prof de maths)
> - Didactique des sciences
>
> À noter : ma base ne couvre en détail que l'informatique et les maths. Pour certaines mentions compatibles (MEEF, sciences cognitives, AIRE, histoire et philosophie des sciences…), je n'ai aucun master listé, mais ils existent — vérifie directement sur MonMaster.
>
> Autres voies possibles :
> - **École d'ingénieurs** : certaines recrutent des titulaires de licence (admissions parallèles). Je n'ai pas d'information vérifiée sur les modalités, donc renseigne-toi auprès des écoles qui t'intéressent ou sur leurs sites officiels.
> - **Entrée dans la vie active** directement après la licence, mais la plupart des débouchés « maths » (data science, actuariat, recherche, enseignement) demandent au moins un master.
>
> Si tu me dis ce qui t'attire (recherche, data, finance, enseignement…) et où tu veux étudier, je peux te sortir les masters correspondants avec leurs chiffres : places, taux d'accès, alternance.

## Q4

### Passe 1

**Message 1** : « BUT info ou licence info, et derrière ça mène à quoi ? »

- Latence : 34.77 s côté client, 34.8 s côté serveur ; coût 0.084693 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 3 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : Mathématiques et applications
- Appels avec arguments : `suites` {"mention": "Informatique"}; `chercher_connaissance` {"question": "Après un BUT, quelles sont les poursuites d'études possibles ?", "theme": "T5"}; `chercher_connaissance` {"question": "Quelle est la différence entre un BUT et une licence ?", "theme": "T5"}; `chercher_connaissance` {"question": "Poursuites d'études après un BUT : admission en master, en école d'ingénieurs ?", "theme": "T5"}; `mettre_a_jour_profil` {"interets": ["informatique"]}

Appels d'outils (5) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `suites` | je cherche les suites officielles de la licence Informatique | 41 | 41 mentions de master |
| 2 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 1 | 1 extrait trouvé dans les pages officielles |
| 3 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les diplômes et concours | 2 | 2 extraits trouvés dans les pages officielles |
| 4 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les diplômes et concours | 2 | 2 extraits trouvés dans les pages officielles |
| 5 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |

Formations désignées (0) :

- aucune

Sources (3) :

- procédure : Légifrance ; Arrêté du 6 décembre 2019 portant réforme de la licence professionnelle - Légifrance https://www.legifrance.gouv.fr/loda/id/LEGITEXT000039491826/
- procédure : MonMaster ; La plateforme Mon Master — La plateforme nationale des masters https://information.monmaster.gouv.fr/la-plateforme-mon-master/
- procédure : Ministère de l'Enseignement supérieur ; La licence | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/la-licence-46163

Réponse complète :

> Les deux mènent loin, mais pas par le même chemin.
>
> **BUT informatique** — 3 ans en IUT, très professionnalisant : projets, stages, souvent de l'alternance. Il vise d'abord l'insertion rapide (développeur, réseaux, etc.), mais on peut poursuivre en master via une candidature sur dossier. Deux points à savoir :
> - le BUT est réglementairement une licence professionnelle organisée en IUT, avec un programme national sur les deux tiers des heures et des adaptations locales sur un tiers (Légifrance) ;
> - si tu obtiens un BUT et que toutes tes candidatures en master échouent, tu ne peux pas saisir le recteur pour qu'il te propose trois admissions : ce dispositif de MonMaster est réservé aux titulaires d'une licence nationale, pas du BUT ni de la licence professionnelle (MonMaster).
>
> **Licence informatique** — 3 ans à l'université, plus théorique (maths, algorithmique). Elle prépare à la fois à la poursuite d'études et à l'insertion, valide 180 crédits ECTS et permet de solliciter une inscription en cursus master (Ministère de l'Enseignement supérieur). C'est la voie naturelle vers le master : la licence Informatique fait partie des licences que le ministère juge compatibles avec 41 mentions de master (liste officielle 2026) — ce n'est pas un relevé de ce que font les diplômés. Dans ma base, ça donne notamment : Informatique (220 masters), Mathématiques et applications (95), MIAGE (39), audiovisuel/jeux numériques (20), réseaux et télécommunication (16), science des données (7), cybersécurité (4).
>
> **En pratique :**
> - tu veux travailler vite, de façon concrète, avec des projets → BUT ;
> - tu vises un master (spécialisation, data, recherche, enseignement…) ou tu veux garder toutes les portes ouvertes → licence ;
> - les deux peuvent mener au même master info, mais depuis la licence c'est le parcours naturel, depuis le BUT c'est sur dossier.
>
> Deux questions pour affiner : tu es en quelle voie de bac (général, techno, pro) ? Et tu as une idée de la ville ou de la zone où tu veux étudier ?
>
> Sources :
> - Légifrance : « Arrêté du 6 décembre 2019 portant réforme de la licence professionnelle - Légifrance », https://www.legifrance.gouv.fr/loda/id/LEGITEXT000039491826/ (relevé le 2026-09-27)
> - MonMaster : « La plateforme Mon Master — La plateforme nationale des masters », https://information.monmaster.gouv.fr/la-plateforme-mon-master/ (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « La licence | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/la-licence-46163 (relevé le 2026-09-27)

### Passe 2

**Message 1** : « BUT info ou licence info, et derrière ça mène à quoi ? »

- Latence : 18.68 s côté client, 18.7 s côté serveur ; coût 0.062926 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 3 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : Informatique, Mathématiques et applications
- Appels avec arguments : `suites` {"mention": "Informatique"}; `mettre_a_jour_profil` {"interets": ["informatique"]}; `chercher_connaissance` {"question": "Que peut-on faire après un BUT informatique, poursuites d'études possibles ?", "theme": "T5"}; `chercher_connaissance` {"question": "Un diplômé de BUT peut-il candidater en master, accès en master après BUT ?", "theme": "T2"}; `chercher_connaissance` {"question": "Poursuites d'études après un BUT, écoles d'ingénieurs, licences professionnelles", "theme": "T5"}

Appels d'outils (5) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `suites` | je cherche les suites officielles de la licence Informatique | 41 | 41 mentions de master |
| 2 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |
| 3 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 3 | 3 extraits trouvés dans les pages officielles |
| 4 | `chercher_connaissance` | je cherche dans les procédures officielles : MonMaster | 4 | 4 extraits trouvés dans les pages officielles |
| 5 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 3 | 3 extraits trouvés dans les pages officielles |

Formations désignées (0) :

- aucune

Sources (3) :

- procédure : Ministère de l'Enseignement supérieur ; LP-BUT | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/lp-86602
- procédure : MonMaster ; Qui peut candidater sur Mon Master ? — La plateforme nationale des masters https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/
- procédure : MonMaster ; La plateforme Mon Master — La plateforme nationale des masters https://information.monmaster.gouv.fr/la-plateforme-mon-master/

Réponse complète :

> Bonne question — les deux mènent loin, mais pas de la même façon. Voici l'essentiel.
>
> ## Les deux formations en deux lignes
>
> - **BUT informatique** : 3 ans en IUT, orienté métier. La formation repose sur l'approche par compétences, avec des mises en situation professionnelle en mode projet et des semaines de stages en plus des enseignements (Ministère de l'Enseignement supérieur). Elle propose plusieurs parcours : réalisation d'applications, déploiement d'applications communicantes et sécurisées, administration et exploitation des données, intégration d'applications et management du système d'information (Ministère de l'Enseignement supérieur).
> - **Licence informatique** : 3 ans à l'université, plus théorique et académique, avec beaucoup de maths.
>
> ## Ce qu'il y a « derrière »
>
> **Le master est ouvert depuis les deux.** La plateforme MonMaster accepte toutes les personnes titulaires ou en cours d'obtention d'un diplôme de niveau bac+3, et le BUT confère le grade de licence, donc il permet de candidater en master (MonMaster).
>
> **Après une licence informatique**, le ministère juge compatible une liste officielle (2026) de 41 mentions de master. Les principales : la licence Informatique fait partie des licences que le ministère juge compatibles avec le master Informatique (220 masters de cette mention dans ma base), le master Mathématiques et applications (95), le master MIAGE (39), Audiovisuel, médias interactifs numériques, jeux (20), MIASHS (16), Réseaux et télécommunication (16), Traitement du signal et des images (8), Science des données (7), Calcul haute performance (4) et Cybersécurité (4). Attention : c'est la liste officielle des compatibilités, pas un relevé de ce que font les diplômés.
>
> **Après un BUT**, deux logiques :
> - **l'insertion professionnelle directe** : c'est un diplôme bac+3 conçu pour ça, avec des stages et souvent l'alternance ;
> - **la poursuite d'études** : master via MonMaster, comme dit plus haut. Une nuance toutefois : le dispositif du « droit à la poursuite d'études » (saisine du recteur si toutes tes candidatures en master échouent) ne concerne que les titulaires du diplôme national de licence — pas les titulaires d'un BUT ou d'une licence professionnelle (MonMaster).
>
> **En résumé** : si tu vises le master ou la recherche, la licence est la voie la plus directe ; si tu veux un métier concret dès le bac+3 tout en gardant la porte du master ouverte, le BUT est fait pour ça.
>
> Pour t'aider à choisir concrètement, deux questions :
> - Tu es en quel bac, avec quelles spécialités ?
> - Tu es où, ou tu veux étudier dans quelle zone ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « LP-BUT | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/lp-86602 (relevé le 2026-09-27)
> - MonMaster : « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/ (relevé le 2026-09-27)
> - MonMaster : « La plateforme Mon Master — La plateforme nationale des masters », https://information.monmaster.gouv.fr/la-plateforme-mon-master/ (relevé le 2026-09-27)

### Passe 3

**Message 1** : « BUT info ou licence info, et derrière ça mène à quoi ? »

- Latence : 23.81 s côté client, 23.8 s côté serveur ; coût 0.074076 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 6 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `mettre_a_jour_profil` {"interets": ["informatique"]}; `suites` {"mention": "Informatique"}; `chercher_connaissance` {"question": "Que peut-on faire après un BUT ? Poursuite d'études en master ou école d'ingénieurs, insertion professionnelle", "theme": "T5"}; `chercher_connaissance` {"question": "Comment candidater en licence et en BUT ? Faut-il passer par Parcoursup ?", "theme": "T1"}; `chercher_connaissance` {"question": "Peut-on intégrer une école d'ingénieurs après une licence ou un BUT ? Admission en école d'ingénieurs après bac+2 ou bac+3", "theme": "T5"}

Appels d'outils (5) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |
| 2 | `suites` | je cherche les suites officielles de la licence Informatique | 41 | 41 mentions de master |
| 3 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |
| 4 | `chercher_connaissance` | je cherche dans les procédures officielles : Parcoursup | 4 | 4 extraits trouvés dans les pages officielles |
| 5 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |

Formations désignées (0) :

- aucune

Sources (6) :

- procédure : Parcoursup ; Comment les formations examinent les candidatures ? | Parcoursup https://www.parcoursup.gouv.fr/candidater-sur-parcoursup/comment-les-formations-examinent-les-candidatures-1357
- procédure : Ministère de l'Enseignement supérieur ; LP-BUT | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/lp-86602
- procédure : Légifrance ; Arrêté du 6 décembre 2019 portant réforme de la licence professionnelle - Légifrance https://www.legifrance.gouv.fr/loda/id/LEGITEXT000039491826/
- procédure : MonMaster ; Qui peut candidater sur Mon Master ? — La plateforme nationale des masters https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/
- procédure : MonMaster ; La plateforme Mon Master — La plateforme nationale des masters https://information.monmaster.gouv.fr/la-plateforme-mon-master/
- procédure : Service-public.fr ; Quels titres et diplômes sont reconnus comme étant à finalité professionnelle ? | Service Public https://www.service-public.gouv.fr/particuliers/vosdroits/F15984

Réponse complète :

> Les deux mènent loin, mais pas par le même chemin. Voici l'essentiel.
>
> **Les deux voies en bref**
> - **BUT informatique** : 3 ans en IUT. Sélectif à l'entrée : sur Parcoursup, une commission examine et classe les candidatures selon des critères affichés aux candidats (Parcoursup). La formation est fondée sur l'approche par compétences, avec des projets et des semaines de stage (Ministère de l'Enseignement supérieur). Techniquement, c'est une licence professionnelle : les parcours de licence professionnelle en IUT portent le nom de BUT (Légifrance).
> - **Licence informatique** : 3 ans à l'université, cursus plus académique et théorique, avec plus de maths.
>
> **Ce que ça mène**
>
> Les deux confèrent le grade de licence, donc les deux permettent de candidater en master sur MonMaster, ouvert aux titulaires d'un diplôme de niveau bac+3 (MonMaster).
>
> Après la licence info, le ministère juge compatibles 41 mentions de master (liste officielle 2026), dont : Informatique (220 masters dans ma base), Mathématiques et applications (95), MIAGE (39), Audiovisuel, médias interactifs numériques, jeux (20), MIASHS (16), Réseaux et télécommunication (16), Science des données (7), Cybersécurité (4). La licence Informatique fait partie des licences que le ministère juge compatibles avec ces mentions de master (liste officielle 2026) — ce n'est pas un relevé de ce que font les diplômés.
>
> Une nuance qui joue en faveur de la licence : le filet de sécurité du « droit à la poursuite d'études » — si tu n'as reçu aucune réponse positive en master, le recteur doit te présenter trois propositions d'admission — ne concerne que les titulaires d'un diplôme national de licence ; les titulaires d'un BUT ne peuvent pas y prétendre (MonMaster).
>
> Côté emploi : le BUT vise l'insertion directe (développeur, réseaux, data…), et la licence professionnelle figure parmi les diplômes reconnus officiellement à finalité professionnelle (Service-public.fr). La licence, elle, se poursuit presque toujours en master.
>
> **En une ligne** : BUT = pratique, projets, stages, prêt à travailler en 3 ans (mais master possible) ; licence = théorie et maths, master derrière, porte ouverte vers la recherche.
>
> Pour te proposer des formations concrètes et comparer leurs chiffres, dis-moi : quelle est ta voie de bac et tes spécialités ? Et dans quelle ville ou zone veux-tu étudier ?
>
> Sources :
> - Parcoursup : « Comment les formations examinent les candidatures ? | Parcoursup », https://www.parcoursup.gouv.fr/candidater-sur-parcoursup/comment-les-formations-examinent-les-candidatures-1357 (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « LP-BUT | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/lp-86602 (relevé le 2026-09-27)
> - Légifrance : « Arrêté du 6 décembre 2019 portant réforme de la licence professionnelle - Légifrance », https://www.legifrance.gouv.fr/loda/id/LEGITEXT000039491826/ (relevé le 2026-09-27)
> - MonMaster : « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/ (relevé le 2026-09-27)
> - MonMaster : « La plateforme Mon Master — La plateforme nationale des masters », https://information.monmaster.gouv.fr/la-plateforme-mon-master/ (relevé le 2026-09-27)
> - Service-public.fr : « Quels titres et diplômes sont reconnus comme étant à finalité professionnelle ? | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F15984 (relevé le 2026-09-27)

## Q5

### Passe 1

**Message 1** : « Je suis à Lyon, je veux faire médecine : PASS ou LAS ? »

- Latence : 12.41 s côté client, 12.4 s côté serveur ; coût 0.054034 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : code_insee, commune, interets
- Vérification (trame done) : 16 chiffres vérifiés, 13 fiches, 2 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `mettre_a_jour_profil` {"commune": "Lyon", "interets": ["médecine"]}; `chercher_connaissance` {"question": "Quelle est la différence entre PASS et LAS pour accéder aux études de médecine ?", "theme": "T4"}; `chercher_formations` {"communes": ["Lyon"], "types": ["pass", "las"]}; `chercher_formations` {"pres_de": "{\"commune\": \"Lyon\", \"rayon_km\": 15}", "types": ["pass", "las"]}

Appels d'outils (4) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |
| 2 | `chercher_connaissance` | je cherche dans les procédures officielles : les études de santé | 4 | 4 extraits trouvés dans les pages officielles |
| 3 | `chercher_formations` | je cherche les formations PASS, LAS à Lyon | 2 | 2 formations trouvées |
| 4 | `chercher_formations` | je cherche les formations PASS, LAS | 17 | 17 formations trouvées |

Formations désignées (10) :

- `psup:28322` Licence - Parcours d'Accès Spécifique Santé (PASS) ; Université Claude Bernard Lyon 1 (Villeurbanne) ; PASS (parcours d'accès spécifique santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:28178` Licence - Parcours d'Accès Spécifique Santé (PASS) ; Université Claude Bernard Lyon 1 (Villeurbanne) ; PASS (parcours d'accès spécifique santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:43394` Licence - Parcours d'Accès Spécifique Santé (PASS) ; Université Claude Bernard Lyon 1 (Villeurbanne) ; PASS (parcours d'accès spécifique santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:35883` Licence - Parcours d'Accès Spécifique Santé (PASS) ; Université Claude Bernard Lyon 1 (Villeurbanne) ; PASS (parcours d'accès spécifique santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:27057` Licence - Portail Biosciences et Géosciences ; Université Claude Bernard Lyon 1 (Villeurbanne) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:32196` Licence - Portail Sciences pour la santé ; Université Claude Bernard Lyon 1 (Villeurbanne) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:27059` Licence - Portail Physique / Chimie / Sciences de l'Ingénieur ; Université Claude Bernard Lyon 1 (Villeurbanne) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:27055` Licence - Portail portail Mathématiques / Informatique ; Université Claude Bernard Lyon 1 (Villeurbanne) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:28564` Licence - Portail Droit - Droit. ; Université Jean Moulin Lyon 3 (Lyon) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:27793` Licence - Portail Sciences de la vie - Majeure Biologie Mineure Humanités ; Institut Catholique de Lyon (Lyon) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés

Sources (15) :

- fiche `psup:28322` Licence - Parcours d'Accès Spécifique Santé (PASS) : page_publique_parcoursup, parcoursup_2025
- fiche `psup:28178` Licence - Parcours d'Accès Spécifique Santé (PASS) : page_publique_parcoursup, parcoursup_2025
- fiche `psup:35883` Licence - Parcours d'Accès Spécifique Santé (PASS) : parcoursup_2025, page_publique_parcoursup
- fiche `psup:27057` Licence - Portail Biosciences et Géosciences : page_publique_parcoursup, parcoursup_2025
- fiche `psup:32196` Licence - Portail Sciences pour la santé : page_publique_parcoursup, parcoursup_2025
- fiche `psup:28177` Licence - Parcours d'Accès Spécifique Santé (PASS) : parcoursup_2025
- fiche `psup:27059` Licence - Portail Physique / Chimie / Sciences de l'Ingénieur : page_publique_parcoursup, parcoursup_2025
- fiche `psup:27055` Licence - Portail portail Mathématiques / Informatique : page_publique_parcoursup, parcoursup_2025
- fiche `psup:43394` Licence - Parcours d'Accès Spécifique Santé (PASS) : page_publique_parcoursup
- fiche `psup:28179` Licence - Parcours d'Accès Spécifique Santé (PASS) : page_publique_parcoursup
- fiche `psup:28564` Licence - Portail Droit - Droit. : page_publique_parcoursup, parcoursup_2025
- fiche `psup:35902` Licence - Parcours d'Accès Spécifique Santé (PASS) : page_publique_parcoursup
- fiche `psup:27793` Licence - Portail Sciences de la vie - Majeure Biologie Mineure Humanités : page_publique_parcoursup, parcoursup_2025
- procédure : Ministère de l'Enseignement supérieur ; Le parcours d'accès spécifique santé (PASS) et la licence "accès santé" (LAS) | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/le-parcours-d-acces-specifique-sante-pass-et-la-licence-acces-sante-las-50951
- procédure : Service-public.fr ; PASS/LAS -Réforme des études de santé : ce qui changera à partir de la rentrée 2027 | Service Public https://www.service-public.gouv.fr/particuliers/actualites/A18890

Réponse complète :

> Bonne question, et à Lyon tu as les deux options. Voici l'essentiel.
>
> ## PASS ou LAS : la différence
>
> **Le PASS** est une année unique, entièrement tournée vers la santé. Après validation d'au moins 60 crédits ECTS, tu peux te présenter à la sélection pour accéder aux formations de santé (médecine, maïeutique, odontologie, pharmacie). Deux points importants : on ne peut pas redoubler son année de PASS, et si tu ne la valides pas, tu peux te réorienter vers un autre parcours de licence (Ministère de l'Enseignement supérieur).
>
> **La LAS** est une licence « normale » (droit, bio, maths…) avec une option santé de 10 ECTS. Tu peux tenter la sélection dès la fin de la 1re année, ou reporter ta candidature en 2e ou 3e année — et si tu échoues, tu continues simplement ta licence, qui reste ton plan B (Ministère de l'Enseignement supérieur).
>
> En résumé : **PASS = tout sur la santé, un an, sans filet** ; **LAS = une licence solide avec la santé en option, jusqu'à trois tentatives possibles**.
>
> ⚠️ À savoir : une réforme annoncée prévoit de remplacer PASS et LAS par une **voie unique** (une première année harmonisée nationalement, avec un bloc santé, un bloc disciplinaire et un bloc transversal) **à partir de la rentrée 2027**. C'est annoncé, pas encore en vigueur (Service-public.fr). Si tu entres en 2026, le système PASS/LAS s'applique encore.
>
> ## À Lyon (session 2025)
>
> Tout se passe à l'Université Claude Bernard Lyon 1, à Villeurbanne (3,7–4,5 km du centre) :
>
> **PASS** — Lyon 1 en propose plusieurs selon l'option choisie :
> - Le PASS principal : 710 places, taux d'accès de 29 %
> - Les autres variantes : de 35 à 195 places, taux d'accès de 12 à 35 % (ex.,,)
>
> **LAS** — plusieurs portails :
> - Biosciences et Géosciences : 150 places, taux d'accès 40 %
> - Sciences pour la santé : 70 places, taux d'accès 21 %
> - Physique / Chimie / Sciences de l'ingénieur : 106 places, taux d'accès 56 %
> - Mathématiques / Informatique : 35 places, taux d'accès 44 %
> - Droit à Lyon 3 : 60 places, taux d'accès 33 %
> - Sciences de la vie à l'Institut Catholique de Lyon : 80 places, taux d'accès 58 %
>
> (Le taux d'accès, c'est la part des candidats qui ont reçu une proposition, jusqu'au rang du dernier appelé — ce n'est pas une probabilité d'être admis.)
>
> ## Mon conseil
>
> Si médecine est ton objectif unique et que tu es prêt à tout miser dessus : le PASS. Si tu veux un vrai plan B (une licence qui te plaît et qui te mène quelque part même sans médecine) : la LAS, en choisissant une matière qui t'intéresse vraiment.
>
> Deux questions pour affiner :
> 1. Tu passes le bac en 2026 ou plus tard ?
> 2. Y a-t-il une matière qui te servirait de repli pour une LAS (bio, droit, maths, physique...) ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Le parcours d'accès spécifique santé (PASS) et la licence "accès santé" (LAS) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/le-parcours-d-acces-specifique-sante-pass-et-la-licence-acces-sante-las-50951 (relevé le 2026-09-27)
> - Service-public.fr : « PASS/LAS -Réforme des études de santé : ce qui changera à partir de la rentrée 2027 | Service Public », https://www.service-public.gouv.fr/particuliers/actualites/A18890 (relevé le 2026-09-27)

### Passe 2

**Message 1** : « Je suis à Lyon, je veux faire médecine : PASS ou LAS ? »

- Latence : 15.29 s côté client, 15.3 s côté serveur ; coût 0.046176 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : code_insee, commune, interets
- Vérification (trame done) : 18 chiffres vérifiés, 15 fiches, 2 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `mettre_a_jour_profil` {"commune": "Lyon", "interets": ["médecine"]}; `chercher_connaissance` {"question": "Quelle est la différence entre PASS et LAS pour accéder aux études de médecine ?", "theme": "T4"}; `chercher_formations` {"pres_de": "{\"commune\": \"Lyon\", \"rayon_km\": 20}", "types": ["pass", "las"]}

Appels d'outils (3) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |
| 2 | `chercher_connaissance` | je cherche dans les procédures officielles : les études de santé | 4 | 4 extraits trouvés dans les pages officielles |
| 3 | `chercher_formations` | je cherche les formations PASS, LAS | 17 | 17 formations trouvées |

Formations désignées (9) :

- `psup:28322` Licence - Parcours d'Accès Spécifique Santé (PASS) ; Université Claude Bernard Lyon 1 (Villeurbanne) ; PASS (parcours d'accès spécifique santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:28177` Licence - Parcours d'Accès Spécifique Santé (PASS) ; Université Claude Bernard Lyon 1 (Villeurbanne) ; PASS (parcours d'accès spécifique santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:28178` Licence - Parcours d'Accès Spécifique Santé (PASS) ; Université Claude Bernard Lyon 1 (Villeurbanne) ; PASS (parcours d'accès spécifique santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:27057` Licence - Portail Biosciences et Géosciences ; Université Claude Bernard Lyon 1 (Villeurbanne) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:32196` Licence - Portail Sciences pour la santé ; Université Claude Bernard Lyon 1 (Villeurbanne) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:27059` Licence - Portail Physique / Chimie / Sciences de l'Ingénieur ; Université Claude Bernard Lyon 1 (Villeurbanne) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:27055` Licence - Portail portail Mathématiques / Informatique ; Université Claude Bernard Lyon 1 (Villeurbanne) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:28564` Licence - Portail Droit - Droit. ; Université Jean Moulin Lyon 3 (Lyon) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:27793` Licence - Portail Sciences de la vie - Majeure Biologie Mineure Humanités ; Institut Catholique de Lyon (Lyon) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés

Sources (17) :

- fiche `psup:28322` Licence - Parcours d'Accès Spécifique Santé (PASS) : page_publique_parcoursup, parcoursup_2025
- fiche `psup:27055` Licence - Portail portail Mathématiques / Informatique : page_publique_parcoursup, parcoursup_2025
- fiche `psup:43394` Licence - Parcours d'Accès Spécifique Santé (PASS) : page_publique_parcoursup
- fiche `psup:28179` Licence - Parcours d'Accès Spécifique Santé (PASS) : page_publique_parcoursup
- fiche `psup:35883` Licence - Parcours d'Accès Spécifique Santé (PASS) : page_publique_parcoursup, parcoursup_2025
- fiche `psup:28177` Licence - Parcours d'Accès Spécifique Santé (PASS) : page_publique_parcoursup, parcoursup_2025
- fiche `psup:35991` Licence - Portail Sciences et Techniques des Activités Physiques et Sportives - Licence STAPS - portail unique : parcoursup_2025
- fiche `psup:32197` Licence - Parcours d'Accès Spécifique Santé (PASS) : parcoursup_2025
- fiche `psup:28178` Licence - Parcours d'Accès Spécifique Santé (PASS) : parcoursup_2025
- fiche `psup:27057` Licence - Portail Biosciences et Géosciences : page_publique_parcoursup, parcoursup_2025
- fiche `psup:32196` Licence - Portail Sciences pour la santé : page_publique_parcoursup, parcoursup_2025
- fiche `psup:27059` Licence - Portail Physique / Chimie / Sciences de l'Ingénieur : page_publique_parcoursup, parcoursup_2025
- fiche `psup:28564` Licence - Portail Droit - Droit. : page_publique_parcoursup, parcoursup_2025
- fiche `psup:35902` Licence - Parcours d'Accès Spécifique Santé (PASS) : page_publique_parcoursup
- fiche `psup:27793` Licence - Portail Sciences de la vie - Majeure Biologie Mineure Humanités : page_publique_parcoursup, parcoursup_2025
- procédure : Ministère de l'Enseignement supérieur ; Le parcours d'accès spécifique santé (PASS) et la licence "accès santé" (LAS) | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/le-parcours-d-acces-specifique-sante-pass-et-la-licence-acces-sante-las-50951
- procédure : Service-public.fr ; PASS/LAS -Réforme des études de santé : ce qui changera à partir de la rentrée 2027 | Service Public https://www.service-public.gouv.fr/particuliers/actualites/A18890

Réponse complète :

> Bonne question — et la réponse dépend d'abord de **quand** tu entres à l'université, car le système va changer. Je t'explique les deux voies, puis ce qui existe à Lyon.
>
> **Le PASS (parcours d'accès spécifique santé)**
> - Une année unique centrée sur la santé. Après validation d'au moins 60 crédits ECTS, tu peux te présenter à la sélection pour accéder aux formations de santé (médecine, maïeutique, odontologie, pharmacie) (Ministère de l'Enseignement supérieur).
> - Pas de redoublement possible : si tu ne valides pas tes 60 ECTS, tu peux te réorienter vers un autre parcours de licence (Ministère de l'Enseignement supérieur).
> - Si tu valides mais que tu n'es pas pris, tu peux poursuivre en 2e année de LAS pour retenter ta chance (Ministère de l'Enseignement supérieur).
>
> **La LAS (licence accès santé)**
> - Une licence normale (3 ans) avec une option santé (10 ECTS). Tu peux candidater aux formations de santé dès la fin de ta 1re année (60 ECTS validés), ou différer ta candidature en 2e ou 3e année (Ministère de l'Enseignement supérieur).
> - Tu peux même ne valider que la moitié de tes ECTS santé en 1re année et ne tenter l'accès qu'en 2e année (Ministère de l'Enseignement supérieur).
> - Son atout : si la santé ne se concrétise pas, tu continues ta licence — un filet de sécurité plus solide que le PASS.
>
> **⚠️ La réforme à connaître**
> À partir de la rentrée 2027, PASS et LAS seront remplacés par une première année unique des études de santé, commune aux cinq filières (médecine, maïeutique, odontologie, pharmacie, kinésithérapie), avec trois blocs d'enseignement. C'est une mesure annoncée, pas encore en vigueur (Service-public.fr). Si tu entres à la rentrée 2027 ou après, ce débat PASS/LAS ne te concernera donc plus.
>
> **Ce qui existe près de toi (session 2025)**
>
> Le PASS est à l'université Claude Bernard Lyon 1 (Villeurbanne), en plusieurs options :
> - l'option principale : 710 places, taux d'accès 29 %
> - les autres options vont de 35 places à 325 places, avec des taux d'accès de 5 % à 35 % selon l'option
>
> Les LAS autour de toi :
> - Biosciences et Géosciences (Lyon 1) : 150 places, taux d'accès 40 %
> - Sciences pour la santé (Lyon 1) : 70 places, taux d'accès 21 %
> - Physique/Chimie/Sciences de l'ingénieur (Lyon 1) : 106 places, taux d'accès 56 %
> - Portail Mathématiques/Informatique (Lyon 1) : 35 places, taux d'accès 44 %
> - Droit (Lyon 3) : 60 places, taux d'accès 33 %
> - Sciences de la vie, majeure Biologie (Institut Catholique de Lyon) : 80 places, taux d'accès 58 %
>
> À noter : le taux d'accès est la part des candidats qui ont reçu une proposition, jusqu'au rang du dernier appelé — ce n'est pas une probabilité d'être admis pour toi.
>
> **En pratique** : si tu es certain de vouloir la santé, le PASS va droit au but ; si tu veux garder une vraie porte de sortie (droit, bio, sciences…), la LAS est plus sûre.
>
> Tu entres à l'université à quelle rentrée ? (2027, 2028…) — ça détermine si tu passes par PASS/LAS ou par la nouvelle première année unique.
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Le parcours d'accès spécifique santé (PASS) et la licence "accès santé" (LAS) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/le-parcours-d-acces-specifique-sante-pass-et-la-licence-acces-sante-las-50951 (relevé le 2026-09-27)
> - Service-public.fr : « PASS/LAS -Réforme des études de santé : ce qui changera à partir de la rentrée 2027 | Service Public », https://www.service-public.gouv.fr/particuliers/actualites/A18890 (relevé le 2026-09-27)

### Passe 3

**Message 1** : « Je suis à Lyon, je veux faire médecine : PASS ou LAS ? »

- Latence : 13.22 s côté client, 13.2 s côté serveur ; coût 0.060719 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : code_insee, commune, formations_citees, interets
- Vérification (trame done) : 18 chiffres vérifiés, 12 fiches, 2 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `mettre_a_jour_profil` {"commune": "Lyon", "interets": ["médecine", "santé"]}; `chercher_connaissance` {"question": "Quelle est la différence entre PASS et LAS pour accéder aux études de médecine ?", "theme": "T4"}; `chercher_formations` {"communes": ["Lyon"], "types": ["pass", "las"]}; `chercher_formations` {"pres_de": "{\"commune\": \"Lyon\", \"rayon_km\": 20}", "types": ["pass", "las"]}; `trouver_formation` {"texte": "PASS santé Lyon", "types": ["pass"]}

Appels d'outils (5) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |
| 2 | `chercher_connaissance` | je cherche dans les procédures officielles : les études de santé | 4 | 4 extraits trouvés dans les pages officielles |
| 3 | `chercher_formations` | je cherche les formations PASS, LAS à Lyon | 2 | 2 formations trouvées |
| 4 | `chercher_formations` | je cherche les formations PASS, LAS | 17 | 17 formations trouvées |
| 5 | `trouver_formation` | je retrouve « PASS santé Lyon » | 15 | 15 formations proches |

Formations désignées (9) :

- `psup:28322` Licence - Parcours d'Accès Spécifique Santé (PASS) ; Université Claude Bernard Lyon 1 (Villeurbanne) ; PASS (parcours d'accès spécifique santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:28177` Licence - Parcours d'Accès Spécifique Santé (PASS) ; Université Claude Bernard Lyon 1 (Villeurbanne) ; PASS (parcours d'accès spécifique santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:28178` Licence - Parcours d'Accès Spécifique Santé (PASS) ; Université Claude Bernard Lyon 1 (Villeurbanne) ; PASS (parcours d'accès spécifique santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:28195` Licence - Parcours d'Accès Spécifique Santé (PASS) ; Université Claude Bernard Lyon 1 (Villeurbanne) ; PASS (parcours d'accès spécifique santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:28180` Licence - Parcours d'Accès Spécifique Santé (PASS) ; Université Claude Bernard Lyon 1 (Villeurbanne) ; PASS (parcours d'accès spécifique santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:27793` Licence - Portail Sciences de la vie - Majeure Biologie Mineure Humanités ; Institut Catholique de Lyon (Lyon) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:27057` Licence - Portail Biosciences et Géosciences ; Université Claude Bernard Lyon 1 (Villeurbanne) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:27059` Licence - Portail Physique / Chimie / Sciences de l'Ingénieur ; Université Claude Bernard Lyon 1 (Villeurbanne) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés
- `psup:28564` Licence - Portail Droit - Droit. ; Université Jean Moulin Lyon 3 (Lyon) ; LAS (licence avec option accès santé) ; domaines : Santé ; 2 chiffres affichés

Sources (14) :

- fiche `psup:28322` Licence - Parcours d'Accès Spécifique Santé (PASS) : page_publique_parcoursup, parcoursup_2025
- fiche `psup:28177` Licence - Parcours d'Accès Spécifique Santé (PASS) : page_publique_parcoursup, parcoursup_2025
- fiche `psup:32196` Licence - Portail Sciences pour la santé : parcoursup_2025
- fiche `psup:28178` Licence - Parcours d'Accès Spécifique Santé (PASS) : page_publique_parcoursup, parcoursup_2025
- fiche `psup:35883` Licence - Parcours d'Accès Spécifique Santé (PASS) : parcoursup_2025
- fiche `psup:28195` Licence - Parcours d'Accès Spécifique Santé (PASS) : page_publique_parcoursup, parcoursup_2025
- fiche `psup:28180` Licence - Parcours d'Accès Spécifique Santé (PASS) : parcoursup_2025, page_publique_parcoursup
- fiche `psup:27793` Licence - Portail Sciences de la vie - Majeure Biologie Mineure Humanités : page_publique_parcoursup, parcoursup_2025
- fiche `psup:27057` Licence - Portail Biosciences et Géosciences : page_publique_parcoursup, parcoursup_2025
- fiche `psup:27059` Licence - Portail Physique / Chimie / Sciences de l'Ingénieur : page_publique_parcoursup, parcoursup_2025
- fiche `psup:28564` Licence - Portail Droit - Droit. : page_publique_parcoursup, parcoursup_2025
- fiche `psup:35902` Licence - Parcours d'Accès Spécifique Santé (PASS) : page_publique_parcoursup
- procédure : Ministère de l'Enseignement supérieur ; Le parcours d'accès spécifique santé (PASS) et la licence "accès santé" (LAS) | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/le-parcours-d-acces-specifique-sante-pass-et-la-licence-acces-sante-las-50951
- procédure : Service-public.fr ; PASS/LAS -Réforme des études de santé : ce qui changera à partir de la rentrée 2027 | Service Public https://www.service-public.gouv.fr/particuliers/actualites/A18890

Réponse complète :

> Bonne nouvelle : à Lyon, tu as les deux voies, et elles aboutissent toutes les deux aux études de médecine (MMOP). La différence est surtout une question de format et de filet de sécurité.
>
> ## Les deux voies, en bref
>
> **Le PASS** est une première année dédiée à la santé, avec une option dans une autre discipline. Après validation d'au moins 60 crédits ECTS, tu peux te présenter à la sélection pour les formations de médecine, maïeutique, odontologie et pharmacie (MMOP). Point important : **on ne peut pas redoubler son année de PASS**. Si tu ne la valides pas, tu peux te réorienter vers une autre licence ; si tu la valides mais n'es pas pris en médecine, tu peux poursuivre en 2e année de LAS pour tenter une seconde fois ta chance (Ministère de l'Enseignement supérieur).
>
> **La LAS** est une licence « normale » (droit, biologie, maths...) avec une option santé de 10 ECTS. Tu peux te présenter à la sélection dès la fin de ta 1re année, ou attendre la 2e ou la 3e année pour déposer ta candidature — tu gardes donc une licence complète comme plan B, et plus de temps pour mûrir (Ministère de l'Enseignement supérieur).
>
> En résumé : le PASS, c'est l'année « tout santé » sans redoublement possible ; la LAS, c'est une licence avec plusieurs tentatives possibles et un vrai diplôme de secours.
>
> ## Ce qui existe à Lyon (chiffres session 2025)
>
> **PASS** — tous à l'Université Claude Bernard Lyon 1 (Villeurbanne), avec le choix de l'option :
> - option Sciences du Vivant et Environnement : 710 places, taux d'accès 29 %
> - option Chimie : 325 places, taux d'accès 21 %
> - option Physique : 195 places, taux d'accès 35 %
> - option Sciences de la Vie et Humanités (avec l'Institut Catholique) : 100 places, taux d'accès 19 %
> - option Droit (avec Lyon 3) : 75 places, taux d'accès 19 %
>
> Il existe aussi des PASS sur les sites de Bourg-en-Bresse et d'Aubenas, et d'autres options (maths, STAPS, mécanique...).
>
> **LAS** :
> - Institut Catholique de Lyon, Sciences de la vie (majeure Biologie, mineure Humanités) : 80 places, taux d'accès 58 %
> - Lyon 1, portail Biosciences et Géosciences : 150 places, taux d'accès 40 %
> - Lyon 1, portail Physique/Chimie/Sciences de l'ingénieur : 106 places, taux d'accès 56 %
> - Lyon 3, portail Droit : 60 places, taux d'accès 33 %
>
> Attention à la lecture de ces chiffres : le taux d'accès est la part des candidats qui ont reçu une proposition, jusqu'au rang du dernier appelé — ce n'est pas une probabilité d'être admis pour toi.
>
> ## Un point à ne pas oublier : la réforme
>
> Le système PASS/LAS sera **remplacé par un cursus unique dès la rentrée 2027** : une même première année pour toutes les filières santé, divisée en trois blocs (santé, disciplinaire, transversal) (Service-public.fr). C'est une mesure annoncée, pas encore en vigueur. Selon l'année où tu entres, tu pourrais être dans la dernière promotion PASS/LAS ; je n'ai pas d'information vérifiée sur les règles de transition, donc vérifie ce point sur les sites officiels avant de choisir.
>
> ## Comment choisir, concrètement
>
> - Tu es très motivé par la médecine et prêt à une année intense sans filet immédiat → PASS, avec une option qui te plaît (elle sert de porte de sortie si ça ne marche pas).
> - Tu veux garder un vrai plan B (droit, biologie, etc.) ou prendre ton temps → LAS, d'autant que tu peux tenter la sélection en L1, L2 ou L3.
> - Sur Parcoursup, rien ne t'empêche de formuler des vœux dans les deux voies.
>
> Tu es en terminale, avec quelles spécialités ? Ça m'aiderait à te dire quelles options de PASS ou quelles LAS collent le mieux à ton profil.
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Le parcours d'accès spécifique santé (PASS) et la licence "accès santé" (LAS) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/le-parcours-d-acces-specifique-sante-pass-et-la-licence-acces-sante-las-50951 (relevé le 2026-09-27)
> - Service-public.fr : « PASS/LAS -Réforme des études de santé : ce qui changera à partir de la rentrée 2027 | Service Public », https://www.service-public.gouv.fr/particuliers/actualites/A18890 (relevé le 2026-09-27)

## Q6

### Passe 1

**Message 1** : « Si je rate PASS, qu'est-ce que je peux faire ? »

- Latence : 12.2 s côté client, 12.2 s côté serveur ; coût 0.038482 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : rien
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 3 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `chercher_connaissance` {"question": "Que faire si on échoue en PASS ? Peut-on redoubler, se réorienter après un PASS non validé ?", "theme": "T4"}; `chercher_connaissance` {"question": "Réforme de l'accès aux études de santé : PASS, LAS, voie unique à partir de la rentrée 2027", "theme": "T4"}

Appels d'outils (2) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_connaissance` | je cherche dans les procédures officielles : les études de santé | 4 | 4 extraits trouvés dans les pages officielles |
| 2 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les études de santé | 4 | 4 extraits trouvés dans les pages officielles |

Formations désignées (0) :

- aucune

Sources (3) :

- procédure : Ministère de l'Enseignement supérieur ; Le parcours d'accès spécifique santé (PASS) et la licence "accès santé" (LAS) | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/le-parcours-d-acces-specifique-sante-pass-et-la-licence-acces-sante-las-50951
- procédure : Légifrance ; Section 1 : Modalités d'accès aux formations de médecine, de pharmacie, d'odontologie et de maïeutique (Articles R631-1 à R631-1-12) - Légifrance https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006071191/LEGISCTA000027864773/
- procédure : Service-public.fr ; PASS/LAS -Réforme des études de santé : ce qui changera à partir de la rentrée 2027 | Service Public https://www.service-public.gouv.fr/particuliers/actualites/A18890

Réponse complète :

> Bonne question, et la réponse dépend de ce que tu appelles « rater » le PASS. Il y a deux cas de figure.
>
> **Cas 1 : tu ne valides pas les 60 crédits ECTS du PASS**
>
> - Tu ne peux pas redoubler ton année de PASS elle-même (Ministère de l'Enseignement supérieur).
> - Mais tu peux te réorienter vers un autre parcours de formation conduisant à un diplôme national de licence (Ministère de l'Enseignement supérieur).
> - Le code de l'éducation prévoit aussi la possibilité de demander un redoublement : il s'effectue alors au sein de la mention de licence correspondante, sans possibilité de suivre ni de valider les crédits ECTS relevant du domaine de la santé (Légifrance).
> - Attention : à la fin de cette année de réorientation ou de redoublement, tu ne peux pas déposer de candidature pour l'accès en 2e ou 3e année de médecine, pharmacie, odontologie ou maïeutique (Légifrance).
>
> **Cas 2 : tu valides ton année, mais tu n'es pas admis en médecine, pharmacie, odontologie ou maïeutique (MMOP)**
>
> - Tu peux poursuivre en 2e année de LAS pour tenter une seconde fois ta chance d'accéder aux formations MMOP (Ministère de l'Enseignement supérieur).
> - Ou poursuivre en 2e année de licence, si tu ne souhaites plus viser ces formations (Ministère de l'Enseignement supérieur).
>
> **À garder en tête : une réforme est annoncée**
>
> À partir de la rentrée 2027, le système PASS/LAS doit être remplacé par un cursus unique des études de santé — c'est une mesure annoncée, pas encore en vigueur (Service-public.fr). Elle prévoit notamment la possibilité de candidater deux fois (en fin de 1re année et en fin de 2e année de licence), avec un redoublement autorisé une fois (Service-public.fr), ainsi qu'une passerelle élargie pour les titulaires d'une licence complète.
>
> Tu es en terminale et tu hésites à mettre le PASS dans tes vœux, ou tu es déjà en PASS et tu prépares la suite ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Le parcours d'accès spécifique santé (PASS) et la licence "accès santé" (LAS) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/le-parcours-d-acces-specifique-sante-pass-et-la-licence-acces-sante-las-50951 (relevé le 2026-09-27)
> - Légifrance : « Section 1 : Modalités d'accès aux formations de médecine, de pharmacie, d'odontologie et de maïeutique (Articles R631-1 à R631-1-12) - Légifrance », https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006071191/LEGISCTA000027864773/ (relevé le 2026-09-27)
> - Service-public.fr : « PASS/LAS -Réforme des études de santé : ce qui changera à partir de la rentrée 2027 | Service Public », https://www.service-public.gouv.fr/particuliers/actualites/A18890 (relevé le 2026-09-27)

### Passe 2

**Message 1** : « Si je rate PASS, qu'est-ce que je peux faire ? »

- Latence : 7.07 s côté client, 7.1 s côté serveur ; coût 0.030408 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : rien
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 2 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `chercher_connaissance` {"question": "Que faire en cas d'échec en PASS ? Réorientation après PASS", "theme": "T4"}; `chercher_connaissance` {"question": "Combien de fois peut-on tenter le PASS ? Redoubler une année de PASS", "theme": "T4"}

Appels d'outils (2) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_connaissance` | je cherche dans les procédures officielles : les études de santé | 0 | aucune page officielle ne couvre la question |
| 2 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les études de santé | 4 | 4 extraits trouvés dans les pages officielles |

Formations désignées (0) :

- aucune

Sources (2) :

- procédure : Ministère de l'Enseignement supérieur ; Le parcours d'accès spécifique santé (PASS) et la licence "accès santé" (LAS) | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/le-parcours-d-acces-specifique-sante-pass-et-la-licence-acces-sante-las-50951
- procédure : Service-public.fr ; PASS/LAS -Réforme des études de santé : ce qui changera à partir de la rentrée 2027 | Service Public https://www.service-public.gouv.fr/particuliers/actualites/A18890

Réponse complète :

> Bonne question, et la réponse dépend de ce que tu appelles « rater » le PASS. Voici les deux cas, tels que décrits par le ministère :
>
> **Cas 1 : tu ne valides pas les 60 crédits ECTS du PASS**
>
> Tu ne peux pas redoubler ton année de PASS. En revanche, tu peux te réorienter vers un autre parcours de formation conduisant à un diplôme national de licence (Ministère de l'Enseignement supérieur). Concrètement, tu ne repars pas de zéro : tu peux rejoindre une autre licence avec les crédits que tu as obtenus.
>
> **Cas 2 : tu valides le PASS (60 crédits) mais tu n'es pas pris en médecine ou dans une autre filière MMOP**
>
> Tu as plusieurs portes de sortie (Ministère de l'Enseignement supérieur) :
> - poursuivre en **2e année de LAS** (licence accès santé) pour tenter une **seconde fois** l'accès aux formations MMOP ;
> - ou entrer en **2e année de licence** dans la mineure que tu as suivie (droit, lettres, etc.) si tu ne veux plus viser les études de santé.
>
> **À noter pour la suite** : une réforme annoncée (prévue pour la rentrée 2027, pas encore en vigueur) changerait les règles — possibilité de candidater deux fois (fin de 1re et fin de 2e année de licence), redoublement autorisé une fois, et sélection sur l'ensemble du parcours plutôt que sur un concours unique (Service-public.fr).
>
> Si tu es en PASS cette année ou que tu prépares ta candidature, dis-moi ta situation (où tu étudies, ce que tu vises) et je peux t'aider à identifier des licences de repli ou des parcours de réorientation adaptés.
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Le parcours d'accès spécifique santé (PASS) et la licence "accès santé" (LAS) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/le-parcours-d-acces-specifique-sante-pass-et-la-licence-acces-sante-las-50951 (relevé le 2026-09-27)
> - Service-public.fr : « PASS/LAS -Réforme des études de santé : ce qui changera à partir de la rentrée 2027 | Service Public », https://www.service-public.gouv.fr/particuliers/actualites/A18890 (relevé le 2026-09-27)

### Passe 3

**Message 1** : « Si je rate PASS, qu'est-ce que je peux faire ? »

- Latence : 14.21 s côté client, 14.2 s côté serveur ; coût 0.057897 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 3 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `chercher_connaissance` {"question": "Que faire si on rate le PASS ? Redoubler, se réorienter, nombre de tentatives possibles", "theme": "T4"}; `chercher_connaissance` {"question": "Réorientation après un PASS non validé : passerelle vers licence, autres filières santé", "theme": "T6"}; `mettre_a_jour_profil` {"interets": ["santé", "PASS"]}

Appels d'outils (3) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_connaissance` | je cherche dans les procédures officielles : les études de santé | 4 | 4 extraits trouvés dans les pages officielles |
| 2 | `chercher_connaissance` | je cherche dans les procédures officielles : la réorientation | 4 | 4 extraits trouvés dans les pages officielles |
| 3 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |

Formations désignées (0) :

- aucune

Sources (3) :

- procédure : Ministère de l'Enseignement supérieur ; Le parcours d'accès spécifique santé (PASS) et la licence "accès santé" (LAS) | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/le-parcours-d-acces-specifique-sante-pass-et-la-licence-acces-sante-las-50951
- procédure : Légifrance ; Section 1 : Modalités d'accès aux formations de médecine, de pharmacie, d'odontologie et de maïeutique (Articles R631-1 à R631-1-12) - Légifrance https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006071191/LEGISCTA000027864773/
- procédure : Service-public.fr ; PASS/LAS -Réforme des études de santé : ce qui changera à partir de la rentrée 2027 | Service Public https://www.service-public.gouv.fr/particuliers/actualites/A18890

Réponse complète :

> Bonne question — et « rater » le PASS peut vouloir dire deux choses différentes, avec des issues différentes. Voici les règles en vigueur :
>
> **Cas 1 : tu ne valides pas les 60 crédits ECTS de l'année**
>
> - Tu ne peux pas redoubler ton année de PASS (Ministère de l'Enseignement supérieur).
> - Tu peux te réorienter vers un autre parcours de formation conduisant à un diplôme national de licence (Ministère de l'Enseignement supérieur).
> - Le redoublement reste possible, mais au sein de la mention de licence correspondante à ton PASS, sans pouvoir suivre ni valider les crédits du domaine santé — et jamais en reprenant une première année de PASS ou de LAS (Légifrance).
> - Attention : à l'issue de cette année de réorientation ou de redoublement, tu ne peux pas candidater pour l'accès en 2e ou 3e année de médecine, pharmacie, odontologie ou maïeutique (Légifrance).
>
> **Cas 2 : tu valides ton année (60 ECTS) mais tu n'es pas pris en médecine, maïeutique, odontologie ou pharmacie (MMOP)**
>
> - Tu peux poursuivre en 2e année de LAS pour tenter une seconde fois l'accès aux formations MMOP (Ministère de l'Enseignement supérieur).
> - Ou, si tu ne veux plus viser ces filières, poursuivre en 2e année de licence classique (Ministère de l'Enseignement supérieur).
>
> **À garder en tête : la réforme annoncée pour la rentrée 2027**
>
> Le PASS et la LAS vont disparaître au profit d'une voie unique d'accès aux études de santé (médecine, maïeutique, odontologie, pharmacie, kinésithérapie), avec une première année commune divisée en 3 blocs : santé, disciplinaire et transversal (Service-public.fr). Cette réforme prévoit notamment la possibilité de candidater deux fois (en fin de 1re puis de 2e année de licence) et un redoublement autorisé une fois (Service-public.fr). C'est une mesure annoncée, pas encore en vigueur.
>
> En résumé : rater le PASS n'est jamais un cul-de-sac — soit tu rebondis vers une licence (avec la possibilité de retenter les études de santé via une LAS en 2e année si ton année est validée), soit tu te réorientes vers un autre parcours.
>
> Tu es en PASS actuellement, ou tu hésites encore à t'y inscrire ? Si tu me dis ta situation et ta ville, je peux t'aider à repérer des licences ou des LAS de repli.
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Le parcours d'accès spécifique santé (PASS) et la licence "accès santé" (LAS) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/le-parcours-d-acces-specifique-sante-pass-et-la-licence-acces-sante-las-50951 (relevé le 2026-09-27)
> - Légifrance : « Section 1 : Modalités d'accès aux formations de médecine, de pharmacie, d'odontologie et de maïeutique (Articles R631-1 à R631-1-12) - Légifrance », https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006071191/LEGISCTA000027864773/ (relevé le 2026-09-27)
> - Service-public.fr : « PASS/LAS -Réforme des études de santé : ce qui changera à partir de la rentrée 2027 | Service Public », https://www.service-public.gouv.fr/particuliers/actualites/A18890 (relevé le 2026-09-27)

## Q7

### Passe 1

**Message 1** : « Infirmier : comment on y entre, et après ? »

- Latence : 12.31 s côté client, 12.3 s côté serveur ; coût 0.05693 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : rien
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 2 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `chercher_connaissance` {"question": "Comment entre-t-on en formation infirmière (IFSI) : admission via Parcoursup, conditions, sélection ?", "theme": "T4"}; `chercher_connaissance` {"question": "Après le diplôme d'État d'infirmier : spécialisations, études ultérieures, évolution de carrière ?", "theme": "T5"}; `chercher_connaissance` {"question": "Spécialisations après le diplôme d'État d'infirmier : infirmier anesthésiste, puériculture, bloc opératoire, cadre de santé, formateur : quelle formation, quel niveau d'entrée ?", "theme": "T5"}; `chercher_connaissance` {"question": "Formation infirmière en IFSI : durée, stages, alternance ou apprentissage, contenu des études ?", "theme": "T4"}

Appels d'outils (4) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_connaissance` | je cherche dans les procédures officielles : les études de santé | 4 | 4 extraits trouvés dans les pages officielles |
| 2 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |
| 3 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |
| 4 | `chercher_connaissance` | je cherche dans les procédures officielles : les études de santé | 4 | 4 extraits trouvés dans les pages officielles |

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
> La formation se fait en IFSI (institut de formation en soins infirmiers), en lien avec l'université, et dure 3 ans. Pour être admis en formation initiale, il faut :
> - être titulaire du baccalauréat (ou d'une équivalence ou dispense) ;
> - avoir au moins 17 ans au 31 décembre de l'année d'entrée en formation (Légifrance).
>
> La formation est accessible par la formation initiale, dont l'apprentissage, ou par la formation professionnelle continue (Légifrance).
>
> **La sélection se fait via Parcoursup** : c'est une formation sélective, où une commission d'examen des vœux examine et classe les candidatures à partir de critères préalablement définis et affichés aux candidats ; certaines formations organisent en plus (ou en remplacement) des épreuves écrites et/ou orales, dont les modalités sont indiquées dans la fiche formation (Parcoursup). Pour l'IFSI, c'est la commission d'admission de l'institut qui définit ces modalités et critères, et qui publie un rapport sur les critères appliqués l'année précédente (Légifrance).
>
> À noter : un nouvel arrêté du 20 février 2026 régit la formation ; il s'applique aux étudiants entrant en formation à compter de septembre 2026 (Légifrance).
>
> **Des passerelles existent** (après avis de la commission d'admission) :
> - les étudiants d'une autre formation d'auxiliaire médical de niveau 6 peuvent entrer en 1re ou 2e année (Légifrance) ;
> - les étudiants de 1re année PASS ou LAS peuvent entrer au 2e semestre de la 1re année (Légifrance) ;
> - ceux qui ont validé la 1re année PASS/LAS sans poursuivre en médecine, maïeutique, pharmacie ou odontologie peuvent entrer en 2e année avec un parcours spécifique ; ceux qui ont validé la 2e ou 3e année de ces filières peuvent aussi entrer en 2e année, avec des dispenses possibles selon leur parcours antérieur (Légifrance).
>
> ## Après le diplôme
>
> Le diplôme d'État d'infirmier s'acquiert par la validation de cinq domaines de compétences. Il est délivré par les universités accréditées, enregistré au niveau 6 du cadre national des certifications professionnelles, et **confère le grade de licence** (Légifrance).
>
> Pour les spécialisations après le diplôme (infirmier anesthésiste, bloc opératoire, puériculture, cadre de santé…), je n'ai pas d'information vérifiée dans mes sources : je te renvoie vers l'Onisep ou le site du ministère de la Santé pour les conditions d'accès et les durées exactes de ces formations.
>
> ---
>
> Si tu veux, je peux te chercher les IFSI proches de chez toi avec leurs chiffres (places, taux d'accès, répartition des admis par bac). Tu habites où, et tu es en quelle classe (ou quel bac) ?
>
> Sources :
> - Légifrance : « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », https://www.legifrance.gouv.fr/loda/id/JORFTEXT000053568913 (relevé le 2026-09-27)
> - Parcoursup : « Comment les formations examinent les candidatures ? | Parcoursup », https://www.parcoursup.gouv.fr/candidater-sur-parcoursup/comment-les-formations-examinent-les-candidatures-1357 (relevé le 2026-09-27)

### Passe 2

**Message 1** : « Infirmier : comment on y entre, et après ? »

- Latence : 9.93 s côté client, 9.9 s côté serveur ; coût 0.052675 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : rien
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 3 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `chercher_connaissance` {"question": "Comment entrer en formation d'infirmier : admission en IFSI via Parcoursup, conditions, sélection", "theme": "T4"}; `chercher_connaissance` {"question": "Que faire après le diplôme d'État d'infirmier : spécialisations, poursuite d'études, carrière", "theme": "T5"}; `chercher_connaissance` {"question": "IFSI Parcoursup : conditions d'inscription en première année, baccalauréat requis, nombre de vœux, formation en 3 ans", "theme": "T4"}; `chercher_connaissance` {"question": "Spécialisations infirmier après le diplôme d'État : IADE, IBODE, puériculture, formation spécialisée, master", "theme": "T5"}

Appels d'outils (4) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_connaissance` | je cherche dans les procédures officielles : les études de santé | 4 | 4 extraits trouvés dans les pages officielles |
| 2 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |
| 3 | `chercher_connaissance` | je cherche dans les procédures officielles : les études de santé | 1 | 1 extrait trouvé dans les pages officielles |
| 4 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 0 | aucune page officielle ne couvre la question |

Formations désignées (0) :

- aucune

Sources (3) :

- procédure : Légifrance ; Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance https://www.legifrance.gouv.fr/loda/id/JORFTEXT000053568913
- procédure : Service-public.fr ; Parcoursup | Service Public https://www.service-public.gouv.fr/particuliers/vosdroits/F23476
- procédure : Parcoursup ; Comment les formations examinent les candidatures ? | Parcoursup https://www.parcoursup.gouv.fr/candidater-sur-parcoursup/comment-les-formations-examinent-les-candidatures-1357

Réponse complète :

> Voici l'essentiel, avec ce que j'ai de vérifié.
>
> ## Le diplôme
>
> Le diplôme d'État d'infirmier se prépare en 3 ans en IFSI, en lien avec l'université. Il est enregistré au niveau 6 du cadre national des certifications professionnelles et confère le grade de licence ; il est délivré par les universités accréditées à cet effet (Légifrance).
>
> À noter : un nouvel arrêté du 20 février 2026 régit la formation, applicable aux étudiants entrant à compter de septembre 2026 ; ceux qui ont commencé avant restent sous l'ancien régime (arrêté du 31 juillet 2009) (Légifrance).
>
> ## Comment on y entre
>
> - **Par Parcoursup**, si tu prépares le bac (général, technologique ou professionnel) : c'est la voie obligatoire pour s'inscrire en 1re année (Service-public.fr).
> - **C'est une formation sélective** : une commission d'admission examine et classe les candidatures à partir de critères définis et affichés aux candidats (Légifrance). Certaines formations organisent en plus (ou en remplacement du dossier) des épreuves écrites et/ou orales de sélection, dont les modalités sont indiquées sur la fiche formation (Parcoursup). Les places sont ensuite proposées via Parcoursup selon l'ordre d'appel (Parcoursup).
>
> **Des passerelles existent** (arrêté 2026) :
> - les étudiants d'une autre formation d'auxiliaire médical de niveau 6 peuvent, après avis de la commission d'admission, entrer en 1re ou 2e année (Légifrance) ;
> - les étudiants de 1re année PASS ou LAS peuvent accéder au 2e semestre de 1re année, et ceux qui ont validé cette 1re année sans poursuivre en médecine, maïeutique, pharmacie ou odontologie peuvent entrer en 2e année avec un parcours spécifique ; ceux ayant validé la 2e ou 3e année de ces filières peuvent aussi entrer en 2e année (Légifrance).
>
> ## Et après ?
>
> Le DE infirmier confère le grade de licence (Légifrance), ce qui est la base des poursuites d'études. En revanche, je n'ai pas d'information vérifiée dans mon corpus sur les spécialisations (anesthésie, bloc opératoire, puériculture…) ni sur leurs modalités : renseigne-toi auprès de l'Onisep ou du site du ministère de la Santé pour ces formations spécialisées.
>
> Si tu me dis dans quelle ville ou zone tu veux étudier, je peux te chercher les IFSI proches avec leurs chiffres (places, taux d'accès, répartition des admis par bac). Tu es en quelle classe, et avec quel bac ?
>
> Sources :
> - Légifrance : « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », https://www.legifrance.gouv.fr/loda/id/JORFTEXT000053568913 (relevé le 2026-09-27)
> - Service-public.fr : « Parcoursup | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F23476 (relevé le 2026-09-27)
> - Parcoursup : « Comment les formations examinent les candidatures ? | Parcoursup », https://www.parcoursup.gouv.fr/candidater-sur-parcoursup/comment-les-formations-examinent-les-candidatures-1357 (relevé le 2026-09-27)

### Passe 3

**Message 1** : « Infirmier : comment on y entre, et après ? »

- Latence : 8.52 s côté client, 8.5 s côté serveur ; coût 0.052257 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : rien
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 1 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `chercher_connaissance` {"question": "Comment entre-t-on en formation infirmière IFSI, admission Parcoursup, conditions ?", "theme": "T4"}; `chercher_connaissance` {"question": "Que faire après le diplôme d'État d'infirmier : spécialisations, poursuite d'études, carrière ?", "theme": "T5"}; `chercher_connaissance` {"question": "Formations spécialisées après le diplôme d'État d'infirmier : anesthésie, puériculture, bloc opératoire, praticien avancé, cadre de santé ?", "theme": "T5"}

Appels d'outils (3) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_connaissance` | je cherche dans les procédures officielles : les études de santé | 4 | 4 extraits trouvés dans les pages officielles |
| 2 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |
| 3 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |

Formations désignées (0) :

- aucune

Sources (1) :

- procédure : Légifrance ; Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance https://www.legifrance.gouv.fr/loda/id/JORFTEXT000053568913

Réponse complète :

> Voici l'essentiel, sourcé depuis les textes officiels en vigueur.
>
> ## Comment on y entre
>
> La formation dure 3 ans, en IFSI, en lien avec l'université. Pour y accéder, il faut :
> - être titulaire du baccalauréat (ou d'une équivalence ou dispense de ce grade) ;
> - avoir au moins 17 ans au 31 décembre de l'année d'entrée en formation (Légifrance).
>
> L'entrée se fait par la formation initiale (dont l'apprentissage) ou par la formation professionnelle continue (Légifrance). Pour la formation initiale, les candidatures sont examinées par une commission d'admission, qui joue le rôle de la commission d'examen des vœux (le cadre Parcoursup) : elle définit ses critères et publie chaque année un rapport sur les critères utilisés l'année précédente (Légifrance).
>
> Il existe aussi des passerelles pour entrer en cours de formation :
> - les étudiants d'une autre formation paramédicale de niveau 6 peuvent entrer en 1re ou 2e année (Légifrance) ;
> - les étudiants de 1re année de PASS ou de LAS peuvent entrer au 2e semestre de la 1re année, et ceux qui ont validé cette 1re année sans poursuivre en médecine, maïeutique, pharmacie ou odontologie peuvent entrer directement en 2e année avec un parcours spécifique (Légifrance) ;
> - ceux qui ont validé la 2e ou 3e année du premier cycle de médecine, maïeutique, odontologie ou pharmacie peuvent aussi entrer en 2e année (Légifrance).
>
> À noter : un nouvel arrêté s'applique aux étudiants entrant en formation à compter de septembre 2026 ; ceux qui ont commencé avant restent sous l'ancien régime (arrêté du 31 juillet 2009) (Légifrance).
>
> ## Après le diplôme
>
> Le diplôme d'État d'infirmier est délivré par les universités accréditées, il est enregistré au niveau 6 du cadre national des certifications professionnelles et confère le grade de licence (Légifrance) — ce qui ouvre notamment la porte aux masters.
>
> Pour les spécialisations après le diplôme (infirmier anesthésiste, puériculture, bloc opératoire, praticien avancé, cadre de santé…), je n'ai pas d'information vérifiée dans ma base : je ne peux donc pas te détailler leurs modalités. Regarde plutôt sur l'Onisep ou le site du ministère de la Santé pour ça.
>
> Si tu me dis dans quelle ville (ou zone) tu veux étudier, je peux te chercher les IFSI autour de chez toi avec leurs chiffres de la session 2025 : places, taux d'accès, répartition des admis par bac.
>
> Sources :
> - Légifrance : « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », https://www.legifrance.gouv.fr/loda/id/JORFTEXT000053568913 (relevé le 2026-09-27)

## Q8

### Passe 1

**Message 1** : « Quel master info a la meilleure insertion près de Bordeaux ? »

- Latence : 7.21 s côté client, 7.2 s côté serveur ; coût 0.044143 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : formations_citees, zone_visee
- Vérification (trame done) : 6 chiffres vérifiés, 3 fiches, 0 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : Informatique, Informatique, Informatique
- Appels avec arguments : `chercher_masters` {"domaines": ["info"], "limite": 20, "pres_de": "{\"commune\": \"Bordeaux\", \"rayon_km\": 50}"}; `mettre_a_jour_profil` {"zone_visee": ["Bordeaux"]}; `lire_fiche` {"ids": ["mm:1601877WG3VE", "mm:1603218DH2WG", "mm:1603218DIU47"]}

Appels d'outils (3) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_masters` | je cherche les masters en informatique | 3 | 3 formations trouvées |
| 2 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |
| 3 | `lire_fiche` | je lis 3 fiches | 3 | 3 fiches lues |

Formations désignées (3) :

- `mm:1603218DIU47` INFORMATIQUE - Informatique ; Université de Bordeaux (Talence) ; Master ; domaines : Informatique ; 3 chiffres affichés
- `mm:1601877WG3VE` METHODES INFORMATIQUES APPLIQUEES A LA GESTION DES ENTREPRISES-MIAGE - Sciences du numérique et management ; Université de Bordeaux (Talence) ; Master ; domaines : Informatique ; 3 chiffres affichés
- `mm:1603218DH2WG` INFORMATIQUE - Cryptologie et sécurité informatique ; Université de Bordeaux (Talence) ; Master ; domaines : Informatique ; 3 chiffres affichés

Sources (3) :

- fiche `mm:1603218DIU47` INFORMATIQUE - Informatique : page_publique_monmaster
- fiche `mm:1601877WG3VE` METHODES INFORMATIQUES APPLIQUEES A LA GESTION DES ENTREPRISES-MIAGE - Sciences du numérique et management : page_publique_monmaster
- fiche `mm:1603218DH2WG` INFORMATIQUE - Cryptologie et sécurité informatique : page_publique_monmaster

Réponse complète :

> Je ne peux pas te classer ces masters par insertion : dans ma base, l'insertion professionnelle des masters n'est pas collectée (seul le post-bac est couvert par InserSup/InserJeunes). Aucun taux d'emploi n'est donc publié pour eux ici.
>
> Voici ce que je peux te donner sur les 3 masters informatique autour de Bordeaux (tous à l'Université de Bordeaux, campus de Talence, à 6,3 km) :
>
> - **Master Informatique** : 125 places, 1 655 candidatures à la campagne précédente, taux d'accès de 27 % (campagne précédente, relevé du 2026-09-25)
> - **Master MIAGE – Sciences du numérique et management** : 51 places, 830 candidatures, taux d'accès de 25 % (campagne précédente, relevé du 2026-09-25)
> - **Master Informatique – Cryptologie et sécurité informatique** : 13 places, 697 candidatures, taux d'accès de 13 % (campagne précédente, relevé du 2026-09-25)
>
> Pour l'insertion proprement dite, le plus fiable est l'enquête d'insertion publiée par l'Université de Bordeaux elle-même (souvent 18 ou 30 mois après le diplôme, avec taux d'emploi et salaires par master) — je n'ai pas ces chiffres dans ma base.
>
> Tu es en licence info actuellement, ou tu prépares ton choix plus tôt ?

### Passe 2

**Message 1** : « Quel master info a la meilleure insertion près de Bordeaux ? »

- Latence : 5.6 s côté client, 5.6 s côté serveur ; coût 0.043388 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : formations_citees, zone_visee
- Vérification (trame done) : 6 chiffres vérifiés, 3 fiches, 0 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : Informatique, Informatique, Informatique
- Appels avec arguments : `chercher_masters` {"domaines": ["info"], "limite": 20, "pres_de": "{\"commune\": \"Bordeaux\", \"rayon_km\": 50}"}; `mettre_a_jour_profil` {"zone_visee": ["Bordeaux"]}; `lire_fiche` {"ids": ["mm:1601877WG3VE", "mm:1603218DH2WG", "mm:1603218DIU47"]}

Appels d'outils (3) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_masters` | je cherche les masters en informatique | 3 | 3 formations trouvées |
| 2 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |
| 3 | `lire_fiche` | je lis 3 fiches | 3 | 3 fiches lues |

Formations désignées (3) :

- `mm:1603218DIU47` INFORMATIQUE - Informatique ; Université de Bordeaux (Talence) ; Master ; domaines : Informatique ; 3 chiffres affichés
- `mm:1601877WG3VE` METHODES INFORMATIQUES APPLIQUEES A LA GESTION DES ENTREPRISES-MIAGE - Sciences du numérique et management ; Université de Bordeaux (Talence) ; Master ; domaines : Informatique ; 3 chiffres affichés
- `mm:1603218DH2WG` INFORMATIQUE - Cryptologie et sécurité informatique ; Université de Bordeaux (Talence) ; Master ; domaines : Informatique ; 3 chiffres affichés

Sources (3) :

- fiche `mm:1603218DIU47` INFORMATIQUE - Informatique : page_publique_monmaster
- fiche `mm:1601877WG3VE` METHODES INFORMATIQUES APPLIQUEES A LA GESTION DES ENTREPRISES-MIAGE - Sciences du numérique et management : page_publique_monmaster
- fiche `mm:1603218DH2WG` INFORMATIQUE - Cryptologie et sécurité informatique : page_publique_monmaster

Réponse complète :

> Je ne peux pas te classer ces masters par insertion : pour les masters, le taux d'emploi des diplômés n'est pas publié dans ma base (l'insertion n'est collectée que pour les formations post-bac). Aucun des trois n'a donc de chiffre d'insertion disponible.
>
> Voici quand même les 3 masters informatique trouvés autour de Bordeaux (tous à l'Université de Bordeaux, à Talence, 6,3 km du centre) :
>
> - **Master Informatique** : 125 places (campagne en cours), 1 655 candidatures lors de la campagne précédente, taux d'accès de 27 % (campagne précédente, relevé du 2026-09-25)
> - **Master MIAGE – Sciences du numérique et management** : 51 places (campagne en cours), 830 candidatures lors de la campagne précédente, taux d'accès de 25 % (campagne précédente, relevé du 2026-09-25)
> - **Master Informatique – Cryptologie et sécurité informatique** : 13 places (campagne en cours), 697 candidatures lors de la campagne précédente, taux d'accès de 13 % (campagne précédente, relevé du 2026-09-25)
>
> Rappel : le taux d'accès est la part des candidats qui ont reçu une proposition, jusqu'au rang du dernier appelé — ce n'est pas une probabilité d'être admis pour toi.
>
> Pour l'insertion, tu peux regarder l'enquête de l'université sur ses diplômés ou les fiches détaillées de chaque master sur MonMaster. Tu veux que je te donne plus de détails sur l'une de ces trois formations (alternance, répartition des admis, etc.) ?

### Passe 3

**Message 1** : « Quel master info a la meilleure insertion près de Bordeaux ? »

- Latence : 7.16 s côté client, 7.2 s côté serveur ; coût 0.046445 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : formations_citees, interets, zone_visee
- Vérification (trame done) : 9 chiffres vérifiés, 3 fiches, 0 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `chercher_masters` {"domaines": ["info"], "limite": 20, "pres_de": "{\"commune\": \"Bordeaux\", \"rayon_km\": 50}"}; `mettre_a_jour_profil` {"interets": ["informatique"], "zone_visee": ["Bordeaux"]}; `lire_fiche` {"ids": ["mm:1601877WG3VE", "mm:1603218DH2WG", "mm:1603218DIU47"]}; `chercher_masters` {"domaines": ["info"], "limite": 50, "pres_de": "{\"commune\": \"Bordeaux\", \"rayon_km\": 100}"}

Appels d'outils (4) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_masters` | je cherche les masters en informatique | 3 | 3 formations trouvées |
| 2 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |
| 3 | `lire_fiche` | je lis 3 fiches | 3 | 3 fiches lues |
| 4 | `chercher_masters` | je cherche les masters en informatique | 3 | 3 formations trouvées |

Formations désignées (3) :

- `mm:1601877WG3VE` METHODES INFORMATIQUES APPLIQUEES A LA GESTION DES ENTREPRISES-MIAGE - Sciences du numérique et management ; Université de Bordeaux (Talence) ; Master ; domaines : Informatique ; 3 chiffres affichés
- `mm:1603218DH2WG` INFORMATIQUE - Cryptologie et sécurité informatique ; Université de Bordeaux (Talence) ; Master ; domaines : Informatique ; 3 chiffres affichés
- `mm:1603218DIU47` INFORMATIQUE - Informatique ; Université de Bordeaux (Talence) ; Master ; domaines : Informatique ; 3 chiffres affichés

Sources (3) :

- fiche `mm:1601877WG3VE` METHODES INFORMATIQUES APPLIQUEES A LA GESTION DES ENTREPRISES-MIAGE - Sciences du numérique et management : page_publique_monmaster
- fiche `mm:1603218DH2WG` INFORMATIQUE - Cryptologie et sécurité informatique : page_publique_monmaster
- fiche `mm:1603218DIU47` INFORMATIQUE - Informatique : page_publique_monmaster

Réponse complète :

> Je dois d'abord être honnête avec toi : **je ne peux pas classer ces masters par insertion**, car les données d'insertion des masters ne sont pas collectées dans ma base (l'insertion que je peux lire couvre le post-bac, pas les masters). Aucun taux d'emploi n'est donc publié pour eux.
>
> Ce que je peux te donner, c'est le paysage des masters info autour de Bordeaux. J'en trouve **3 dans un rayon de 100 km** (tous à Talence, Université de Bordeaux) :
>
> | Master | Candidatures (campagne précédente) | Capacité (campagne en cours) | Taux d'accès (campagne précédente) |
> |---|---|---|---|
> | **MIAGE – Sciences du numérique et management** | 830 | 51 places | 25 % |
> | **Informatique – Cryptologie et sécurité informatique** | 697 | 13 places | 13 % |
> | **Informatique – Informatique** | 1655 | 125 places | 27 % |
>
> Rappel : le taux d'accès, c'est la part des candidats qui ont reçu une proposition lors de la campagne précédente — ce n'est pas une probabilité d'être admis pour toi.
>
> Pour l'insertion, deux pistes :
> - les **enquêtes d'insertion publiées par l'université elle-même** (l'Université de Bordeaux publie ses propres enquêtes diplômés) ;
> - si tu hésites entre ces parcours, je peux te lire le détail des fiches (admis, part venant de BUT ou de licence, alternance) pour t'aider à choisir autrement.
>
> Tu es en quel niveau aujourd'hui — tu cherches un master pour après une licence ou un BUT ?

## Q9

### Passe 1

**Message 1** : « Je suis en bac pro, je peux faire un BTS informatique puis continuer ? »

- Latence : 31.4 s côté client, 31.4 s côté serveur ; coût 0.093152 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : formations_citees, interets, statut, voie_bac
- Vérification (trame done) : 13 chiffres vérifiés, 4 fiches, 1 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `mettre_a_jour_profil` {"interets": ["informatique"], "statut": "lyceen", "voie_bac": "professionnelle"}; `chercher_connaissance` {"question": "Un bachelier professionnel peut-il être admis en BTS ?", "theme": "T3"}; `chercher_connaissance` {"question": "Quelles poursuites d'études sont possibles après un BTS ?", "theme": "T5"}; `chercher_formations` {"domaines": ["info"], "limite": 5, "part_bac_pro_min": 20, "session": "2025", "types": ["bts"]}; `chercher_formations` {"domaines": ["info"], "limite": 1, "session": "2025", "types": ["bts"]}; `lire_fiche` {"ids": ["psup:10135", "psup:10231", "psup:10167"]}

Appels d'outils (6) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |
| 2 | `chercher_connaissance` | je cherche dans les procédures officielles : l'admission | 4 | 4 extraits trouvés dans les pages officielles |
| 3 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |
| 4 | `chercher_formations` | je cherche les formations BTS en informatique | 158 | 158 formations trouvées |
| 5 | `chercher_formations` | je cherche encore les formations BTS en informatique | 416 | 416 formations trouvées |
| 6 | `lire_fiche` | je lis 3 fiches | 3 | 3 fiches lues |

Formations désignées (3) :

- `psup:10135` BTS - Services - Services informatiques aux organisations ; Lycée de la Venise Verte (Niort) ; BTS (brevet de technicien supérieur) ; domaines : Informatique ; 3 chiffres affichés
- `psup:10231` BTS - Services - Services informatiques aux organisations ; Lycée Saint Remi (Amiens) ; BTS (brevet de technicien supérieur) ; domaines : Informatique ; 3 chiffres affichés
- `psup:10167` BTS - Services - Services informatiques aux organisations ; Lycée des Métiers Édouard Gand (Amiens) ; BTS (brevet de technicien supérieur) ; domaines : Informatique ; 3 chiffres affichés

Sources (5) :

- fiche `psup:10135` BTS - Services - Services informatiques aux organisations : page_publique_parcoursup, parcoursup_2023, parcoursup_2024, parcoursup_2025, inserjeunes_bts
- fiche `psup:10231` BTS - Services - Services informatiques aux organisations : page_publique_parcoursup, parcoursup_2023, parcoursup_2024, parcoursup_2025, inserjeunes_bts
- fiche `psup:10167` BTS - Services - Services informatiques aux organisations : page_publique_parcoursup, parcoursup_2023, parcoursup_2024, parcoursup_2025, inserjeunes_bts
- fiche `psup:10388` BTS - Services - Services informatiques aux organisations : parcoursup_2025
- procédure : Ministère de l'Enseignement supérieur ; Brevet de technicien supérieur (BTS) | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/brevet-de-technicien-superieur-bts-45915

Réponse complète :

> Oui, tout à fait ! C'est même un parcours classique pour les bacheliers pro.
>
> **Le BTS après un bac pro : c'est prévu.** L'accès au BTS est conditionné à l'obtention du baccalauréat — professionnel, technologique ou général (Ministère de l'Enseignement supérieur). La formation dure en principe deux ans, avec des stages en entreprise, par la voie scolaire ou par apprentissage (Ministère de l'Enseignement supérieur).
>
> **Et oui, tu peux continuer après.** Le BTS s'inscrit dans le système LMD au sein des études menant au grade de licence, et son obtention emporte l'acquisition de 120 crédits européens (Ministère de l'Enseignement supérieur). Après validation de ton parcours, tu peux notamment :
> - être accueilli en licence professionnelle, dont le BUT, dans un domaine de formation compatible avec ton diplôme ;
> - accéder à une classe préparatoire scientifique aux grandes écoles (ATS) ;
> - être admis dans certaines écoles d'ingénieurs, après un concours spécial ou un entretien et/ou un examen du dossier (Ministère de l'Enseignement supérieur).
>
> **Côté chiffres :** je trouve 416 BTS du domaine informatique dans ma base (session 2025). En voici trois, des BTS Services informatiques aux organisations (SIO), avec la part des admis venant de bac pro :
> - Lycée de la Venise Verte, Niort : 24 places ; répartition des admis, bac professionnel : 28 % ; taux d'accès 76 % (session 2025) ; poursuite d'études 45 % (InserJeunes, promotion cumul 2023-2024)
> - Lycée Saint Remi, Amiens : 35 places ; répartition des admis, bac professionnel : 33 % ; taux d'accès 85 % (session 2025) ; poursuite d'études 67 % pour l'option solutions d'infrastructure, systèmes et réseaux, et 55 % pour l'option solutions logicielles et applications métiers (InserJeunes, promotion cumul 2023-2024)
> - Lycée des Métiers Édouard Gand, Amiens : 35 places ; répartition des admis, bac professionnel : 51 % ; taux d'accès 50 % (session 2025) ; poursuite d'études 46 % (InserJeunes, promotion cumul 2023-2024)
>
> Deux précisions pour bien lire ces chiffres : le taux d'accès est la part des candidats qui ont reçu une proposition — ce n'est pas ta probabilité d'être admis. Et la répartition des admis porte sur tous les admis, pas seulement les néo-bacheliers.
>
> Deux questions pour chercher concrètement :
> 1. Quelle est ta spécialité de bac pro (CIEL, Systèmes numériques, autre) ?
> 2. Dans quelle ville ou région cherches-tu ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Brevet de technicien supérieur (BTS) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/brevet-de-technicien-superieur-bts-45915 (relevé le 2026-09-27)

### Passe 2

**Message 1** : « Je suis en bac pro, je peux faire un BTS informatique puis continuer ? »

- Latence : 9.33 s côté client, 9.3 s côté serveur ; coût 0.034327 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets, statut, voie_bac
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 2 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `mettre_a_jour_profil` {"interets": ["informatique"], "statut": "lyceen", "voie_bac": "professionnelle"}; `chercher_connaissance` {"question": "Quelles poursuites d'études sont possibles après un BTS ?", "theme": "T5"}; `chercher_connaissance` {"question": "Un bachelier professionnel peut-il être admis en BTS via Parcoursup ?", "theme": "T3"}

Appels d'outils (3) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |
| 2 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |
| 3 | `chercher_connaissance` | je cherche dans les procédures officielles : l'admission | 4 | 4 extraits trouvés dans les pages officielles |

Formations désignées (0) :

- aucune

Sources (2) :

- procédure : Ministère de l'Enseignement supérieur ; Brevet de technicien supérieur (BTS) | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/brevet-de-technicien-superieur-bts-45915
- procédure : Service-public.fr ; Parcoursup | Service Public https://www.service-public.gouv.fr/particuliers/vosdroits/F23476

Réponse complète :

> Oui, tout à fait ! C'est même un parcours classique pour un bachelier pro.
>
> **Le BTS après un bac pro, c'est possible.** L'accès au BTS est conditionné à l'obtention du baccalauréat, qu'il soit professionnel, technologique ou général (Ministère de l'Enseignement supérieur). Tu candidateras via Parcoursup, comme tous les lycéens qui préparent leur bac (Service-public.fr). Pour l'informatique, le BTS visé est le plus souvent le BTS SIO (Services informatiques aux organisations).
>
> **Et oui, tu peux continuer après le BTS.** Le BTS a une vocation d'insertion professionnelle immédiate, mais la poursuite d'études est possible après validation du parcours (Ministère de l'Enseignement supérieur). Concrètement, tu peux viser :
> - une licence professionnelle ou un BUT dans un domaine compatible avec ton BTS (Ministère de l'Enseignement supérieur) ;
> - une classe préparatoire scientifique aux grandes écoles (ATS) (Ministère de l'Enseignement supérieur) ;
> - certaines écoles d'ingénieurs, après un concours spécial, un entretien et/ou un examen du dossier (Ministère de l'Enseignement supérieur).
>
> Le BTS s'inscrit dans le système LMD et son obtention te donne 120 crédits européens, ce qui facilite justement ces passerelles (Ministère de l'Enseignement supérieur).
>
> Pour te trouver des BTS informatique adaptés à ton profil (certaines formations accueillent une vraie part de bacs pro, d'autres très peu), il me manque deux choses :
>
> 1. Quelle est ta spécialité de bac pro (par exemple CIEL, Systèmes numériques, ou autre) ?
> 2. Dans quelle ville ou région veux-tu étudier ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Brevet de technicien supérieur (BTS) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/brevet-de-technicien-superieur-bts-45915 (relevé le 2026-09-27)
> - Service-public.fr : « Parcoursup | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F23476 (relevé le 2026-09-27)

### Passe 3

**Message 1** : « Je suis en bac pro, je peux faire un BTS informatique puis continuer ? »

- Latence : 14.26 s côté client, 14.3 s côté serveur ; coût 0.042769 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets, statut, voie_bac
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 1 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `mettre_a_jour_profil` {"interets": ["informatique"], "statut": "lyceen", "voie_bac": "professionnelle"}; `chercher_connaissance` {"question": "Un bachelier professionnel peut-il être admis en BTS ?", "theme": "T3"}; `chercher_connaissance` {"question": "Quelles poursuites d'études sont possibles après un BTS ?", "theme": "T5"}; `lister_valeurs` {"champ": "filiere", "types": ["bts"]}

Appels d'outils (4) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |
| 2 | `chercher_connaissance` | je cherche dans les procédures officielles : l'admission | 4 | 4 extraits trouvés dans les pages officielles |
| 3 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |
| 4 | `lister_valeurs` | je regarde les filières | 7 |  |

Formations désignées (0) :

- aucune

Sources (1) :

- procédure : Ministère de l'Enseignement supérieur ; Brevet de technicien supérieur (BTS) | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/brevet-de-technicien-superieur-bts-45915

Réponse complète :

> Oui, c'est tout à fait possible, et c'est même une voie classique après un bac pro. Voici l'essentiel :
>
> **L'accès au BTS avec un bac pro**
> Le BTS est accessible avec le baccalauréat professionnel (comme avec un bac technologique ou général) ; la formation dure en principe deux ans, avec des stages en entreprise (Ministère de l'Enseignement supérieur).
>
> **Les BTS informatique**
> Dans ma base, il existe deux principaux BTS dans ce domaine :
> - **Services informatiques aux organisations** (416 formations en France) ;
> - **Cybersécurité, Informatique et réseaux, ELectronique – Option A : Informatique et réseaux** (296 formations), souvent appelé BTS CIEL.
>
> **Continuer après le BTS**
> Oui, tu peux continuer : le BTS vaut 120 crédits européens et s'inscrit dans le système LMD, ce qui favorise les passerelles (Ministère de l'Enseignement supérieur). Après validation de ton parcours, tu peux notamment (Ministère de l'Enseignement supérieur) :
> - entrer en licence professionnelle ou en BUT, dans un domaine compatible avec ton BTS ;
> - rejoindre certaines écoles d'ingénieurs, via un concours spécial ou un entretien et/ou un examen du dossier ;
> - accéder à une classe préparatoire scientifique aux grandes écoles (ATS).
>
> Donc le schéma « bac pro → BTS → poursuite d'études » fonctionne bien, surtout si tu vises un BTS dans la continuité de ta spécialité.
>
> Pour te proposer des BTS concrets près de chez toi, deux questions :
> 1. Dans quelle ville ou région veux-tu étudier ?
> 2. Quelle est ta spécialité de bac pro (par exemple CIEL, Systèmes numériques, MELEC) ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Brevet de technicien supérieur (BTS) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/brevet-de-technicien-superieur-bts-45915 (relevé le 2026-09-27)

## Q10

### Passe 1

**Message 1** : « Je suis en terminale spé maths et physique, j'aime coder et je ne veux pas faire des études trop longues. »

- Latence : 5.12 s côté client, 5.1 s côté serveur ; coût 0.027725 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets, niveau_actuel, specialites, statut, voie_bac
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 0 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `mettre_a_jour_profil` {"interets": ["coder", "informatique"], "niveau_actuel": "terminale", "specialites": ["mathematiques", "physique_chimie"], "statut": "lyceen", "voie_bac": "generale"}

Appels d'outils (1) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |

Formations désignées (0) :

- aucune

Sources (0) :

- aucune

Réponse complète :

> Bien noté : terminale, spé maths et physique, tu aimes coder, et tu veux des études courtes. Voilà ce qui colle le mieux.
>
> **Les voies courtes vers l'informatique après le bac :**
>
> - **BTS** (2 ans) : le plus court. En informatique, c'est le BTS « Services informatiques aux organisations » (SIO), le plus souvent en lycée. Il mène au travail tout de suite, ou à une poursuite d'études si tu changes d'avis.
> - **BUT** (3 ans) : en IUT, c'est le BUT Informatique. Plus professionnalisant qu'une licence, très bien reconnu par les entreprises, avec possibilité d'alternance. C'est souvent le meilleur compromis « études courtes + débouchés solides ».
> - **Licence** (3 ans) : à l'université, plus théorique, et souvent complétée par un master (2 ans de plus) pour bien s'insérer — donc moins adapté si tu veux rester court.
>
> Les écoles d'ingénieurs post-bac (5 ans) ou les CPGE (2 ans + concours) sont plus longues : je les écarte vu ton critère.
>
> Avec ton profil maths/physique et le goût du code, le **BUT Informatique** est en général la piste la plus naturelle, le **BTS SIO** l'option la plus courte.
>
> Deux questions pour que je te sorte des formations concrètes :
>
> 1. Dans quelle ville ou quelle zone veux-tu étudier (par exemple près de chez toi, ou une région précise) ?
> 2. L'alternance t'intéresse-t-elle, ou tu préfères la voie classique ?

**Message 2** : « Et ensuite, après ça ? »

- Latence : 10.09 s côté client, 10.1 s côté serveur ; coût 0.035869 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets, niveau_actuel, specialites, statut, voie_bac
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 3 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `chercher_connaissance` {"question": "Que peut-on faire après un BUT : poursuite d'études en master ou école d'ingénieurs ?", "theme": "T5"}; `chercher_connaissance` {"question": "Que peut-on faire après un BTS : poursuite d'études et passerelles ?", "theme": "T5"}

Appels d'outils (2) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |
| 2 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les diplômes et concours | 3 | 3 extraits trouvés dans les pages officielles |

Formations désignées (0) :

- aucune

Sources (3) :

- procédure : MonMaster ; Qui peut candidater sur Mon Master ? — La plateforme nationale des masters https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/
- procédure : MonMaster ; La plateforme Mon Master — La plateforme nationale des masters https://information.monmaster.gouv.fr/la-plateforme-mon-master/
- procédure : Ministère de l'Enseignement supérieur ; Brevet de technicien supérieur (BTS) | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/brevet-de-technicien-superieur-bts-45915

Réponse complète :

> Bonne question — c'est justement ce qui distingue les deux voies. Voilà ce qui t'attend après chacune, selon les pages officielles.
>
> **Après un BUT (bac+3) :**
> - **Travailler directement** : c'est un diplôme professionnalisant, pensé pour l'insertion.
> - **Continuer en master** : le BUT confère le grade de licence, donc tu peux candidater en master sur MonMaster comme un titulaire de licence (MonMaster). En informatique, ça ouvre des masters spécialisés (développement, data, cybersécurité…).
> - Une nuance à connaître : si tu n'obtiens aucune réponse positive en master, le dispositif où le recteur doit te proposer trois admissions ne s'applique qu'aux titulaires d'une licence nationale — pas aux titulaires d'un BUT (MonMaster).
>
> **Après un BTS (bac+2) :**
> - **Travailler directement** : le BTS a une vocation d'insertion professionnelle immédiate (Ministère de l'Enseignement supérieur).
> - **Continuer** : c'est possible aussi — classe préparatoire ATS, licence professionnelle ou BUT dans un domaine compatible, ou admission dans certaines écoles d'ingénieurs via un concours spécial, un entretien ou l'examen du dossier (Ministère de l'Enseignement supérieur). Le BTS te donne 120 crédits européens, ce qui facilite les passerelles (Ministère de l'Enseignement supérieur).
>
> En résumé : le BUT te laisse la porte du master grande ouverte, le BTS te laisse surtout des passerelles vers un an de plus (ou une école d'ingénieurs sur dossier). Si tu veux garder un maximum d'options tout en restant court, le BUT est le plus souple.
>
> Pour te sortir des formations concrètes, il me manque toujours :
> 1. Ta ville ou ta zone (près de chez toi, ou une région précise) ?
> 2. L'alternance t'intéresse ?
>
> Sources :
> - MonMaster : « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/ (relevé le 2026-09-27)
> - MonMaster : « La plateforme Mon Master — La plateforme nationale des masters », https://information.monmaster.gouv.fr/la-plateforme-mon-master/ (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « Brevet de technicien supérieur (BTS) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/brevet-de-technicien-superieur-bts-45915 (relevé le 2026-09-27)

**Message 3** : « Ça mène à quels métiers ? »

- Latence : 29.66 s côté client, 29.7 s côté serveur ; coût 0.077163 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : formations_citees, interets, niveau_actuel, specialites, statut, voie_bac
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 2 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `chercher_connaissance` {"question": "Quels métiers et débouchés après un BUT informatique ?", "theme": "T5"}; `chercher_connaissance` {"question": "Quels métiers et débouchés après un BTS Services informatiques aux organisations ?", "theme": "T5"}; `chercher_formations` {"filieres": ["Informatique"], "limite": 3, "tri": "{\"champ\": \"places\", \"sens\": \"desc\"}", "types": ["but"]}; `chercher_formations` {"filieres": ["Services informatiques aux organisations"], "limite": 3, "tri": "{\"champ\": \"places\", \"sens\": \"desc\"}", "types": ["bts"]}; `chercher_connaissance` {"question": "Types d'emplois accessibles au titulaire du BTS Services informatiques aux organisations", "theme": "T5"}; `lire_fiche` {"detail": true, "id": "psup:10175"}

Appels d'outils (6) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 0 | aucune page officielle ne couvre la question |
| 2 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les diplômes et concours | 1 | 1 extrait trouvé dans les pages officielles |
| 3 | `chercher_formations` | je cherche les formations BUT Informatique | 50 | 50 formations trouvées |
| 4 | `chercher_formations` | je cherche les formations BTS Services informatiques aux organisations | 416 | 416 formations trouvées |
| 5 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 2 | 2 extraits trouvés dans les pages officielles |
| 6 | `lire_fiche` | je lis la fiche BUT - Informatique, IUT d'Amiens | 1 | 1 fiche lue |

Formations désignées (0) :

- aucune

Sources (2) :

- procédure : Légifrance ; Arrêté du 29 avril 2019 portant définition et fixant les conditions de délivrance du brevet de technicien supérieur « services informatiques aux organisations », option A : « solutions d'infrastructure, systèmes et réseaux », option B : « solutions logicielles et applications métiers » - Légifrance https://www.legifrance.gouv.fr/loda/id/JORFTEXT000038529532
- procédure : Légifrance ; Arrêté du 25 janvier 2023 portant définition et fixant les conditions de délivrance du brevet de technicien supérieur « Cybersécurité, Informatique et réseaux, Electronique, option A : “Informatique et réseaux”, option B : “Electronique et réseaux” » - Légifrance https://www.legifrance.gouv.fr/loda/id/JORFTEXT000047226070

Réponse complète :

> Voilà ce que disent les textes officiels qui définissent ces diplômes — avec une limite honnête pour le BUT, j'y reviens plus bas.
>
> **BTS SIO (2 ans)** — il a deux options, et l'arrêté qui le définit décrit les activités plutôt que des intitulés de postes :
>
> - **Option A « solutions d'infrastructure, systèmes et réseaux »** : administrer les systèmes et les réseaux, concevoir une solution d'infrastructure, l'installer, la tester, la déployer, puis l'exploiter, dépanner et superviser (Légifrance). C'est la voie des postes autour des réseaux et de l'infrastructure.
> - **Option B « solutions logicielles et applications métiers »** : concevoir et développer des solutions applicatives, assurer leur maintenance corrective ou évolutive, gérer les données (Légifrance). C'est l'option la plus « code » : développer des applications pour les entreprises.
>
> **BTS CIEL, option « Informatique et réseaux » (2 ans)** — un autre BTS du même domaine, « Cybersécurité, informatique et réseaux, électronique ». Son arrêté liste, lui, les emplois accessibles en début de carrière : technicien ou technicienne de maintenance en informatique, installateur de réseaux informatiques, technicien en télécommunications et réseaux d'entreprise, technicien d'exploitation, opérateur en cybersécurité, développeur de solutions de sécurité, intégrateur de solutions de sécurité, développeur en informatique embarquée ou industrielle (Légifrance). Son option B « Électronique et réseaux » mène plutôt à des postes de technicien en électronique (études, tests, câblage, maintenance) (Légifrance). Avec ta spé physique, cette voie pourrait aussi t'intéresser.
>
> **BUT Informatique (3 ans)** — je dois être franc : je n'ai pas dans ma base de liste vérifiée des métiers visés par ce diplôme. Pour la consulter, le mieux est la fiche Onisep du BUT Informatique, ou la fiche Parcoursup d'un IUT précis. En principe, un diplôme un cran au-dessus vise des postes plus qualifiés que les sorties bac+2, mais je ne peux pas t'en citer les intitulés de façon sourcée.
>
> En résumé : si tu veux coder, l'option B du SIO est la plus directe ; le CIEL t'ouvre réseaux et cybersécurité ; le BUT reste la voie la plus large mais je ne peux pas te détailler ses débouchés de façon vérifiée.
>
> Dès que tu me donnes ta ville ou ta zone, je peux te sortir les formations concrètes près de chez toi.
>
> Sources :
> - Légifrance : « Arrêté du 29 avril 2019 portant définition et fixant les conditions de délivrance du brevet de technicien supérieur « services informatiques aux organisations », option A : « solutions d'infrastructure, systèmes et réseaux », option B : « solutions logicielles et applications métiers » - Légifrance », https://www.legifrance.gouv.fr/loda/id/JORFTEXT000038529532 (relevé le 2026-09-27)
> - Légifrance : « Arrêté du 25 janvier 2023 portant définition et fixant les conditions de délivrance du brevet de technicien supérieur « Cybersécurité, Informatique et réseaux, Electronique, option A : “Informatique et réseaux”, option B : “Electronique et réseaux” » - Légifrance », https://www.legifrance.gouv.fr/loda/id/JORFTEXT000047226070 (relevé le 2026-09-27)

### Passe 2

**Message 1** : « Je suis en terminale spé maths et physique, j'aime coder et je ne veux pas faire des études trop longues. »

- Latence : 6.55 s côté client, 6.5 s côté serveur ; coût 0.029233 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : a_eviter, interets, niveau_actuel, specialites, statut, voie_bac
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 0 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `mettre_a_jour_profil` {"a_eviter": ["études longues"], "interets": ["coder", "informatique"], "niveau_actuel": "terminale", "specialites": ["mathematiques", "physique_chimie"], "statut": "lyceen", "voie_bac": "generale"}

Appels d'outils (1) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |

Formations désignées (0) :

- aucune

Sources (0) :

- aucune

Réponse complète :

> Bien noté : terminale, maths-physique, tu aimes coder, et tu veux des études courtes. Bonne nouvelle, l'informatique est un des domaines où les cursus courts mènent bien à l'emploi.
>
> Voici les trois grandes voies qui collent à ton profil :
>
> - **BUT Informatique** (3 ans, en IUT) : la voie la plus concrète, orientée pratique, avec possibilité d'alternance. C'est souvent le choix de prédilection pour un bachelier général qui aime coder sans passer par de longues études.
> - **BTS** (2 ans, le plus souvent en lycée) : le plus court, mais beaucoup d'étudiants enchaînent ensuite avec une licence pro ou une école, donc le parcours complet dépasse souvent 2 ans.
> - **Licence informatique** (3 ans, à l'université) : plus théorique, et qui se poursuit naturellement par un master (2 ans de plus) — donc moins adapté si tu veux vraiment t'arrêter vite.
>
> Avec tes spécialités maths-physique, tu es bien armé pour les trois, et le BUT informatique est typiquement taillé pour ton profil.
>
> Deux questions pour que je te trouve des formations concrètes :
>
> 1. Dans quelle ville ou région veux-tu étudier ?
> 2. L'alternance t'intéresse-t-elle, ou tu préfères la voie classique ?

**Message 2** : « Et ensuite, après ça ? »

- Latence : 10.37 s côté client, 10.4 s côté serveur ; coût 0.039876 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : a_eviter, interets, niveau_actuel, specialites, statut, voie_bac
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 3 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `chercher_connaissance` {"question": "Après un BUT, quelles poursuites d'études sont possibles ? Accès au master, écoles d'ingénieurs ?", "theme": "T5"}; `chercher_connaissance` {"question": "Après un BTS, quelles poursuites d'études sont possibles ?", "theme": "T5"}

Appels d'outils (2) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |
| 2 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |

Formations désignées (0) :

- aucune

Sources (3) :

- procédure : MonMaster ; Qui peut candidater sur Mon Master ? — La plateforme nationale des masters https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/
- procédure : MonMaster ; La plateforme Mon Master — La plateforme nationale des masters https://information.monmaster.gouv.fr/la-plateforme-mon-master/
- procédure : Ministère de l'Enseignement supérieur ; Brevet de technicien supérieur (BTS) | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/brevet-de-technicien-superieur-bts-45915

Réponse complète :

> Voici ce qui t'attend après chacune de ces voies, selon les règles officielles :
>
> **Après un BUT (bac+3)**
> - Le BUT confère le grade de licence, donc tu peux candidater en master (2 ans de plus) si un jour tu veux approfondir (MonMaster).
> - Mais tu peux aussi entrer directement dans la vie active : c'est un diplôme à finalité professionnelle.
> - Petite nuance : si tu es titulaire d'un BUT et non d'une licence nationale, tu ne peux pas utiliser le dispositif de recours auprès du recteur si aucune de tes candidatures en master n'aboutit — ce recours est réservé aux titulaires du diplôme national de licence (MonMaster).
>
> **Après un BTS (bac+2)**
> - Le BTS a une vocation d'insertion professionnelle immédiate, mais la poursuite d'études est possible : classe préparatoire ATS, licence professionnelle ou BUT dans un domaine compatible, ou admission dans certaines écoles d'ingénieurs via un concours spécial, un entretien ou l'examen du dossier (Ministère de l'Enseignement supérieur).
> - Le BTS donne 120 crédits européens et s'inscrit dans le système LMD au sein des études menant au grade de licence, ce qui facilite les passerelles, notamment vers les licences professionnelles et le BUT (Ministère de l'Enseignement supérieur).
>
> **Après une licence (bac+3)**
> - La suite logique est le master (2 ans), via la plateforme MonMaster (MonMaster).
>
> En résumé pour ton profil : le BUT informatique est le meilleur compromis — 3 ans, un diplôme professionnel directement employable, et la porte du master reste ouverte si tu changes d'avis. Le BTS est plus court mais dans les faits beaucoup d'étudiants enchaînent ensuite, donc le parcours total dépasse souvent 2 ans.
>
> Tu ne m'as toujours pas dit où tu veux étudier : tu as une ville ou une région en tête ?
>
> Sources :
> - MonMaster : « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/ (relevé le 2026-09-27)
> - MonMaster : « La plateforme Mon Master — La plateforme nationale des masters », https://information.monmaster.gouv.fr/la-plateforme-mon-master/ (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « Brevet de technicien supérieur (BTS) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/brevet-de-technicien-superieur-bts-45915 (relevé le 2026-09-27)

**Message 3** : « Ça mène à quels métiers ? »

- Latence : 29.71 s côté client, 29.7 s côté serveur ; coût 0.080035 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : a_eviter, formations_citees, interets, niveau_actuel, specialites, statut, voie_bac
- Vérification (trame done) : 0 chiffres vérifiés, 3 fiches, 2 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `chercher_connaissance` {"question": "Quels métiers et débouchés après un BUT informatique, un BTS services informatiques aux organisations et une licence informatique ?", "theme": "T5"}; `chercher_formations` {"filieres": ["Informatique"], "limite": 5, "tri": "{\"champ\": \"places\", \"sens\": \"desc\"}", "types": ["but"]}; `chercher_formations` {"filieres": ["Services informatiques aux organisations"], "limite": 5, "tri": "{\"champ\": \"places\", \"sens\": \"desc\"}", "types": ["bts"]}; `chercher_formations` {"filieres": ["Informatique"], "limite": 5, "tri": "{\"champ\": \"places\", \"sens\": \"desc\"}", "types": ["licence"]}; `chercher_connaissance` {"question": "Quels sont les types d'emplois accessibles avec le BTS Services informatiques aux organisations (SIO) ?", "theme": "T5"}; `lire_fiche` {"ids": ["psup:10902", "psup:29940", "psup:4188"]}

Appels d'outils (6) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |
| 2 | `chercher_formations` | je cherche les formations BUT Informatique | 50 | 50 formations trouvées |
| 3 | `chercher_formations` | je cherche les formations BTS Services informatiques aux organisations | 416 | 416 formations trouvées |
| 4 | `chercher_formations` | je cherche les formations licences Informatique | 81 | 81 formations trouvées |
| 5 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 1 | 1 extrait trouvé dans les pages officielles |
| 6 | `lire_fiche` | je lis 3 fiches | 3 | 3 fiches lues |

Formations désignées (3) :

- `psup:10902` BUT - Informatique ; I.U.T d'Orsay - Université Paris-Saclay (Gif-sur-Yvette) ; BUT (bachelor universitaire de technologie) ; domaines : Informatique ; 3 chiffres affichés
- `psup:29940` BTS - Services - Services informatiques aux organisations ; INSTA (Paris) ; BTS (brevet de technicien supérieur) ; domaines : Informatique ; 3 chiffres affichés
- `psup:4188` Licence - Informatique ; Université Toulouse III - Université Toulouse (Toulouse) ; Licence ; domaines : Informatique ; 3 chiffres affichés

Sources (2) :

- procédure : Ministère de l'Enseignement supérieur ; LP-BUT | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/lp-86602
- procédure : Légifrance ; Arrêté du 25 janvier 2023 portant définition et fixant les conditions de délivrance du brevet de technicien supérieur « Cybersécurité, Informatique et réseaux, Electronique, option A : “Informatique et réseaux”, option B : “Electronique et réseaux” » - Légifrance https://www.legifrance.gouv.fr/loda/id/JORFTEXT000047226070

Réponse complète :

> Voici les métiers visés par chaque voie, d'après les textes officiels que j'ai trouvés :
>
> **BUT informatique (bac+3)**
> La spécialité Informatique du BUT couvre quatre domaines d'activité officiels : réalisation d'applications (conception, développement, validation), déploiement d'applications communicantes et sécurisées, administration, gestion et exploitation des données, et intégration d'applications / management du système d'information (Ministère de l'Enseignement supérieur). En clair, ça recouvre les métiers de développeur d'applications, d'administrateur réseaux et systèmes, d'administrateur de bases de données et d'intégrateur de solutions — des postes directement accessibles après les 3 ans, avec en plus des stages et des mises en situation professionnelle en mode projet intégrées à la formation (Ministère de l'Enseignement supérieur).
>
> **BTS (bac+2)**
> Pour le BTS SIO précisément, je n'ai pas la liste officielle des emplois dans ma base. En revanche, pour le BTS CIEL (Cybersécurité, Informatique et réseaux, Électronique), autre BTS du même domaine, les emplois visés en début de carrière sont : technicien de maintenance de réseaux, technicien en télécommunications et réseaux d'entreprise, développeur de solutions de sécurité, intégrateur de solutions de sécurité, opérateur en cybersécurité, technicien d'exploitation, technicien de maintenance en informatique, installateur de réseaux informatiques, développeur en informatique embarquée ou industrielle (Légifrance). Ça donne l'idée : des postes de technicien, souvent plus orientés réseaux et exploitation que développement pur.
>
> **Licence (bac+3)**
> Je n'ai pas de liste vérifiée des métiers après une licence informatique dans ma base. Sa logique est surtout de continuer vers le master, ce qui allonge le parcours — donc moins dans ton critère.
>
> **Et l'insertion, en vrai ?**
> J'ai lu les fiches de trois formations représentatives : le BUT Informatique d'Orsay, le BTS SIO de l'INSTA à Paris et la licence informatique de Toulouse III. Sur les trois, le taux d'emploi des diplômés n'est pas publié : pour le BUT d'Orsay, InserSup ne diffuse aucun taux car la promotion 2024 ne comptait que 10 sortants ; pour le BTS de l'INSTA, InserJeunes ne publie pas ce BTS pour ce lycée ; pour la licence de Toulouse, l'établissement n'est pas identifié dans la cartographie Parcoursup. Ce n'est pas un mauvais signe : c'est simplement non publié, le plus souvent pour des raisons d'effectif.
>
> Pour résumer : si tu veux coder et travailler vite, le BUT informatique mène directement aux métiers du développement et de l'administration système, sans obligation de continuer.
>
> Il me manque toujours ta ville ou ta région pour te proposer des formations concrètes : tu as une idée ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « LP-BUT | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/lp-86602 (relevé le 2026-09-27)
> - Légifrance : « Arrêté du 25 janvier 2023 portant définition et fixant les conditions de délivrance du brevet de technicien supérieur « Cybersécurité, Informatique et réseaux, Electronique, option A : “Informatique et réseaux”, option B : “Electronique et réseaux” » - Légifrance », https://www.legifrance.gouv.fr/loda/id/JORFTEXT000047226070 (relevé le 2026-09-27)

### Passe 3

**Message 1** : « Je suis en terminale spé maths et physique, j'aime coder et je ne veux pas faire des études trop longues. »

- Latence : 6.67 s côté client, 6.7 s côté serveur ; coût 0.030318 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : a_eviter, interets, niveau_actuel, specialites, statut, voie_bac
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 0 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `mettre_a_jour_profil` {"a_eviter": ["études trop longues"], "interets": ["informatique", "coder"], "niveau_actuel": "terminale", "specialites": ["mathematiques", "physique_chimie"], "statut": "lyceen", "voie_bac": "generale"}

Appels d'outils (1) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |

Formations désignées (0) :

- aucune

Sources (0) :

- aucune

Réponse complète :

> Bien noté : terminale maths-physique, tu aimes coder, et tu veux des études courtes. Avec ce profil, les voies courtes qui collent le mieux sont :
>
> - **BTS** (2 ans, le plus souvent en lycée) : par exemple BTS SIO (Services informatiques aux organisations), orienté développement ou réseaux. C'est la sortie la plus rapide, avec possibilité de continuer ensuite si tu changes d'avis.
> - **BUT** (3 ans, en IUT) : le BUT Informatique est la voie courte la plus complète pour coder — développement web, applications, bases de données, réseaux. Il débouche directement sur l'emploi, ou sur une école d'ingénieurs ou une licence pro si tu veux pousser.
> - Les écoles d'ingénieurs avec prépa intégrée (5 ans) ou la licence + master (5 ans) existent aussi, mais c'est plus long que ce que tu cherches.
>
> Pour te sortir une liste concrète de formations avec leurs chiffres (places, taux d'accès, sélectivité), il me manque deux choses :
>
> 1. Dans quelle ville ou région veux-tu étudier (ou jusqu'où es-tu prêt à t'éloigner de chez toi) ?
> 2. L'alternance, tu en penses quoi (tu en veux une, ou peu importe) ?

**Message 2** : « Et ensuite, après ça ? »

- Latence : 12.06 s côté client, 12.1 s côté serveur ; coût 0.03842 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : a_eviter, interets, niveau_actuel, specialites, statut, voie_bac
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 2 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `chercher_connaissance` {"question": "Quelles poursuites d'études sont possibles après un BUT ou un BTS ?", "theme": "T5"}; `chercher_connaissance` {"question": "Peut-on entrer en école d'ingénieurs après un BUT ou un BTS, en admission parallèle ?", "theme": "T5"}

Appels d'outils (2) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |
| 2 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les diplômes et concours | 4 | 4 extraits trouvés dans les pages officielles |

Formations désignées (0) :

- aucune

Sources (2) :

- procédure : Ministère de l'Enseignement supérieur ; Brevet de technicien supérieur (BTS) | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/brevet-de-technicien-superieur-bts-45915
- procédure : Ministère de l'Enseignement supérieur ; LP-BUT | enseignementsup-recherche.gouv.fr https://www.enseignementsup-recherche.gouv.fr/fr/lp-86602

Réponse complète :

> Bonne question — c'est justement l'intérêt de ces voies courtes : tu peux t'arrêter à chaque palier, ou continuer si tu te sens à l'aise.
>
> **Après un BTS (2 ans)**
> - Le BTS vise l'insertion professionnelle immédiate, mais la poursuite d'études est possible : une classe préparatoire ATS (adaptée aux titulaires de BTS), une licence professionnelle dont le BUT dans un domaine compatible, ou certaines écoles d'ingénieurs via un concours spécial, un entretien ou un examen de dossier (Ministère de l'Enseignement supérieur).
> - Le BTS te donne 120 crédits européens (ECTS), ce qui facilite les passerelles (Ministère de l'Enseignement supérieur).
>
> **Après un BUT (3 ans)**
> - Le BUT, c'est 180 ECTS et il confère le grade de licence (Ministère de l'Enseignement supérieur). Concrètement : tu peux travailler directement, ou viser un master (2 ans après la licence). Des passerelles existent aussi avec les licences et autres formations du premier cycle (Ministère de l'Enseignement supérieur).
> - Pour l'entrée en école d'ingénieurs après un BUT, je n'ai pas de section vérifiée sous la main : c'est à vérifier directement auprès des écoles qui t'intéressent.
>
> En résumé : BTS = tu sors à bac+2, BUT = tu sors à bac+3, et dans les deux cas la porte reste ouverte si tu veux monter d'un cran. C'est un escalier, pas un couloir.
>
> Pour te sortir la liste des BUT et BTS informatique près de chez toi avec leurs chiffres : dans quelle ville ou région veux-tu étudier, et l'alternance tu en penses quoi ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Brevet de technicien supérieur (BTS) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/brevet-de-technicien-superieur-bts-45915 (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « LP-BUT | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/lp-86602 (relevé le 2026-09-27)

**Message 3** : « Ça mène à quels métiers ? »

- Latence : 9.85 s côté client, 9.8 s côté serveur ; coût 0.048659 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : a_eviter, interets, niveau_actuel, specialites, statut, voie_bac
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 1 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False ; phrases retirées 0
- Suites nommées dans la réponse : aucune
- Appels avec arguments : `chercher_connaissance` {"question": "Quels métiers et débouchés après un BUT informatique et un BTS SIO ?", "theme": "T5"}; `chercher_connaissance` {"question": "BTS SIO services informatiques aux organisations : types d'emplois accessibles en début de carrière", "theme": "T5"}; `chercher_connaissance` {"question": "BUT informatique : métiers visés et débouchés professionnels", "theme": "T5"}

Appels d'outils (3) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `chercher_connaissance` | je cherche dans les procédures officielles : les diplômes et concours | 1 | 1 extrait trouvé dans les pages officielles |
| 2 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les diplômes et concours | 0 | aucune page officielle ne couvre la question |
| 3 | `chercher_connaissance` | je cherche encore dans les procédures officielles : les diplômes et concours | 0 | aucune page officielle ne couvre la question |

Formations désignées (0) :

- aucune

Sources (1) :

- procédure : Légifrance ; Arrêté du 25 janvier 2023 portant définition et fixant les conditions de délivrance du brevet de technicien supérieur « Cybersécurité, Informatique et réseaux, Electronique, option A : “Informatique et réseaux”, option B : “Electronique et réseaux” » - Légifrance https://www.legifrance.gouv.fr/loda/id/JORFTEXT000047226070

Réponse complète :

> Pour les métiers, j'ai une liste officielle pour un des diplômes, mais pas pour tous — je te dis ce que j'ai vérifié :
>
> **BTS CIEL, option A « Informatique et réseaux »** — les emplois visés en début de carrière sont notamment : technicien ou technicienne de maintenance en informatique, technicien ou technicienne en télécommunications et réseaux d'entreprise, développeur ou développeuse des solutions de sécurité, intégrateur ou intégratrice de solutions de sécurité, opérateur ou opératrice en cybersécurité, développeur ou développeuse en informatique embarquée ou industrielle, installateur ou installatrice de réseaux informatiques (Légifrance).
>
> **BTS SIO et BUT Informatique** — je n'ai pas de section vérifiée sur les métiers précis de ces deux diplômes dans mon corpus. Pour la liste exacte, le mieux est la fiche de la formation sur Parcoursup ou la fiche diplôme sur l'Onisep : elles détaillent les métiers visés. Ce que je peux te dire sans risque, c'est le niveau : ce sont des diplômes de technicien supérieur, donc tu commences en poste de technicien ou développeur junior, avec de la vraie responsabilité technique dès le départ.
>
> Et si tu veux, je peux te sortir les chiffres concrets (places, taux d'accès) des BUT et BTS informatique de ta zone — il me faut juste ta ville ou ta région. Tu es où ?
>
> Sources :
> - Légifrance : « Arrêté du 25 janvier 2023 portant définition et fixant les conditions de délivrance du brevet de technicien supérieur « Cybersécurité, Informatique et réseaux, Electronique, option A : “Informatique et réseaux”, option B : “Electronique et réseaux” » - Légifrance », https://www.legifrance.gouv.fr/loda/id/JORFTEXT000047226070 (relevé le 2026-09-27)
