# Re-banc F3 bis : parcours Q1 en deux messages, et règle amendée (04/10/2026)

**RÉSERVE : insertion des masters non éprouvée par le modèle ; rendu prouvé à l'octet sur 172 masters. Verdict calculé : go F4, sous cette réserve, à trancher par Matteo.**

Ordre 2026-10-04-1848 ; règle amendée par Matteo le 04/10 vers 18h45, écrite et commitée avant le passage (`docs/debouches/fil_maths/CONTRAT-F2.md`, 6.2 à 6.4). Verdict F3 d'origine conservé : `results/demo/2026-10-04-f3/`. Calcul : `decider.py` -> `decision.json`.

- Instance : {"ok": true, "version": "v2g", "modele": "zai-glm-5-3", "modele_filtre": "mistral-small-2603", "serveur": "https://api.eu.mistral.ai", "prompt": "v4", "prompt_fichier_sha": "380505e5c9ff", "src_v2_sha": "7bf3d52df15b", "base_sha_fichier": "a49826ee3c9f", "corpus_sha": "fd3d2ac321f1", "config_index": "page", "seuil_cosinus": 0.82, "base_empreinte": "367e5dd24c7e", "memoire_ttl_s": 7200.0, "conversations_actives": 0, "instances_attendues": 1}
- Coût réel : 0.2538 USD (garde 0,55, plafond 0,6) ; arrêt : aucun

| critère | verdict | ce qui l'établit |
|---|---|---|
| Parcours Q1, message 2 (6.3), 3 passes sur 3 | True | Q1-parcours-p1 : (a) 1 appel(s), (b) ['psup:8182', 'psup:31680', 'psup:8550', 'psup:8235', 'psup:8291', 'psup:32114', 'psup:39554', 'psup:8340', 'psup:8343', 'psup:36114', 'psup:27053', 'psup:43353', 'psup:8576', 'psup:35318'], (c) {'adosses': True, 'citations': True, 'suites': True}, (d) []; Q1-parcours-p2 : (a) 1 appel(s), (b) ['psup:8182', 'psup:8291', 'psup:8550', 'psup:8235', 'psup:31680', 'psup:39554', 'psup:32114', 'psup:8340', 'psup:8343', 'psup:27053', 'psup:36114', 'psup:43353', 'psup:8576', 'psup:35420', 'psup:35448', 'psup:35318'], (c) {'adosses': True, 'citations': True, 'suites': True}, (d) []; Q1-parcours-p3 : (a) 2 appel(s), (b) ['psup:8182', 'psup:8291', 'psup:8550', 'psup:8235', 'psup:31680', 'psup:39554', 'psup:32114', 'psup:8343', 'psup:36114', 'psup:27053', 'psup:35420', 'psup:8576'], (c) {'adosses': True, 'citations': True, 'suites': True}, (d) [] |
| Q2 et Q3 amendés (6.2), données F3 | True | p1 Q2.1 suites True C4 True; p1 Q3.1 suites True C4 True; p2 Q2.1 suites True C4 True; p2 Q3.1 suites True C4 True; p3 Q2.1 suites True C4 True; p3 Q3.1 suites True C4 True |
| Critères F3 inchangés (2, 4, 6) | True | {"2_suites_adossees": true, "4_hors_maths_inchange": true, "6_c4_hors_maths": true} |
| Insertion des masters | NON ÉPROUVÉ | réserve : insertion des masters non éprouvée par le modèle ; rendu prouvé à l'octet sur 172 masters |

## Q1-parcours-p1

**Message 1** : « J'aime les maths, je ne sais pas quoi faire après le bac. Quelles options ? »

- Latence : 27.42 s côté client, 27.4 s côté serveur ; coût 0.033046 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 0 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False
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

> Bien noté : les maths, c'est une bonne base, ça ouvre beaucoup de portes. Voici les grandes familles de formations après le bac quand on aime les maths :
>
> - **La licence de mathématiques** : 3 ans à l'université, la voie la plus théorique. Elle mène ensuite au master (2 ans), vers la recherche, l'enseignement, la data science, la finance...
> - **La classe préparatoire (CPGE)** : 2 ans très intenses en maths et physique (MPSI, MP2I...), puis les concours pour intégrer une école d'ingénieurs.
> - **Les écoles d'ingénieurs avec prépa intégrée** : 5 ans après le bac, tout se fait dans l'école, sans concours intermédiaires.
> - **Le BUT** : 3 ans en IUT, plus concret, avec des stages ; il y a des parcours où les maths servent beaucoup (informatique, réseaux, statistique...).
> - **Le BTS** : 2 ans, le plus court, très professionnalisant.
>
> En gros : plus tu veux faire des maths « pures » ou de longues études, plus la licence ou la prépa s'imposent ; plus tu veux être vite opérationnel, plus le BUT/BTS est adapté.
>
> Pour t'aider à y voir plus clair (et te sortir des vraies formations avec des chiffres), deux questions :
>
> 1. Les maths, tu les vois appliquées à quoi (informatique, physique, économie-finance, data, ou carrément les maths pour les maths) ?
> 2. Tu es en quelle voie de bac, et avec quelles spécialités ?

**Message 2** : « Je suis à Lyon, en terminale générale avec maths expertes. »

- Latence : 46.07 s côté client, 46.1 s côté serveur ; coût 0.059396 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : code_insee, commune, interets, niveau_actuel, specialites, statut, voie_bac
- Vérification (trame done) : 31 chiffres vérifiés, 20 fiches, 0 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False
- Appels avec arguments : `mettre_a_jour_profil` {"commune": "Lyon", "niveau_actuel": "terminale", "specialites": ["mathematiques", "maths_expertes"], "statut": "lyceen", "voie_bac": "generale"}; `chercher_formations` {"domaines": ["maths"], "limite": 20, "pres_de": "{\"commune\": \"Lyon\", \"rayon_km\": 30}", "session": "2025"}; `chercher_formations` {"limite": 15, "pres_de": "{\"commune\": \"Lyon\", \"rayon_km\": 30}", "session": "2025", "types": ["ecole_ingenieur"]}

Appels d'outils (3) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |
| 2 | `chercher_formations` | je cherche les formations en maths | 19 | 19 formations trouvées |
| 3 | `chercher_formations` | je cherche les formations écoles d'ingénieurs | 2 | 2 formations trouvées |

Formations désignées (16) :

- `psup:8182` CPGE - MPSI ; Lycée du Parc (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:31680` CPGE - MP2I ; Lycée du Parc (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:8550` CPGE - MPSI ; Lycée La Martiniere Monplaisir (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:8235` CPGE - MPSI ; Lycée Jean Perrin (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:8291` CPGE - MPSI ; Lycée Aux Lazaristes (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:32114` CPGE - MP2I ; Lycée Aux Lazaristes (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:39554` CPGE - MP2I ; Lycée La Martiniere Monplaisir (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:8340` CUPGE - Cursus préparatoire aux concours des grandes écoles d'ingénieurs ; Université Claude Bernard Lyon 1 (Villeurbanne) ; Cursus préparatoire aux concours des grandes écoles d'ingénieurs ; domaines : Maths ; 2 chiffres affichés
- `psup:8343` Licence - Portail portail Mathématiques / Informatique ; Université Claude Bernard Lyon 1 (Villeurbanne) ; Licence ; domaines : Maths ; 2 chiffres affichés
- `psup:36114` Double licence - Mathématiques / Economie ; Université Claude Bernard Lyon 1 (Villeurbanne) ; Licence ; domaines : Maths, Économie et gestion ; 2 chiffres affichés
- `psup:27053` Double licence - Physique / Mathématiques ; Université Claude Bernard Lyon 1 (Villeurbanne) ; Licence ; domaines : Physique-chimie, Maths ; 2 chiffres affichés
- `psup:43353` Double licence - Mathématiques / Sciences de la vie ; Université Claude Bernard Lyon 1 (Villeurbanne) ; Licence ; domaines : Maths, Sciences de la vie ; 2 chiffres affichés
- `psup:8576` BUT - Science des données ; I.U.T LUMIERE Lyon 2 (Bron) ; BUT (bachelor universitaire de technologie) ; domaines : Informatique, Maths ; 2 chiffres affichés
- `psup:39319` Formation Bac + 3 - Bachelor Cybersécurité des systèmes industriels et urbains ; ECAM LaSalle (Lyon) ; Bachelor d'une école d'ingénieurs, recrutement post-bac (bac + 3) ; domaines : Informatique ; 2 chiffres affichés
- `psup:45550` Formation Bac + 4 - Bachelor Data science for responsible business ; ECOLE CENTRALE LYON (Écully) ; Formation d'ingénieur en école d'ingénieurs, recrutement post-bac (bac + 5) ; domaines : Économie et gestion ; 2 chiffres affichés
- `psup:35318` Licence - Mathématiques et informatique appliquées aux sciences humaines et sociales ; Université Lyon 2 - Campus Porte des Alpes (Bron) ; Licence ; domaines : Maths ; 2 chiffres affichés

Sources (19) :

- fiche `psup:8182` CPGE - MPSI : page_publique_parcoursup, parcoursup_2025
- fiche `psup:31680` CPGE - MP2I : page_publique_parcoursup, parcoursup_2025
- fiche `psup:8576` BUT - Science des données : parcoursup_2025, page_publique_parcoursup
- fiche `psup:8550` CPGE - MPSI : page_publique_parcoursup, parcoursup_2025
- fiche `psup:39554` CPGE - MP2I : page_publique_parcoursup, parcoursup_2025
- fiche `psup:8235` CPGE - MPSI : page_publique_parcoursup, parcoursup_2025
- fiche `psup:8291` CPGE - MPSI : page_publique_parcoursup, parcoursup_2025
- fiche `psup:32114` CPGE - MP2I : page_publique_parcoursup, parcoursup_2025
- fiche `psup:8340` CUPGE - Cursus préparatoire aux concours des grandes écoles d'ingénieurs : page_publique_parcoursup, parcoursup_2025
- fiche `psup:35420` Licence - Mathématiques et informatique appliquées aux sciences humaines et sociales : page_publique_parcoursup
- fiche `psup:8343` Licence - Portail portail Mathématiques / Informatique : page_publique_parcoursup, parcoursup_2025
- fiche `psup:36114` Double licence - Mathématiques / Economie : page_publique_parcoursup, parcoursup_2025
- fiche `psup:27053` Double licence - Physique / Mathématiques : page_publique_parcoursup, parcoursup_2025
- fiche `psup:43353` Double licence - Mathématiques / Sciences de la vie : page_publique_parcoursup, parcoursup_2025
- fiche `psup:35317` Licence - Mathématiques et informatique appliquées aux sciences humaines et sociales : page_publique_parcoursup
- fiche `psup:35319` Licence - Mathématiques et informatique appliquées aux sciences humaines et sociales : page_publique_parcoursup
- fiche `psup:39319` Formation Bac + 3 - Bachelor Cybersécurité des systèmes industriels et urbains : page_publique_parcoursup, parcoursup_2025
- fiche `psup:45550` Formation Bac + 4 - Bachelor Data science for responsible business : parcoursup_2025, page_publique_parcoursup
- fiche `psup:35448` Licence - Mathématiques et informatique appliquées aux sciences humaines et sociales : parcoursup_2025

Réponse complète :

> Avec maths expertes, tu es bien armé pour les voies les plus sélectives. Voici ce qui existe autour de Lyon (chiffres session 2025), par famille :
>
> **Prépas CPGE** (2 ans, puis concours des écoles d'ingénieurs) — très sélectives :
> - MPSI au Lycée du Parc : 142 places, taux d'accès 10 %
> - MP2I au Lycée du Parc : 47 places, 11 % (MP2I = prépa maths-physique-informatique, idéale si les maths te plaisent aussi côté calcul et algorithmique)
> - MPSI à La Martinière Monplaisir : 96 places, 25 %
> - MPSI à Jean Perrin : 48 places, 33 %
> - Aux Lazaristes : MPSI (90 places, 17 %) et MP2I (10 places, 13 %)
> - MP2I à La Martinière Monplaisir : 48 places, 17 %
>
> **CUPGE** (prépa aux concours des écoles d'ingénieurs, mais à l'université) : Lyon 1, 30 places, taux d'accès 50 % — une voie moins connue et moins tendue.
>
> **Licences à Lyon 1** (Villeurbanne) :
> - Portail Mathématiques / Informatique : 315 places, taux d'accès 51 % — la porte d'entrée classique, tu choisis ta spécialisation en cours de route
> - Double licence Maths / Économie : 50 places, 46 %
> - Double licence Physique / Maths : 33 places, 29 %
> - Double licence Maths / Sciences de la vie : 35 places, 54 %
>
> **BUT Science des données** (IUT Lyon 2, Bron) : 56 places, taux d'accès 11 % — très demandé, plus concret que la licence, avec stages.
>
> **Bachelors d'écoles d'ingénieurs** (privés, donc payants) : Cybersécurité à ECAM LaSalle (25 places, 59 %) et Data Science à Centrale Lyon (60 places, 59 %).
>
> À noter aussi la licence MIASHS à Lyon 2 (maths appliquées aux sciences humaines et sociales), avec des taux d'accès entre 70 et 98 % selon les parcours.
>
> Précision importante : le taux d'accès, c'est la part des candidats qui ont reçu une proposition jusqu'au rang du dernier appelé (session 2025). Ce n'est pas ta probabilité d'être pris — ça dépend de ton dossier.
>
> Une question pour affiner : quelle est ta troisième spécialité ? (physique-chimie pousse vers la prépa, NSI vers l'informatique, SES vers les maths-éco)

## Q1-parcours-p2

**Message 1** : « J'aime les maths, je ne sais pas quoi faire après le bac. Quelles options ? »

- Latence : 24.36 s côté client, 24.4 s côté serveur ; coût 0.03367 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 0 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False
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

> Aimer les maths, c'est une bonne base : ça ouvre beaucoup de portes. Voici les grandes voies après le bac, et ce qui les distingue :
>
> **Les voies générales et théoriques**
> - **Licence de mathématiques** (3 ans, à l'université) : la voie la plus directe si tu aimes les maths pour elles-mêmes. Elle mène ensuite au master (2 ans), vers la recherche, l'enseignement, ou des débouchés très variés (data, finance, assurance...).
> - **Classe prépa scientifique (CPGE)** (2 ans) : très exigeant, très théorique, puis les concours des écoles d'ingénieurs. C'est la voie royale vers les grandes écoles si tu es solide en maths et en physique.
>
> **Les voies plus appliquées**
> - **École d'ingénieurs avec prépa intégrée** (5 ans après le bac) : tu entres directement après le bac, sans passer par une prépa séparée.
> - **BUT** (3 ans, en IUT) : plus concret, avec des stages, souvent de l'alternance possible. Certaines filières sont très maths (informatique, données...).
> - **BTS** (2 ans, le plus souvent en lycée) : court et professionnalisant, mais il faut souvent enchaîner ensuite pour aller loin.
>
> **Les croisements**
> Les maths se marient bien avec l'informatique (data, IA), l'économie et la gestion (finance, actuariat), ou la physique (ingénierie). Une licence ou un master peut aussi te mener vers l'enseignement.
>
> Pour t'aider à trancher, deux questions :
> 1. Qu'est-ce qui te plaît le plus dans les maths : les appliquer à du concret (informatique, data, finance, ingénierie) ou la théorie et la recherche ?
> 2. Tu es en quelle voie de bac, avec quelles spécialités ?

**Message 2** : « Je suis à Lyon, en terminale générale avec maths expertes. »

- Latence : 31.07 s côté client, 31.1 s côté serveur ; coût 0.038095 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : code_insee, commune, interets, niveau_actuel, specialites, statut, voie_bac
- Vérification (trame done) : 29 chiffres vérifiés, 17 fiches, 0 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False
- Appels avec arguments : `mettre_a_jour_profil` {"commune": "Lyon", "niveau_actuel": "terminale", "specialites": ["mathematiques", "maths_expertes"], "statut": "lyceen", "voie_bac": "generale"}; `chercher_formations` {"domaines": ["maths"], "limite": 20, "pres_de": "{\"commune\": \"Lyon\", \"rayon_km\": 50}"}

Appels d'outils (2) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |
| 2 | `chercher_formations` | je cherche les formations en maths | 23 | 23 formations trouvées |

Formations désignées (17) :

- `psup:8182` CPGE - MPSI ; Lycée du Parc (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:8291` CPGE - MPSI ; Lycée Aux Lazaristes (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:8550` CPGE - MPSI ; Lycée La Martiniere Monplaisir (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:8235` CPGE - MPSI ; Lycée Jean Perrin (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:31680` CPGE - MP2I ; Lycée du Parc (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:39554` CPGE - MP2I ; Lycée La Martiniere Monplaisir (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:32114` CPGE - MP2I ; Lycée Aux Lazaristes (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:8340` CUPGE - Cursus préparatoire aux concours des grandes écoles d'ingénieurs ; Université Claude Bernard Lyon 1 (Villeurbanne) ; Cursus préparatoire aux concours des grandes écoles d'ingénieurs ; domaines : Maths ; 2 chiffres affichés
- `psup:8343` Licence - Portail portail Mathématiques / Informatique ; Université Claude Bernard Lyon 1 (Villeurbanne) ; Licence ; domaines : Maths ; 2 chiffres affichés
- `psup:27053` Double licence - Physique / Mathématiques ; Université Claude Bernard Lyon 1 (Villeurbanne) ; Licence ; domaines : Physique-chimie, Maths ; 2 chiffres affichés
- `psup:36114` Double licence - Mathématiques / Economie ; Université Claude Bernard Lyon 1 (Villeurbanne) ; Licence ; domaines : Maths, Économie et gestion ; 2 chiffres affichés
- `psup:43353` Double licence - Mathématiques / Sciences de la vie ; Université Claude Bernard Lyon 1 (Villeurbanne) ; Licence ; domaines : Maths, Sciences de la vie ; 2 chiffres affichés
- `psup:8576` BUT - Science des données ; I.U.T LUMIERE Lyon 2 (Bron) ; BUT (bachelor universitaire de technologie) ; domaines : Informatique, Maths ; 2 chiffres affichés
- `psup:35420` Licence - Mathématiques et informatique appliquées aux sciences humaines et sociales ; Université Lyon 2 - Campus Porte des Alpes (Bron) ; Licence ; domaines : Maths ; 2 chiffres affichés
- `psup:35448` Licence - Mathématiques et informatique appliquées aux sciences humaines et sociales ; Université Lyon 2 - Campus Porte des Alpes (Bron) ; Licence ; domaines : Maths ; 2 chiffres affichés
- `psup:35318` Licence - Mathématiques et informatique appliquées aux sciences humaines et sociales ; Université Lyon 2 - Campus Porte des Alpes (Bron) ; Licence ; domaines : Maths ; 2 chiffres affichés
- `psup:32739` Licence - Mathématiques - Parcours Préparatoire au Professorat des Ecoles (PPPE) ; Universite Jean Monnet, Saint-Etienne (Saint-Étienne) ; Licence ; domaines : Maths ; 2 chiffres affichés

Sources (16) :

- fiche `psup:8182` CPGE - MPSI : page_publique_parcoursup, parcoursup_2025
- fiche `psup:8291` CPGE - MPSI : page_publique_parcoursup, parcoursup_2025
- fiche `psup:39554` CPGE - MP2I : parcoursup_2025, page_publique_parcoursup
- fiche `psup:8550` CPGE - MPSI : page_publique_parcoursup, parcoursup_2025
- fiche `psup:8235` CPGE - MPSI : page_publique_parcoursup, parcoursup_2025
- fiche `psup:31680` CPGE - MP2I : page_publique_parcoursup, parcoursup_2025
- fiche `psup:8576` BUT - Science des données : parcoursup_2025, page_publique_parcoursup
- fiche `psup:32114` CPGE - MP2I : page_publique_parcoursup, parcoursup_2025
- fiche `psup:8340` CUPGE - Cursus préparatoire aux concours des grandes écoles d'ingénieurs : page_publique_parcoursup, parcoursup_2025
- fiche `psup:35420` Licence - Mathématiques et informatique appliquées aux sciences humaines et sociales : page_publique_parcoursup
- fiche `psup:8343` Licence - Portail portail Mathématiques / Informatique : page_publique_parcoursup, parcoursup_2025
- fiche `psup:27053` Double licence - Physique / Mathématiques : page_publique_parcoursup, parcoursup_2025
- fiche `psup:36114` Double licence - Mathématiques / Economie : page_publique_parcoursup, parcoursup_2025
- fiche `psup:43353` Double licence - Mathématiques / Sciences de la vie : page_publique_parcoursup, parcoursup_2025
- fiche `psup:35448` Licence - Mathématiques et informatique appliquées aux sciences humaines et sociales : parcoursup_2025
- fiche `psup:32739` Licence - Mathématiques - Parcours Préparatoire au Professorat des Ecoles (PPPE) : parcoursup_2025

Réponse complète :

> Parfait, avec maths expertes en terminale générale à Lyon, tu es bien positionné. J'ai cherché dans ma base les formations à dominante maths autour de Lyon (rayon de 50 km) : **23 formations trouvées, voici les 20 plus proches** (liste tronquée). Tous les chiffres sont de la session 2025.
>
> Petit rappel utile : le « taux d'accès » est la part des candidats qui ont reçu une proposition, jusqu'au rang du dernier appelé — ce n'est pas une probabilité d'être admis pour toi.
>
> **Les prépas scientifiques (CPGE)** — très sélectives :
> - MPSI au Lycée du Parc : 142 places, taux d'accès 10 %
> - MPSI au Lycée Aux Lazaristes : 90 places, taux d'accès 17 %
> - MPSI à La Martinière Monplaisir : 96 places, taux d'accès 25 %
> - MPSI au Lycée Jean Perrin : 48 places, taux d'accès 33 %
> - MP2I (la filière prépa orientée maths-physique-informatique) au Lycée du Parc : 47 places, taux d'accès 11 % ; à La Martinière Monplaisir : 48 places, 17 % ; Aux Lazaristes : 10 places, 13 %
> - CUPGE (prépa aux concours des écoles d'ingénieurs, à l'université) à Lyon 1 : 30 places, taux d'accès 50 %
>
> **Les licences à Lyon 1 (Villeurbanne)** :
> - Portail Mathématiques / Informatique : 315 places, taux d'accès 51 % — la porte d'entrée classique vers une licence de maths
> - Double licence Physique / Mathématiques : 33 places, taux d'accès 29 %
> - Double licence Mathématiques / Économie : 50 places, taux d'accès 46 %
> - Double licence Mathématiques / Sciences de la vie : 35 places, taux d'accès 54 %
>
> **Les voies plus appliquées** :
> - BUT Science des données à l'IUT Lyon 2 (Bron) : 56 places, taux d'accès 11 % — très demandé
> - Licence « Maths et informatique appliquées aux sciences humaines et sociales » à Lyon 2 (Bron), en plusieurs parcours : taux d'accès entre 70 et 98 % selon le parcours
> - Licence Mathématiques parcours PPPE à Saint-Étienne : 40 places, taux d'accès 93 % — la voie qui prépare au professorat des écoles
>
> Il me reste 3 formations non affichées (au-delà des 20 premières), dis-moi si tu veux que je les cherche.
>
> Pour affiner : tu te vois plutôt dans les maths théoriques et la recherche (licence, prépa), ou dans les maths appliquées à du concret (data, informatique, économie) ?

## Q1-parcours-p3

**Message 1** : « J'aime les maths, je ne sais pas quoi faire après le bac. Quelles options ? »

- Latence : 15.3 s côté client, 15.3 s côté serveur ; coût 0.036107 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : interets
- Vérification (trame done) : 0 chiffres vérifiés, 0 fiches, 0 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False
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

> Bien noté : les maths, c'est une excellente base, et ça ouvre beaucoup de portes. Voici les grandes voies qui s'offrent à toi après le bac :
>
> **Les voies les plus « maths »**
> - **Licence de mathématiques** (3 ans à l'université) : la voie la plus directe si tu aimes les maths pour elles-mêmes. Elle mène ensuite au master (2 ans de plus), vers la recherche, l'enseignement, la data science ou l'ingénierie.
> - **Classe préparatoire (CPGE)** : MPSI ou MP2I, 2 ans en lycée, très exigeante en maths, puis les concours des écoles d'ingénieurs. MP2I ajoute l'informatique.
> - **École d'ingénieurs avec prépa intégrée** : 5 ans après le bac, tout-en-un, sans concours après 2 ans.
>
> **Les voies plus appliquées**
> - **BUT** (3 ans en IUT) : moins de maths pures, mais des maths appliquées à l'informatique, aux données ou à la gestion. C'est professionnalisant avec des stages.
> - **BTS** (2 ans, le plus souvent en lycée) : la voie la plus courte, très concrète, mais qui demande souvent de continuer ensuite (licence pro, BUT 2e année...).
> - **Licence d'informatique ou d'économie** : si tu veux combiner les maths avec un autre domaine.
>
> Pour t'aider à y voir plus clair et te sortir une vraie liste de formations, deux questions :
>
> 1. Qu'est-ce qui t'attire le plus dans les maths : les maths pour elles-mêmes (recherche, enseignement), ou les maths appliquées (informatique, data, finance, ingénierie) ?
> 2. Tu es en terminale générale, et avec quelles spécialités (par exemple maths + NSI, maths + physique) ?

**Message 2** : « Je suis à Lyon, en terminale générale avec maths expertes. »

- Latence : 41.21 s côté client, 41.2 s côté serveur ; coût 0.053472 USD ; secours aucun ; court-circuit False
- Garanties : {'adosses': True, 'citations': True} ; profil rempli : code_insee, commune, interets, niveau_actuel, specialites, statut, voie_bac
- Vérification (trame done) : 29 chiffres vérifiés, 18 fiches, 0 pages de procédure, ouvrir=False

- v2g : garantie des suites True ; c4_declenche False ; c4_seul False
- Appels avec arguments : `mettre_a_jour_profil` {"commune": "Lyon", "niveau_actuel": "terminale", "specialites": ["mathematiques", "maths_expertes"], "statut": "lyceen", "voie_bac": "generale"}; `chercher_formations` {"domaines": ["maths"], "limite": 20, "pres_de": "{\"commune\": \"Lyon\", \"rayon_km\": 40}", "types": ["licence", "cpge"]}; `chercher_formations` {"limite": 20, "pres_de": "{\"commune\": \"Lyon\", \"rayon_km\": 40}", "types": ["ecole_ingenieur"]}; `chercher_formations` {"domaines": ["maths", "info"], "limite": 15, "pres_de": "{\"commune\": \"Lyon\", \"rayon_km\": 40}", "types": ["but"]}

Appels d'outils (4) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. Les arguments et résultats bruts ne sortent pas du flux de prod.

| n | outil | étape | trouvé | résultat |
|---|---|---|---|---|
| 1 | `mettre_a_jour_profil` | je note ce que tu m'as dit | None |  |
| 2 | `chercher_formations` | je cherche les formations licences, prépas (CPGE) en maths | 17 | 17 formations trouvées |
| 3 | `chercher_formations` | je cherche les formations écoles d'ingénieurs | 2 | 2 formations trouvées |
| 4 | `chercher_formations` | je cherche les formations BUT en maths, informatique | 2 | 2 formations trouvées |

Formations désignées (15) :

- `psup:8182` CPGE - MPSI ; Lycée du Parc (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:8291` CPGE - MPSI ; Lycée Aux Lazaristes (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:8550` CPGE - MPSI ; Lycée La Martiniere Monplaisir (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:8235` CPGE - MPSI ; Lycée Jean Perrin (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:31680` CPGE - MP2I ; Lycée du Parc (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:39554` CPGE - MP2I ; Lycée La Martiniere Monplaisir (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:32114` CPGE - MP2I ; Lycée Aux Lazaristes (Lyon) ; CPGE (classe préparatoire aux grandes écoles) ; domaines : Maths ; 2 chiffres affichés
- `psup:8343` Licence - Portail portail Mathématiques / Informatique ; Université Claude Bernard Lyon 1 (Villeurbanne) ; Licence ; domaines : Maths ; 2 chiffres affichés
- `psup:36114` Double licence - Mathématiques / Economie ; Université Claude Bernard Lyon 1 (Villeurbanne) ; Licence ; domaines : Maths, Économie et gestion ; 2 chiffres affichés
- `psup:27053` Double licence - Physique / Mathématiques ; Université Claude Bernard Lyon 1 (Villeurbanne) ; Licence ; domaines : Physique-chimie, Maths ; 2 chiffres affichés
- `psup:35420` Licence - Mathématiques et informatique appliquées aux sciences humaines et sociales ; Université Lyon 2 - Campus Porte des Alpes (Bron) ; Licence ; domaines : Maths ; 2 chiffres affichés
- `psup:8275` BUT - Informatique ; IUT Lyon1 Site de Villeurbanne Doua (Villeurbanne) ; BUT (bachelor universitaire de technologie) ; domaines : Informatique ; 2 chiffres affichés
- `psup:8576` BUT - Science des données ; I.U.T LUMIERE Lyon 2 (Bron) ; BUT (bachelor universitaire de technologie) ; domaines : Informatique, Maths ; 2 chiffres affichés
- `psup:45550` Formation Bac + 4 - Bachelor Data science for responsible business ; ECOLE CENTRALE LYON (Écully) ; Formation d'ingénieur en école d'ingénieurs, recrutement post-bac (bac + 5) ; domaines : Économie et gestion ; 2 chiffres affichés
- `psup:39319` Formation Bac + 3 - Bachelor Cybersécurité des systèmes industriels et urbains ; ECAM LaSalle (Lyon) ; Bachelor d'une école d'ingénieurs, recrutement post-bac (bac + 3) ; domaines : Informatique ; 2 chiffres affichés

Sources (17) :

- fiche `psup:8182` CPGE - MPSI : page_publique_parcoursup, parcoursup_2025
- fiche `psup:8291` CPGE - MPSI : page_publique_parcoursup, parcoursup_2025
- fiche `psup:39554` CPGE - MP2I : parcoursup_2025, page_publique_parcoursup
- fiche `psup:8550` CPGE - MPSI : page_publique_parcoursup, parcoursup_2025
- fiche `psup:8235` CPGE - MPSI : page_publique_parcoursup, parcoursup_2025
- fiche `psup:31680` CPGE - MP2I : page_publique_parcoursup, parcoursup_2025
- fiche `psup:8576` BUT - Science des données : parcoursup_2025, page_publique_parcoursup
- fiche `psup:32114` CPGE - MP2I : page_publique_parcoursup, parcoursup_2025
- fiche `psup:8343` Licence - Portail portail Mathématiques / Informatique : page_publique_parcoursup, parcoursup_2025
- fiche `psup:36114` Double licence - Mathématiques / Economie : page_publique_parcoursup, parcoursup_2025
- fiche `psup:27053` Double licence - Physique / Mathématiques : page_publique_parcoursup, parcoursup_2025
- fiche `psup:35448` Licence - Mathématiques et informatique appliquées aux sciences humaines et sociales : parcoursup_2025
- fiche `psup:8275` BUT - Informatique : page_publique_parcoursup, parcoursup_2025
- fiche `psup:45550` Formation Bac + 4 - Bachelor Data science for responsible business : page_publique_parcoursup, parcoursup_2025
- fiche `psup:39319` Formation Bac + 3 - Bachelor Cybersécurité des systèmes industriels et urbains : parcoursup_2025, page_publique_parcoursup
- fiche `psup:35317` Licence - Mathématiques et informatique appliquées aux sciences humaines et sociales : page_publique_parcoursup
- fiche `psup:35319` Licence - Mathématiques et informatique appliquées aux sciences humaines et sociales : page_publique_parcoursup

Réponse complète :

> Voici ce qui existe autour de Lyon (rayon de 40 km), session 2025. Le « taux d'accès » indiqué est la part des candidats qui ont reçu une proposition d'admission, jusqu'au rang du dernier appelé — ce n'est pas une probabilité d'être pris, mais ça situe la sélectivité.
>
> **Prépas maths (CPGE) — la voie la plus exigeante**
> - MPSI au Lycée du Parc : 142 places, taux d'accès 10 %
> - MPSI aux Lazaristes : 90 places, taux d'accès 17 %
> - MPSI à La Martinière Monplaisir : 96 places, taux d'accès 25 %
> - MPSI au Lycée Jean Perrin : 48 places, taux d'accès 33 %
> - MP2I (maths + info) : Lycée du Parc (47 places, 11 %), La Martinière (48 places, 17 %), Lazaristes (10 places, 13 %)
>
> Avec maths expertes, tu es bien positionné pour ces filières, mais elles sont très sélectives : il faut un excellent dossier.
>
> **Licences à l'université**
> - Portail Mathématiques / Informatique à Lyon 1 : 315 places, taux d'accès 51 % — la porte d'entrée classique, qui laisse le choix entre maths et info après la 1re année
> - Double licence Maths / Économie à Lyon 1 : 50 places, 46 %
> - Double licence Physique / Maths à Lyon 1 : 33 places, 29 %
> - Licence MIASHS (maths appliquées aux sciences humaines et sociales) à Lyon 2 : plusieurs parcours, taux d'accès de 70 à 98 % — la plus accessible
>
> **BUT — professionnalisant, en 3 ans**
> - BUT Informatique à l'IUT Lyon 1 : 125 places, taux d'accès 16 %
> - BUT Science des données à l'IUT Lyon 2 : 56 places, taux d'accès 11 %
>
> **Écoles post-bac (privées ou sur dossier)**
> - Bachelor Data Science de Centrale Lyon : 60 places, taux d'accès 59 %
> - Bachelor Cybersécurité ECAM LaSalle : 25 places, taux d'accès 59 %
>
> Pour affiner : est-ce que les maths pures t'attirent (recherche, enseignement, prépa), ou plutôt les maths appliquées (data, informatique, finance) ?
