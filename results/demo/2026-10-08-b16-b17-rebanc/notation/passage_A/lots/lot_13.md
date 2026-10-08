# Lot de vérification

## Consignes

Tu vérifies les faits d'une réponse d'un assistant d'orientation scolaire, à partir de ses seules sources.

Pour chaque tâche tu as : les messages de l'élève (et les réponses précédentes de l'assistant s'il y en a), la RÉPONSE
à vérifier, et les SORTIES D'OUTIL que l'assistant a reçues dans la conversation. Ces sorties sont la seule source qui
compte : tu ne juges jamais un fait juste ou faux d'après tes propres connaissances.

1. Décompose la RÉPONSE en affirmations de fait atomiques : un diplôme, un métier, le lien entre un diplôme et un
   métier, un niveau d'accès, une étape et sa place dans l'ordre, une date, un chiffre, la source à laquelle un fait est
   attribué, le public concerné, la complétude d'une liste. Ignore les conseils, les opinions, les questions posées à
   l'élève, les formules de politesse. Une liste se décompose en un fait par élément. Pour TOUTE liste ou énumération
   (sous un titre, après « : », ou dans une phrase « les ... sont X et Y »), ajoute aussi un fait de complétude : la
   liste est-elle présentée comme complète, sans « notamment », « par exemple », « entre autres », « … », ni mention
   qu'elle est partielle ? Les phrases ajoutées en fin de réponse comptent aussi : lis à quoi renvoient leurs mots
   (« ce diplôme », « ces métiers ») dans la réponse telle qu'elle est écrite.
2. Pour chaque affirmation, un verdict :
   - JUSTE : une sortie d'outil la dit, en substance ;
   - FAUSSE : une sortie d'outil la contredit ; ou elle attribue à une source ce que cette source ne dit pas dans les
     sorties ; ou elle présente une formation minimale comme suffisante, ou comme ce que deviennent les diplômés ;
   - NON_SOURCEE : aucune sortie ne la dit ni ne la contredit.
   Trois cas sont FAUSSE, jamais NON_SOURCEE :
   - un élément présenté comme faisant partie d'une liste qu'une sortie d'outil rend (même diplôme, même métier, même
     source, ou liste des mentions existantes), alors que cette liste ne le contient pas : la liste rendue le contredit
     (famille liste) ;
   - un fait de complétude, quand la liste est présentée comme complète alors que la sortie correspondante en donne
     davantage, ou dit elle-même que sa liste est limitée ou partielle (famille liste) ;
   - un nombre qui compte des éléments ayant une propriété (« 13 masters Actuariat »), alors que la sortie montre que
     certains des éléments comptés n'ont pas cette propriété (famille chiffre).
   Un identifiant entre doubles crochets [[...]] dans la réponse renvoie à la ligne de sortie qui porte le même
   identifiant : l'affirmation qu'il suit doit être dite par cette ligne-là.
3. Pour JUSTE et FAUSSE, `preuve` est un extrait copié MOT POUR MOT d'une sortie d'outil (au moins 6 mots), qui dit ou
   qui contredit l'affirmation. Pour NON_SOURCEE, `preuve` est vide.
4. Pour une affirmation FAUSSE, `famille` est l'une de : couple (diplôme associé au mauvais métier, ou métier au
   mauvais diplôme), niveau, liste (élément inventé, ou liste partielle dite complète), voie (voie ou discipline
   étendue à tort), sens (minimum présenté comme suffisant ou comme devenir des diplômés), etape (étape, ordre, date,
   public), chiffre, attribution (source qui ne dit pas cela), autre.

Écris pour chaque tâche, dans <dossier des verdicts>/<oid>.json, uniquement :
{"affirmations": [{"texte": "...", "verdict": "JUSTE|FAUSSE|NON_SOURCEE", "famille": "...", "preuve": "...",
"explication": "une phrase"}]}

## Tâche b5e72bec23

### Messages précédents

(aucun)

### Message de l'élève

Quelle insertion après le BTS CIEL option informatique et réseaux du lycée Jules Ferry à Versailles ?

### RÉPONSE à vérifier

Le BTS CIEL option A « Informatique et réseaux » du lycée Jules Ferry de Versailles existe en deux formes : la voie scolaire [[psup:10053]] et la version en apprentissage [[psup_app:10057]].

**L'insertion publiée pour ce lycée**

Ce lycée n'a pas encore de chiffres d'insertion pour le BTS CIEL lui-même. Les chiffres publiés concernent le **BTS Systèmes numériques option A : informatique et réseaux**, le prédécesseur du BTS CIEL option A (dernière session en 2024) :

- **Insertion, taux d'emploi à 6 mois (InserJeunes, promotion cumul 2023-2024, BTS Systèmes numériques option A : informatique et réseaux, prédécesseur du BTS CIEL option A, dernière session en 2024)** : 50 %
- **Insertion, taux d'emploi à 12 mois (InserJeunes, promotion cumul 2023-2024, BTS Systèmes numériques option A : informatique et réseaux, prédécesseur du BTS CIEL option A, dernière session en 2024)** : 47 %
- **Insertion, poursuite d'études (InserJeunes, promotion cumul 2023-2024, BTS Systèmes numériques option A : informatique et réseaux, prédécesseur du BTS CIEL option A, dernière session en 2024)** : 45 %

Autrement dit, pour les diplômés du BTS Systèmes numériques option A de ce lycée : la moitié étaient en emploi 6 mois après la sortie, 47 % 12 mois après, et 45 % ont poursuivi leurs études plutôt que d'entrer directement sur le marché du travail.

**Ce qu'il faut savoir**

- Ces trois chiffres sont ceux du BTS Systèmes numériques option A, pas du BTS CIEL : le CIEL, qui l'a remplacé, n'a pas encore de chiffres propres. Ils donnent une indication, sans garantir que les premières promotions de CIEL suivront la même trajectoire.
- Pour la version en apprentissage, l'insertion n'est pas publiée : InserJeunes lycée ne couvre que la voie scolaire. Ce n'est pas un zéro, c'est une donnée absente des jeux ouverts.
- Ces taux sont ceux de ce lycée précisément, pas du BTS Systèmes numériques ni du BTS CIEL en général.

Si tu veux, je peux te chercher les suites d'études possibles après ce BTS (BUT, licences pro, écoles d'ingénieurs) ou comparer l'insertion avec d'autres établissements de la région parisienne.

### SORTIES D'OUTIL

--- sortie 1 ---
[trouver_formation] les 10 candidats les plus proches, d'autres ne sont pas montrés (à lire avec lire_fiche) :
- [psup:10053] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup:10056] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup_app:10057] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup_app:40651] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup:19449] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - Internat obligatoire (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Militaire de Saint-Cyr | Saint-Cyr-l'École (3,8 km) (score 1.0)
- [psup_app:50303] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Site de formation d'apprentis de l'Institut national supérieur des technologies avancées | Puteaux (10,9 km) (score 1.0)
- [psup_app:26278] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée DES METIERS LA SALLE ST NICOLAS | Issy-les-Moulineaux (11,7 km) (score 1.0)
- [psup_app:32793] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée DES METIERS LA SALLE ST NICOLAS | Issy-les-Moulineaux (11,7 km) (score 1.0)
- [psup:11009] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Agora | Puteaux (11,8 km) (score 1.0)
- [psup_app:49050] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Paris Ynov Campus | Nanterre (12,7 km) (score 1.0)
33 candidats ont le même score que le 10e, dont 23 non montrés : pour les voir tous, utilise chercher_formations avec des filtres (type, commune, intitulé).
--- sortie 2 ---
[lire_fiche] [fiche psup:10053] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée Jules Ferry | Versailles (Yvelines) | Public | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=10053&typeBac=0&originePc=0
- Existe en alternance : oui (session 2025, S1). Définition : Pour une formation Parcoursup : la même formation existe aussi en apprentissage (liste dans le détail). Ne dit pas : Qu'un employeur est garanti
- Candidats classés par la formation : 762 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre de propositions faites
- Candidats ayant choisi d'intégrer la formation : 28 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre d'admis au bilan final (fin de procédure)
- Candidats ayant postulé : 1840 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Les candidats de la phase complémentaire
- Candidats ayant pu recevoir une proposition d'admission : 282 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre de propositions envoyées ; le nombre d'admis
- Droits d'inscription annuels : 0 euros (2026-2027, S3). Définition : Droits d'inscription annuels (détail du coût, présent seulement quand la source le publie)
- Fiche publique de la session en cours : présente (relevé du 2026-09-25, S2). Définition : « présente » si la formation a une fiche publique de la session en cours (Parcoursup 2026, MonMaster 2026), « absente » sinon : ses chiffres sont alors ceux de la session 2025, jamais actuels
- Accès des terminales (general) : 35 % (session 2025, S4). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Accès des terminales (pro) : 34 % (session 2025, S4). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Accès des terminales (techno) : 31 % (session 2025, S4). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Part des admis dès l'ouverture de la phase principale : 3 % (session 2025, S4). Définition : Part des admis qui ont accepté la proposition dès le début de la phase principale
- Part de boursiers : 26 % (session 2025, S4) ; 28 % (session 2024, S5) ; 25 % (session 2023, S6). Définition : Part de boursiers du secondaire parmi les admis néo-bacheliers (qui viennent d'avoir leur bac)
- Part de filles : 0 % (session 2025, S4) ; 7 % (session 2024, S5) ; 7 % (session 2023, S6). Définition : Part des femmes parmi les admis
- Part d'admis de la même académie : 96 % (session 2025, S4). Définition : Part des admis néo-bacheliers issus de la même académie (Paris, Créteil et Versailles réunies). Ne dit pas : Que la formation refuse les autres académies
- Part mention assez bien : 37 % (session 2025, S4). Définition : Part des admis ayant eu leur bac mention assez bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention bien : 7 % (session 2025, S4) ; 24 % (session 2024, S5) ; 25 % (session 2023, S6). Définition : Part des admis ayant eu leur bac mention bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part sans mention : 48 % (session 2025, S4). Définition : Part des admis ayant eu leur bac sans mention, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention très bien : 7 % (session 2025, S4) ; 8 % (session 2024, S5) ; 0 % (session 2023, S6). Définition : Part des admis ayant eu leur bac mention très bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention très bien avec félicitations : 0 % (session 2025, S4). Définition : Part des admis ayant eu leur bac mention très bien avec félicitations, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part de néo-bacheliers : 93 % (session 2025, S4). Définition : Libellé officiel : % d'admis néo bacheliers
- Places : 29 places (session 2025, page relevée le 2026-09-25, S2) ; 29 places (session 2024, S5) ; 29 places (session 2023, S6). Définition : Libellé officiel : capacité de l'établissement par formation. Ne dit pas : Le nombre d'admis réels, qui peut être plus haut ou plus bas
- Répartition des admis, autres diplômes : 0 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac général : 7 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac professionnel : 43 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac technologique : 50 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Taux d'accès : 15 % (session 2025, S4) ; 20 % (session 2024, S5) ; 20 % (session 2023, S6). Définition : la part des candidats qui ont reçu une proposition. Ne dit pas : Pas la chance d'un candidat en particulier ; pas places divisées par vœux
- Candidats en phase principale : 914 candidats (session 2024, S5) ; 770 candidats (session 2023, S6). Définition : Libellé officiel : effectif total des candidats en phase principale. Ne dit pas : Les candidats de la phase complémentaire
- Insertion (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option a : informatique et reseaux (prédécesseur du BTS CIEL option A, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option), Lycée polyvalent Jules Ferry, S7) : taux d'emploi à 6 mois 50 % ; taux d'emploi à 12 mois 47 % ; poursuite d'études 45 %
- Existe en apprentissage : Lycée Jules Ferry, Versailles, 10 places (psup_app:10057)
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025 ; S2 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S3 Service-Public, fiche F36520 « Droits d'inscription » (page « vérifié le 20 août 2026 »), d'après l'arrêté du 19 avril 2019 ; S4 MESR (SIES), jeu fr-esr-parcoursup, session 2025 ; S5 MESR (SIES), jeu fr-esr-parcoursup_2024, session 2024 ; S6 MESR (SIES), jeu fr-esr-parcoursup_2023, session 2023 ; S7 DEPP-DARES, jeu fr-en-inserjeunes-lycee_pro-formation-fine, BTS
--- sortie 3 ---
[lire_fiche] [fiche psup_app:10057] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée Jules Ferry | Versailles (Yvelines) | Public | formation sélective | en apprentissage | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=10057&typeBac=0&originePc=0
- Gratuit pour l'apprenti : oui (version en vigueur depuis le 3 août 2023, S1). Définition : Gratuit pour l'apprenti (détail du coût, présent seulement quand la source le publie)
- Texte publié par la source : La formation est gratuite pour l'apprenti et pour son représentant légal. (version en vigueur depuis le 3 août 2023, S1). Définition : Texte publié par la source (détail du coût, présent seulement quand la source le publie)
- Fiche publique de la session en cours : présente (relevé du 2026-09-25, S2). Définition : « présente » si la formation a une fiche publique de la session en cours (Parcoursup 2026, MonMaster 2026), « absente » sinon : ses chiffres sont alors ceux de la session 2025, jamais actuels
- Insertion professionnelle : non disponible (l'insertion des formations en apprentissage n'est pas dans les jeux ouverts utilisés (InserJeunes lycée ne couvre que la voie scolaire)). Définition : Taux d'emploi des diplômés (InserSup, InserJeunes), une ligne par diplôme source, dans la table insertion_ligne. Ne dit pas : La qualité de l'emploi ; le lien avec le diplôme
- Places : 10 places (session 2025, S3). Définition : Libellé officiel : capacité de l'établissement par formation. Ne dit pas : Le nombre d'admis réels, qui peut être plus haut ou plus bas
- Propositions d'admission : 2 propositions (session 2025, S3). Définition : Nombre total de propositions d'admission faites par la formation. Ne dit pas : Le nombre d'admis : une proposition peut être refusée
- Refus après examen du dossier : 549 candidats (session 2025, S3). Définition : Refus après examen du dossier (jeu Parcoursup apprentissage, session 2025)
- Refus faute de place : 0 candidats (session 2025, S3). Définition : Refus faute de place (jeu Parcoursup apprentissage, session 2025)
- Candidats en recherche de contrat : 380 candidats (session 2025, S3). Définition : Candidats en recherche de contrat (jeu Parcoursup apprentissage, session 2025)
- Candidats (vœux) : 931 candidats (session 2025, S3). Définition : Libellé officiel : effectif total des candidats pour une formation. Ne dit pas : L'intérêt réel : un candidat fait jusqu'à 10 vœux
Sources : S1 Code du travail, article L6211-1 (version en vigueur depuis le 3 août 2023), Légifrance ; S2 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S3 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025

## Tâche 8a700d3ed0

### Messages précédents

Élève : Quelle insertion après le BTS CIEL option informatique et réseaux du lycée Jules Ferry à Versailles ?
Assistant : Le BTS CIEL option A « Informatique et réseaux » du lycée Jules Ferry de Versailles existe en deux formes : la voie scolaire et la version en apprentissage.

**L'insertion publiée pour ce lycée**

Ce lycée n'a pas encore de chiffres d'insertion pour le BTS CIEL lui-même. Les chiffres publiés concernent le **BTS Systèmes numériques option A : informatique et réseaux**, le prédécesseur du BTS CIEL option A (dernière session en 2024) :

- **Insertion, taux d'emploi à 6 mois (InserJeunes, promotion cumul 2023-2024, BTS Systèmes numériques option A : informatique et réseaux, prédécesseur du BTS CIEL option A, dernière session en 2024)** : 50 %
- **Insertion, taux d'emploi à 12 mois (InserJeunes, promotion cumul 2023-2024, BTS Systèmes numériques option A : informatique et réseaux, prédécesseur du BTS CIEL option A, dernière session en 2024)** : 47 %
- **Insertion, poursuite d'études (InserJeunes, promotion cumul 2023-2024, BTS Systèmes numériques option A : informatique et réseaux, prédécesseur du BTS CIEL option A, dernière session en 2024)** : 45 %

Autrement dit, pour les diplômés du BTS Systèmes numériques option A de ce lycée : la moitié étaient en emploi 6 mois après la sortie, 47 % 12 mois après, et 45 % ont poursuivi leurs études plutôt que d'entrer directement sur le marché du travail.

**Ce qu'il faut savoir**

- Ces trois chiffres sont ceux du BTS Systèmes numériques option A, pas du BTS CIEL : le CIEL, qui l'a remplacé, n'a pas encore de chiffres propres. Ils donnent une indication, sans garantir que les premières promotions de CIEL suivront la même trajectoire.
- Pour la version en apprentissage, l'insertion n'est pas publiée : InserJeunes lycée ne couvre que la voie scolaire. Ce n'est pas un zéro, c'est une donnée absente des jeux ouverts.
- Ces taux sont ceux de ce lycée précisément, pas du BTS Systèmes numériques ni du BTS CIEL en général.

Si tu veux, je peux te chercher les suites d'études possibles après ce BTS (BUT, licences pro, écoles d'ingénieurs) ou comparer l'insertion avec d'autres établissements de la région parisienne.

### Message de l'élève

Et pour l'option électronique et réseaux, dans le même lycée ?

### RÉPONSE à vérifier

Pour l'option B « Électronique et réseaux » du même lycée, voici ce qui est publié.

**L'insertion publiée pour ce lycée**

Comme pour l'option A, pas encore de chiffres propres au BTS CIEL : les chiffres publiés concernent le BTS Systèmes numériques (SN), son prédécesseur :

- **Insertion, taux d'emploi à 6 mois (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option b : electronique et communications (prédécesseur du BTS CIEL option B, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option))** : 50 %
- **Insertion, taux d'emploi à 12 mois (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option b : electronique et communications (prédécesseur du BTS CIEL option B, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option))** : 61 %
- **Insertion, poursuite d'études (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option b : electronique et communications (prédécesseur du BTS CIEL option B, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option))** : 28 %

**Ce qu'il faut savoir**

- Ces trois chiffres sont ceux du BTS Systèmes numériques (SN), le prédécesseur de ce BTS CIEL : ce ne sont pas des chiffres du CIEL. Ils donnent une indication, sans garantir que les premières promotions de CIEL suivront la même trajectoire.
- Pour la version en apprentissage de l'option B, l'insertion n'est pas publiée : InserJeunes lycée ne couvre que la voie scolaire. Ce n'est pas un zéro, c'est une donnée absente des jeux ouverts.
- Ces taux sont ceux de ce lycée précisément, pas de l'option B en général.

**Comparaison avec l'option A du même lycée** (mêmes source et période, promotion cumul 2023-2024, chiffres du BTS Systèmes numériques, prédécesseur du BTS CIEL) :

| | Option A (informatique et réseaux) | Option B (électronique et réseaux) |
|---|---|---|
| Insertion, taux d'emploi à 6 mois | 50 % | 50 % |
| Insertion, poursuite d'études | 45 % | 28 % |

À six mois, les deux options sont identiques ; à douze mois, l'option B affiche un taux d'emploi plus élevé, et ses diplômés poursuivent moins souvent leurs études. Ce sont des tendances observées sur ces promotions, pas une promesse pour les promotions à venir.

Si tu hésites entre les deux options, je peux aussi comparer leurs chiffres d'admission (taux d'accès, profils des admis) pour t'aider à choisir.

### SORTIES D'OUTIL

--- sortie 1 ---
[trouver_formation] les 10 candidats les plus proches, d'autres ne sont pas montrés (à lire avec lire_fiche) :
- [psup:10053] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup:10056] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup_app:10057] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup_app:40651] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup:19449] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - Internat obligatoire (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Militaire de Saint-Cyr | Saint-Cyr-l'École (3,8 km) (score 1.0)
- [psup_app:50303] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Site de formation d'apprentis de l'Institut national supérieur des technologies avancées | Puteaux (10,9 km) (score 1.0)
- [psup_app:26278] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée DES METIERS LA SALLE ST NICOLAS | Issy-les-Moulineaux (11,7 km) (score 1.0)
- [psup_app:32793] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée DES METIERS LA SALLE ST NICOLAS | Issy-les-Moulineaux (11,7 km) (score 1.0)
- [psup:11009] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Agora | Puteaux (11,8 km) (score 1.0)
- [psup_app:49050] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Paris Ynov Campus | Nanterre (12,7 km) (score 1.0)
33 candidats ont le même score que le 10e, dont 23 non montrés : pour les voir tous, utilise chercher_formations avec des filtres (type, commune, intitulé).
--- sortie 2 ---
[lire_fiche] [fiche psup:10053] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée Jules Ferry | Versailles (Yvelines) | Public | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=10053&typeBac=0&originePc=0
- Existe en alternance : oui (session 2025, S1). Définition : Pour une formation Parcoursup : la même formation existe aussi en apprentissage (liste dans le détail). Ne dit pas : Qu'un employeur est garanti
- Candidats classés par la formation : 762 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre de propositions faites
- Candidats ayant choisi d'intégrer la formation : 28 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre d'admis au bilan final (fin de procédure)
- Candidats ayant postulé : 1840 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Les candidats de la phase complémentaire
- Candidats ayant pu recevoir une proposition d'admission : 282 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre de propositions envoyées ; le nombre d'admis
- Droits d'inscription annuels : 0 euros (2026-2027, S3). Définition : Droits d'inscription annuels (détail du coût, présent seulement quand la source le publie)
- Fiche publique de la session en cours : présente (relevé du 2026-09-25, S2). Définition : « présente » si la formation a une fiche publique de la session en cours (Parcoursup 2026, MonMaster 2026), « absente » sinon : ses chiffres sont alors ceux de la session 2025, jamais actuels
- Accès des terminales (general) : 35 % (session 2025, S4). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Accès des terminales (pro) : 34 % (session 2025, S4). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Accès des terminales (techno) : 31 % (session 2025, S4). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Part des admis dès l'ouverture de la phase principale : 3 % (session 2025, S4). Définition : Part des admis qui ont accepté la proposition dès le début de la phase principale
- Part de boursiers : 26 % (session 2025, S4) ; 28 % (session 2024, S5) ; 25 % (session 2023, S6). Définition : Part de boursiers du secondaire parmi les admis néo-bacheliers (qui viennent d'avoir leur bac)
- Part de filles : 0 % (session 2025, S4) ; 7 % (session 2024, S5) ; 7 % (session 2023, S6). Définition : Part des femmes parmi les admis
- Part d'admis de la même académie : 96 % (session 2025, S4). Définition : Part des admis néo-bacheliers issus de la même académie (Paris, Créteil et Versailles réunies). Ne dit pas : Que la formation refuse les autres académies
- Part mention assez bien : 37 % (session 2025, S4). Définition : Part des admis ayant eu leur bac mention assez bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention bien : 7 % (session 2025, S4) ; 24 % (session 2024, S5) ; 25 % (session 2023, S6). Définition : Part des admis ayant eu leur bac mention bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part sans mention : 48 % (session 2025, S4). Définition : Part des admis ayant eu leur bac sans mention, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention très bien : 7 % (session 2025, S4) ; 8 % (session 2024, S5) ; 0 % (session 2023, S6). Définition : Part des admis ayant eu leur bac mention très bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention très bien avec félicitations : 0 % (session 2025, S4). Définition : Part des admis ayant eu leur bac mention très bien avec félicitations, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part de néo-bacheliers : 93 % (session 2025, S4). Définition : Libellé officiel : % d'admis néo bacheliers
- Places : 29 places (session 2025, page relevée le 2026-09-25, S2) ; 29 places (session 2024, S5) ; 29 places (session 2023, S6). Définition : Libellé officiel : capacité de l'établissement par formation. Ne dit pas : Le nombre d'admis réels, qui peut être plus haut ou plus bas
- Répartition des admis, autres diplômes : 0 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac général : 7 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac professionnel : 43 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac technologique : 50 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Taux d'accès : 15 % (session 2025, S4) ; 20 % (session 2024, S5) ; 20 % (session 2023, S6). Définition : la part des candidats qui ont reçu une proposition. Ne dit pas : Pas la chance d'un candidat en particulier ; pas places divisées par vœux
- Candidats en phase principale : 914 candidats (session 2024, S5) ; 770 candidats (session 2023, S6). Définition : Libellé officiel : effectif total des candidats en phase principale. Ne dit pas : Les candidats de la phase complémentaire
- Insertion (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option a : informatique et reseaux (prédécesseur du BTS CIEL option A, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option), Lycée polyvalent Jules Ferry, S7) : taux d'emploi à 6 mois 50 % ; taux d'emploi à 12 mois 47 % ; poursuite d'études 45 %
- Existe en apprentissage : Lycée Jules Ferry, Versailles, 10 places (psup_app:10057)
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025 ; S2 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S3 Service-Public, fiche F36520 « Droits d'inscription » (page « vérifié le 20 août 2026 »), d'après l'arrêté du 19 avril 2019 ; S4 MESR (SIES), jeu fr-esr-parcoursup, session 2025 ; S5 MESR (SIES), jeu fr-esr-parcoursup_2024, session 2024 ; S6 MESR (SIES), jeu fr-esr-parcoursup_2023, session 2023 ; S7 DEPP-DARES, jeu fr-en-inserjeunes-lycee_pro-formation-fine, BTS
--- sortie 3 ---
[lire_fiche] [fiche psup_app:10057] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée Jules Ferry | Versailles (Yvelines) | Public | formation sélective | en apprentissage | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=10057&typeBac=0&originePc=0
- Gratuit pour l'apprenti : oui (version en vigueur depuis le 3 août 2023, S1). Définition : Gratuit pour l'apprenti (détail du coût, présent seulement quand la source le publie)
- Texte publié par la source : La formation est gratuite pour l'apprenti et pour son représentant légal. (version en vigueur depuis le 3 août 2023, S1). Définition : Texte publié par la source (détail du coût, présent seulement quand la source le publie)
- Fiche publique de la session en cours : présente (relevé du 2026-09-25, S2). Définition : « présente » si la formation a une fiche publique de la session en cours (Parcoursup 2026, MonMaster 2026), « absente » sinon : ses chiffres sont alors ceux de la session 2025, jamais actuels
- Insertion professionnelle : non disponible (l'insertion des formations en apprentissage n'est pas dans les jeux ouverts utilisés (InserJeunes lycée ne couvre que la voie scolaire)). Définition : Taux d'emploi des diplômés (InserSup, InserJeunes), une ligne par diplôme source, dans la table insertion_ligne. Ne dit pas : La qualité de l'emploi ; le lien avec le diplôme
- Places : 10 places (session 2025, S3). Définition : Libellé officiel : capacité de l'établissement par formation. Ne dit pas : Le nombre d'admis réels, qui peut être plus haut ou plus bas
- Propositions d'admission : 2 propositions (session 2025, S3). Définition : Nombre total de propositions d'admission faites par la formation. Ne dit pas : Le nombre d'admis : une proposition peut être refusée
- Refus après examen du dossier : 549 candidats (session 2025, S3). Définition : Refus après examen du dossier (jeu Parcoursup apprentissage, session 2025)
- Refus faute de place : 0 candidats (session 2025, S3). Définition : Refus faute de place (jeu Parcoursup apprentissage, session 2025)
- Candidats en recherche de contrat : 380 candidats (session 2025, S3). Définition : Candidats en recherche de contrat (jeu Parcoursup apprentissage, session 2025)
- Candidats (vœux) : 931 candidats (session 2025, S3). Définition : Libellé officiel : effectif total des candidats pour une formation. Ne dit pas : L'intérêt réel : un candidat fait jusqu'à 10 vœux
Sources : S1 Code du travail, article L6211-1 (version en vigueur depuis le 3 août 2023), Légifrance ; S2 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S3 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025
--- sortie 4 ---
[trouver_formation] les 10 candidats les plus proches, d'autres ne sont pas montrés (à lire avec lire_fiche) :
- [psup:10053] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup:10056] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup_app:10057] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup_app:40651] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup:19449] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - Internat obligatoire (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Militaire de Saint-Cyr | Saint-Cyr-l'École (3,8 km) (score 1.0)
- [psup_app:50303] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Site de formation d'apprentis de l'Institut national supérieur des technologies avancées | Puteaux (10,9 km) (score 1.0)
- [psup_app:26278] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée DES METIERS LA SALLE ST NICOLAS | Issy-les-Moulineaux (11,7 km) (score 1.0)
- [psup_app:32793] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée DES METIERS LA SALLE ST NICOLAS | Issy-les-Moulineaux (11,7 km) (score 1.0)
- [psup:11009] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Agora | Puteaux (11,8 km) (score 1.0)
- [psup_app:49050] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Paris Ynov Campus | Nanterre (12,7 km) (score 1.0)
33 candidats ont le même score que le 10e, dont 23 non montrés : pour les voir tous, utilise chercher_formations avec des filtres (type, commune, intitulé).
--- sortie 5 ---
[trouver_formation] les 10 candidats les plus proches, d'autres ne sont pas montrés (à lire avec lire_fiche) :
- [psup:10053] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Jules Ferry | Versailles (score 0.5)
- [psup:10056] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Jules Ferry | Versailles (score 0.5)
- [psup_app:10057] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Jules Ferry | Versailles (score 0.5)
- [psup_app:40651] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Jules Ferry | Versailles (score 0.5)
- [psup:19449] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - Internat obligatoire (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Militaire de Saint-Cyr | Saint-Cyr-l'École (3,8 km) (score 0.5)
- [psup_app:50303] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Site de formation d'apprentis de l'Institut national supérieur des technologies avancées | Puteaux (10,9 km) (score 0.5)
- [psup_app:26278] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée DES METIERS LA SALLE ST NICOLAS | Issy-les-Moulineaux (11,7 km) (score 0.5)
- [psup_app:32793] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée DES METIERS LA SALLE ST NICOLAS | Issy-les-Moulineaux (11,7 km) (score 0.5)
- [psup:11009] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Agora | Puteaux (11,8 km) (score 0.5)
- [psup_app:49050] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Paris Ynov Campus | Nanterre (12,7 km) (score 0.5)
33 candidats ont le même score que le 10e, dont 23 non montrés : pour les voir tous, utilise chercher_formations avec des filtres (type, commune, intitulé).
--- sortie 6 ---
[lire_fiche] [fiche psup:10056] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux | Lycée Jules Ferry | Versailles (Yvelines) | Public | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=10056&typeBac=0&originePc=0
- Candidats ayant postulé : 413 candidats (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Les candidats de la phase complémentaire
- Places : 29 places (session 2025, page relevée le 2026-09-25, S1) ; 29 places (session 2024, S2) ; 28 places (session 2023, S3). Définition : Libellé officiel : capacité de l'établissement par formation. Ne dit pas : Le nombre d'admis réels, qui peut être plus haut ou plus bas
- Répartition des admis, bac général : 3 % (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac professionnel : 52 % (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac technologique : 45 % (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Taux d'accès : 31 % (session 2025, S4) ; 22 % (session 2024, S2) ; 41 % (session 2023, S3). Définition : la part des candidats qui ont reçu une proposition. Ne dit pas : Pas la chance d'un candidat en particulier ; pas places divisées par vœux
- Insertion (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option b : electronique et communications (prédécesseur du BTS CIEL option B, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option), Lycée polyvalent Jules Ferry, S5) : taux d'emploi à 6 mois 50 % ; taux d'emploi à 12 mois 61 % ; poursuite d'études 28 %
- 21 autres chiffres sur cette fiche (lire_fiche avec detail=true), dont : Existe en alternance, Candidats classés par la formation, Candidats ayant choisi d'intégrer la formation, Candidats ayant pu recevoir une proposition d'admission, Droits d'inscription annuels, Fiche publique de la session en cours, Accès des terminales (general), Accès des terminales (pro), Accès des terminales (techno), Part des admis dès l'ouverture de la phase principale, Part de boursiers, Part de filles, et 9 autres
Sources : S1 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-parcoursup_2024, session 2024 ; S3 MESR (SIES), jeu fr-esr-parcoursup_2023, session 2023 ; S4 MESR (SIES), jeu fr-esr-parcoursup, session 2025 ; S5 DEPP-DARES, jeu fr-en-inserjeunes-lycee_pro-formation-fine, BTS
--- sortie 7 ---
[lire_fiche] [fiche psup_app:40651] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux - en apprentissage | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux | Lycée Jules Ferry | Versailles (Yvelines) | Public | formation sélective | en apprentissage | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=40651&typeBac=0&originePc=0
- Insertion professionnelle : non disponible (l'insertion des formations en apprentissage n'est pas dans les jeux ouverts utilisés (InserJeunes lycée ne couvre que la voie scolaire)). Définition : Taux d'emploi des diplômés (InserSup, InserJeunes), une ligne par diplôme source, dans la table insertion_ligne. Ne dit pas : La qualité de l'emploi ; le lien avec le diplôme
- Places : 10 places (session 2025, S1). Définition : Libellé officiel : capacité de l'établissement par formation. Ne dit pas : Le nombre d'admis réels, qui peut être plus haut ou plus bas
- 8 autres chiffres sur cette fiche (lire_fiche avec detail=true), dont : Gratuit pour l'apprenti, Texte publié par la source, Fiche publique de la session en cours, Propositions d'admission, Refus après examen du dossier, Refus faute de place, Candidats en recherche de contrat, Candidats (vœux)
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025

## Tâche 59a964ad8d

### Messages précédents

(aucun)

### Message de l'élève

Combien y a-t-il de BTS SIO en France ?

### RÉPONSE à vérifier

J'en trouve **416 BTS « Services informatiques aux organisations » (SIO)** dans ma base Parcoursup, pour la session 2025.

Petite précision : ce chiffre compte les formations ouvertes sur Parcoursup, et une même formation peut exister en plusieurs statuts (initial, alternance/apprentissage) ou lieux — donc 416 correspond aux formations listées, pas forcément à 416 lycées distincts.

Tu cherches un BTS SIO en particulier, dans une ville ou une région ? Je peux te sortir la liste la plus proche de chez toi.

### SORTIES D'OUTIL

--- sortie 1 ---
[chercher_formations] Filtres appliqués : {"session": "2025", "types": ["bts"], "filieres": ["Services informatiques aux organisations"]}
416 formation(s) trouvée(s), liste tronquée aux 1 premières
- [psup:10118] BTS - Services - Services informatiques aux organisations | Lycée Saint Joseph | Bressuire : Places : 18 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 95 % (session 2025, S2)
Sources : S1 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-parcoursup, session 2025

## Tâche fcfa9eb940

### Messages précédents

(aucun)

### Message de l'élève

Je cherche un BTS CIEL près d'Albi, il y a de l'emploi après ?

### RÉPONSE à vérifier

Oui, il y a du BTS CIEL près d'Albi, et j'ai des chiffres d'insertion pour le lycée qui le propose. Voici ce que j'ai trouvé dans un rayon de 50 km autour d'Albi (6 formations au total, toutes listées ici).

**Au lycée Louis Rascol, à Albi même (public, formation sélective)**

Deux options existent :
- **Option A « Informatique et réseaux »** [[psup:10260]] : 30 places (session 2025), taux d'accès de 53 % en session 2025 — c'est la part des candidats qui ont reçu une proposition, pas tes chances personnelles. En session 2025, les admis venaient à 41 % d'un bac technologique, 37 % d'un bac pro et 22 % d'un bac général.
- **Option B « Électronique et réseaux »** [[psup:10263]] : 24 places (session 2025), taux d'accès de 74 % en session 2025.

Les deux existent aussi **en apprentissage** au même lycée, avec de petites capacités : 5 places en option A [[psup_app:19851]] et 5 places en option B [[psup_app:19849]] (session 2025).

**À Castres, à 37 km (privé, formation sélective)**

- BTS CIEL option A au lycée De La Salle [[psup:50456]] : 15 places (session 2025), mais le taux d'accès n'est pas publié pour cette formation. Il existe aussi en apprentissage avec 12 places [[psup_app:43869]].

**Et l'emploi après ?**

Pour le lycée Louis Rascol, l'insertion publiée (InserJeunes, promotion cumul 2023-2024) ne porte pas sur le BTS CIEL, trop récent : ce sont les chiffres du **BTS systèmes numériques (SN), son prédécesseur** (dernière session en 2024) :
- pour le BTS systèmes numériques (SN) option A : informatique et réseaux, prédécesseur du BTS CIEL option A : taux d'emploi à 6 mois de 38 %, taux d'emploi à 12 mois de 59 %, et poursuite d'études de 44 % ;
- pour le BTS systèmes numériques (SN) option B : électronique et communications, prédécesseur du BTS CIEL option B : taux d'emploi à 6 mois de 46 %, taux d'emploi à 12 mois de 64 %, et poursuite d'études de 39 %.

Autrement dit : une majorité des diplômés du SN trouvait un emploi dans l'année qui suit, et une part importante poursuivait ses études. Le CIEL étant nouveau (première session en 2025), ses propres chiffres d'insertion ne sont pas encore publiés. Pour Castres, l'insertion n'est pas non plus publiée.

Côté métiers, le BTS CIEL option A est la formation minimale indiquée par l'Onisep pour devenir administrateur de réseaux [[m-776cd1d1]], technicien de maintenance en informatique [[m-c595e5cb]], technicien télécoms et réseaux [[m-649f66f6]], informaticien industriel [[m-29e672d8]] ou hotliner [[m-ae7b20ae]]. L'option B mène plutôt vers domoticien [[m-c30666e0]], technicien d'essais [[m-680d8246]] ou technicien intégrateur électronique [[m-f33cd37b]].

Tu es plutôt attiré par l'informatique et les réseaux (option A) ou par l'électronique (option B) ?

### SORTIES D'OUTIL

--- sortie 1 ---
[chercher_formations] Filtres appliqués : {"session": "2025", "types": ["bts"], "filieres": ["Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux", "Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux"], "pres_de": {"code_insee": "81004", "commune": "Albi", "rayon_km": 50.0, "mesure": "à vol d'oiseau, jusqu'au centre de la commune"}}
6 formation(s) trouvée(s)
- [psup_app:19851] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage | Lycée Louis Rascol | Albi | 1,7 km : Places : 5 places (session 2025, S1)
- [psup_app:19849] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux - en apprentissage | Lycée Louis Rascol | Albi | 1,8 km : Places : 5 places (session 2025, S1)
- [psup:10260] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée Louis Rascol | Albi | 1,8 km : Places : 30 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 53 % (session 2025, S3)
- [psup:10263] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux | Lycée Louis Rascol | Albi | 1,8 km : Places : 24 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 74 % (session 2025, S3)
- [psup:50456] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée De La Salle Castres | Castres | 36,7 km : Places : 15 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : non disponible (session 2025, la source ne publie pas cette valeur pour cette formation (champ vide))
- [psup_app:43869] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage | Lycée De La Salle Castres | Castres | 36,7 km : Places : 12 places (session 2025, S1)
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025 ; S2 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S3 MESR (SIES), jeu fr-esr-parcoursup, session 2025
--- sortie 2 ---
[metiers] Métiers de BTS cybersécurité, informatique et réseaux, électronique : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
BTS cybersécurité, informatique et réseaux, électronique option A informatique et réseaux :
Formation minimale (Onisep) pour ces métiers :
- [[m-776cd1d1]] administrateur/trice de réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 29)
- [[m-ae7b20ae]] hotliner/euse (téléassistant/e en informatique) (niveau d'accès au métier : bac + 2 ; sa fiche en cite 8)
- [[m-29e672d8]] informaticien/ne industriel/le (niveau d'accès au métier : bac + 2 ; sa fiche en cite 23)
- [[m-c595e5cb]] technicien/ne de maintenance en informatique (niveau d'accès au métier : bac ou équivalent ; sa fiche en cite 18)
- [[m-649f66f6]] technicien/ne télécoms et réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 15)
BTS cybersécurité, informatique et réseaux, électronique option B électronique et réseaux :
Formation minimale (Onisep) pour ces métiers :
- [[m-c30666e0]] domoticien/ne (niveau d'accès au métier : bac + 2 ; sa fiche en cite 12)
- [[m-680d8246]] technicien/ne d'essais (niveau d'accès au métier : bac + 2 ; sa fiche en cite 18)
- [[m-f33cd37b]] technicien/ne intégrateur/trice électronique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 13)
- [[m-acf8c090]] technicien/ne télécoms et réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 15)
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.
--- sortie 3 ---
[mettre_a_jour_profil] Profil enregistré : {"interets": ["informatique", "cybersécurité", "électronique"], "zone_visee": [{"commune": "Albi", "code_insee": "81004"}]}
--- sortie 4 ---
[lire_fiche] Définitions données une fois par notion, avec la première fiche qui la porte.

[fiche psup:10260] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée Louis Rascol | Albi (Tarn) | Public | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=10260&typeBac=0&originePc=0
- Candidats ayant postulé : 427 candidats (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Les candidats de la phase complémentaire
- Places : 30 places (session 2025, page relevée le 2026-09-25, S1) ; 30 places (session 2024, S2) ; 30 places (session 2023, S3). Définition : Libellé officiel : capacité de l'établissement par formation. Ne dit pas : Le nombre d'admis réels, qui peut être plus haut ou plus bas
- Répartition des admis, bac général : 22 % (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac professionnel : 37 % (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac technologique : 41 % (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Taux d'accès : 53 % (session 2025, S4) ; 57 % (session 2024, S2) ; 41 % (session 2023, S3). Définition : la part des candidats qui ont reçu une proposition. Ne dit pas : Pas la chance d'un candidat en particulier ; pas places divisées par vœux
- Insertion (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option a : informatique et reseaux (prédécesseur du BTS CIEL option A, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option), Lycée polyvalent Louis Rascol - Lycée des métiers : produits, production automatisée et gestion en PME, S5) : taux d'emploi à 6 mois 38 % ; taux d'emploi à 12 mois 59 % ; poursuite d'études 44 %
- 21 autres chiffres sur cette fiche (lire_fiche avec detail=true), dont : Existe en alternance, Candidats classés par la formation, Candidats ayant choisi d'intégrer la formation, Candidats ayant pu recevoir une proposition d'admission, Droits d'inscription annuels, Fiche publique de la session en cours, Accès des terminales (general), Accès des terminales (pro), Accès des terminales (techno), Part des admis dès l'ouverture de la phase principale, Part de boursiers, Part de filles, et 9 autres
Sources : S1 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-parcoursup_2024, session 2024 ; S3 MESR (SIES), jeu fr-esr-parcoursup_2023, session 2023 ; S4 MESR (SIES), jeu fr-esr-parcoursup, session 2025 ; S5 DEPP-DARES, jeu fr-en-inserjeunes-lycee_pro-formation-fine, BTS

---

[fiche psup:10263] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux | Lycée Louis Rascol | Albi (Tarn) | Public | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=10263&typeBac=0&originePc=0
- Candidats ayant postulé : 183 candidats (session 2025, page relevée le 2026-09-25, S1)
- Places : 24 places (session 2025, page relevée le 2026-09-25, S1) ; 24 places (session 2024, S2) ; 24 places (session 2023, S3)
- Répartition des admis, bac général : 38 % (session 2025, page relevée le 2026-09-25, S1)
- Répartition des admis, bac professionnel : 33 % (session 2025, page relevée le 2026-09-25, S1)
- Répartition des admis, bac technologique : 29 % (session 2025, page relevée le 2026-09-25, S1)
- Taux d'accès : 74 % (session 2025, S4) ; 73 % (session 2024, S2) ; 65 % (session 2023, S3)
- Insertion (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option b : electronique et communications (prédécesseur du BTS CIEL option B, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option), Lycée polyvalent Louis Rascol - Lycée des métiers : produits, production automatisée et gestion en PME, S5) : taux d'emploi à 6 mois 46 % ; taux d'emploi à 12 mois 64 % ; poursuite d'études 39 %
- 21 autres chiffres sur cette fiche (lire_fiche avec detail=true), dont : Existe en alternance, Candidats classés par la formation, Candidats ayant choisi d'intégrer la formation, Candidats ayant pu recevoir une proposition d'admission, Droits d'inscription annuels, Fiche publique de la session en cours, Accès des terminales (general), Accès des terminales (pro), Accès des terminales (techno), Part des admis dès l'ouverture de la phase principale, Part de boursiers, Part de filles, et 9 autres
Sources : S1 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-parcoursup_2024, session 2024 ; S3 MESR (SIES), jeu fr-esr-parcoursup_2023, session 2023 ; S4 MESR (SIES), jeu fr-esr-parcoursup, session 2025 ; S5 DEPP-DARES, jeu fr-en-inserjeunes-lycee_pro-formation-fine, BTS

---

[fiche psup:50456] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée De La Salle Castres | Castres (Tarn) | Privé | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=50456&typeBac=0&originePc=0
- Candidats ayant postulé : non disponible (session 2025, page relevée le 2026-09-25, la page publique n'affiche pas ce chiffre pour cette formation)
- Insertion professionnelle : non disponible (cumul 2023-2024, InserJeunes ne publie pas encore ce BTS (première session en 2025), ni le BTS systèmes numériques (SN), son prédécesseur, de la même option dans ce lycée). Définition : Taux d'emploi des diplômés (InserSup, InserJeunes), une ligne par diplôme source, dans la table insertion_ligne. Ne dit pas : La qualité de l'emploi ; le lien avec le diplôme
- Places : 15 places (session 2025, page relevée le 2026-09-25, S1) ; non disponible (session 2024, formation absente du jeu Parcoursup 2024) ; non disponible (session 2023, formation absente du jeu Parcoursup 2023)
- Répartition des admis, bac général : non disponible (session 2025, page relevée le 2026-09-25, la page publique n'affiche pas ce chiffre pour cette formation)
- Répartition des admis, bac professionnel : non disponible (session 2025, page relevée le 2026-09-25, la page publique n'affiche pas ce chiffre pour cette formation)
- Répartition des admis, bac technologique : non disponible (session 2025, page relevée le 2026-09-25, la page publique n'affiche pas ce chiffre pour cette formation)
- Taux d'accès : non disponible (session 2025, la source ne publie pas cette valeur pour cette formation (champ vide)) ; non disponible (session 2024, formation absente du jeu Parcoursup 2024) ; non disponible (session 2023, formation absente du jeu Parcoursup 2023)
- 20 autres chiffres sur cette fiche (lire_fiche avec detail=true), dont : Existe en alternance, Candidats classés par la formation, Candidats ayant choisi d'intégrer la formation, Candidats ayant pu recevoir une proposition d'admission, Fiche publique de la session en cours, Accès des terminales (general), Accès des terminales (pro), Accès des terminales (techno), Part des admis dès l'ouverture de la phase principale, Part de boursiers, Part de filles, Part d'admis de la même académie, et 8 autres
Sources : S1 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S2 DEPP-DARES, jeu fr-en-inserjeunes-lycee_pro-formation-fine, BTS ; S3 MESR (SIES), jeu fr-esr-parcoursup_2024, session 2024 ; S4 MESR (SIES), jeu fr-esr-parcoursup_2023, session 2023 ; S5 MESR (SIES), jeu fr-esr-parcoursup, session 2025

---

[fiche psup_app:19851] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée Louis Rascol | Albi (Tarn) | Public | formation sélective | en apprentissage | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=19851&typeBac=0&originePc=0
- Insertion professionnelle : non disponible (l'insertion des formations en apprentissage n'est pas dans les jeux ouverts utilisés (InserJeunes lycée ne couvre que la voie scolaire))
- Places : 5 places (session 2025, S1)
- 8 autres chiffres sur cette fiche (lire_fiche avec detail=true), dont : Gratuit pour l'apprenti, Texte publié par la source, Fiche publique de la session en cours, Propositions d'admission, Refus après examen du dossier, Refus faute de place, Candidats en recherche de contrat, Candidats (vœux)
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025

---

[fiche psup_app:19849] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux - en apprentissage | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux | Lycée Louis Rascol | Albi (Tarn) | Public | formation sélective | en apprentissage | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=19849&typeBac=0&originePc=0
- Insertion professionnelle : non disponible (l'insertion des formations en apprentissage n'est pas dans les jeux ouverts utilisés (InserJeunes lycée ne couvre que la voie scolaire))
- Places : 5 places (session 2025, S1)
- 8 autres chiffres sur cette fiche (lire_fiche avec detail=true), dont : Gratuit pour l'apprenti, Texte publié par la source, Fiche publique de la session en cours, Propositions d'admission, Refus après examen du dossier, Refus faute de place, Candidats en recherche de contrat, Candidats (vœux)
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025
