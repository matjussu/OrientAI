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

## Tâche 548cbf58f3

### Messages précédents

(aucun)

### Message de l'élève

Je suis en terminale, je pense au BTS SIO. Quels métiers je pourrai faire après ?

### RÉPONSE à vérifier

Le BTS SIO (Services informatiques aux organisations) compte deux options, et les métiers accessibles diffèrent selon celle que tu choisis. Voici les métiers pour lesquels ce diplôme est la formation minimale requise selon l'Onisep :

**Option A — Solutions d'infrastructure, systèmes et réseaux** (côté matériel et réseau) :
- administrateur/trice de réseaux [[m-88171515]]
- technicien/ne de maintenance en informatique [[m-6f34be26]]
- technicien/ne télécoms et réseaux [[m-4e793d93]]
- hotliner/euse (téléassistant/e en informatique) [[m-baa6855f]]

**Option B — Solutions logicielles et applications métiers** (côté développement) :
- développeur/euse informatique [[m-dc01573f]]
- intégrateur/trice web [[m-3e0c7753]]
- testeur/euse en informatique [[m-0e8864c4]]
- webmestre (administrateur/trice de site) [[m-26c1a141]]

Deux précisions importantes :
- Ces métiers sont accessibles avec le BTS (niveau bac + 2 pour la plupart), mais ce sont les conditions d'accès, pas un relevé de ce que font les diplômés : le BTS peut aussi servir de tremplin vers une licence pro ou un bachelor pour monter en niveau.
- Je n'ai pas de chiffre officiel de salaire pour ces métiers.

Tu te sens plus attiré(e) par le réseau/systèmes (option A) ou par le développement (option B) ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "interets": ["informatique"]}
--- sortie 2 ---
[trouver_formation] 985 candidat(s), les 10 plus proches (à lire avec lire_fiche) :
- [psup:10118] BTS - Services - Services informatiques aux organisations (spécialité Services informatiques aux organisations) | Lycée Saint Joseph | Bressuire (score 1.0)
- [psup:10135] BTS - Services - Services informatiques aux organisations (spécialité Services informatiques aux organisations) | Lycée de la Venise Verte | Niort (score 1.0)
- [psup:10167] BTS - Services - Services informatiques aux organisations (spécialité Services informatiques aux organisations) | Lycée des Métiers Édouard Gand | Amiens (score 1.0)
- [psup:10231] BTS - Services - Services informatiques aux organisations (spécialité Services informatiques aux organisations) | Lycée Saint Remi | Amiens (score 1.0)
- [psup:10388] BTS - Services - Services informatiques aux organisations (spécialité Services informatiques aux organisations) | Lycée Bonaparte | Toulon (score 1.0)
- [psup:10416] BTS - Services - Services informatiques aux organisations (spécialité Services informatiques aux organisations) | Lycée Theodore Aubanel | Avignon (score 1.0)
- [psup:10486] BTS - Services - Services informatiques aux organisations (spécialité Services informatiques aux organisations) | LGT Savary de Mauléon | Les Sables-d'Olonne (score 1.0)
- [psup:10501] BTS - Services - Services informatiques aux organisations (spécialité Services informatiques aux organisations) | Lycée Notre Dame Du Roc | La Roche-sur-Yon (score 1.0)
- [psup:10579] BTS - Services - Services informatiques aux organisations (spécialité Services informatiques aux organisations) | Lycée Guy Chauvet | Loudun (score 1.0)
- [psup:10596] BTS - Services - Services informatiques aux organisations (spécialité Services informatiques aux organisations) | Lycée Aliénor d' Aquitaine | Poitiers (score 1.0)
416 candidats ont le même score que le 10e, dont 406 non montrés : pour les voir tous, utilise chercher_formations avec des filtres (type, commune, intitulé).
--- sortie 3 ---
[metiers] Métiers de [psup:10118] BTS - Services - Services informatiques aux organisations : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
La fiche Parcoursup ne précise pas l'option : métiers de chaque option du diplôme.
BTS services informatiques aux organisations option A solutions d'infrastructure, systèmes et réseaux :
Formation minimale (Onisep) pour ces métiers :
- [[m-88171515]] administrateur/trice de réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 29)
- [[m-baa6855f]] hotliner/euse (téléassistant/e en informatique) (niveau d'accès au métier : bac + 2 ; sa fiche en cite 8)
- [[m-6f34be26]] technicien/ne de maintenance en informatique (niveau d'accès au métier : bac ou équivalent ; sa fiche en cite 18)
- [[m-4e793d93]] technicien/ne télécoms et réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 15)
BTS services informatiques aux organisations option B solutions logicielles et applications métiers :
Formation minimale (Onisep) pour ces métiers :
- [[m-dc01573f]] développeur/euse informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 26)
- [[m-3e0c7753]] intégrateur/trice web (niveau d'accès au métier : bac + 2 ; sa fiche en cite 8)
- [[m-0e8864c4]] testeur/euse en informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 14)
- [[m-26c1a141]] webmestre (administrateur/trice de site) (niveau d'accès au métier : bac + 2 ; sa fiche en cite 16)
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.

## Tâche 0fdead79c3

### Messages précédents

(aucun)

### Message de l'élève

Le BUT Informatique de l'IUT de La Rochelle, quels parcours il propose et vers quels métiers ?

### RÉPONSE à vérifier

Le BUT Informatique de l'IUT de La Rochelle [[psup:3053]] propose, d'après la cartographie Parcoursup 2025, deux parcours :

**1. Parcours « Réalisation d'applications : conception, développement, validation »**
C'est le parcours orienté développement logiciel. Le BUT y est la formation minimale pour ces métiers :
- développeur/euse informatique (niveau d'accès : bac + 2) [[m-abfddf92]]
- intégrateur/trice web (niveau d'accès : bac + 2) [[m-a3878bc6]]
- testeur/euse en informatique (niveau d'accès : bac + 2) [[m-249ab81c]]

**2. Parcours « Administration, gestion et exploitation des données »**
Orienté données et administration de systèmes d'information :
- administrateur/trice de base de données (niveau d'accès : bac + 3) [[m-1b2c2bb8]]
- développeur/euse informatique (niveau d'accès : bac + 2) [[m-6530eaae]]

À noter : au niveau national, la spécialité Informatique du BUT compte quatre parcours possibles (réalisation d'applications ; déploiement d'applications communicantes et sécurisées ; administration, gestion et exploitation des données ; intégration d'applications et management du système d'information) [[esr-lp-but-86602-02]], mais chaque IUT n'en propose qu'une partie — La Rochelle en ouvre donc deux.

Quelques repères sur cette formation : elle est publique et sélective, avec 87 places et un taux d'accès de 48 % à la session 2025 (la part des candidats qui ont reçu une proposition, pas tes chances personnelles). Elle n'existe pas en alternance d'après la session 2025. L'insertion professionnelle n'est pas publiée pour cette promotion (15 sortants, effectif jugé trop faible par InserSup).

Ces métiers sont ceux pour lesquels le diplôme est la formation minimale requise selon l'Onisep — le BUT y donne accès, et beaucoup de diplômés poursuivent aussi en école d'ingénieurs ou en master pour élargir leurs débouchés. Tu veux que je regarde les suites d'études possibles après ce BUT ?

### SORTIES D'OUTIL

--- sortie 1 ---
[trouver_formation] 3 candidat(s) (à lire avec lire_fiche) :
- [psup:3053] BUT - Informatique (spécialité Informatique) | I.U.T. La Rochelle | La Rochelle (score 1.0)
- [psup:3054] BUT - Réseaux et télécommunications (spécialité Réseaux et télécommunications) | I.U.T. La Rochelle | La Rochelle (score 0.5)
- [psup:3056] BUT - Génie biologique parcours biologie médicale et biotechnologie (spécialité Génie biologique parcours biologie médicale et biotechnologie) | I.U.T. La Rochelle | La Rochelle (score 0.5)
--- sortie 2 ---
[lire_fiche] [fiche psup:3053] BUT - Informatique | spécialité Informatique | I.U.T. La Rochelle | La Rochelle (Charente-Maritime) | Public | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=3053&typeBac=0&originePc=0
- Existe en alternance : non (session 2025, S1). Définition : Pour une formation Parcoursup : la même formation existe aussi en apprentissage (liste dans le détail). Ne dit pas : Qu'un employeur est garanti
- Candidats classés par la formation : 672 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre de propositions faites
- Candidats ayant choisi d'intégrer la formation : 95 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre d'admis au bilan final (fin de procédure)
- Candidats ayant postulé : 1201 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Les candidats de la phase complémentaire
- Candidats ayant pu recevoir une proposition d'admission : 574 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre de propositions envoyées ; le nombre d'admis
- CVEC : 105 euros (2026-2027, S3). Définition : CVEC (détail du coût, présent seulement quand la source le publie)
- Droits d'inscription annuels : 178 euros (2026-2027, S4). Définition : Droits d'inscription annuels (détail du coût, présent seulement quand la source le publie)
- Fiche publique de la session en cours : présente (relevé du 2026-09-25, S2). Définition : « présente » si la formation a une fiche publique de la session en cours (Parcoursup 2026, MonMaster 2026), « absente » sinon : ses chiffres sont alors ceux de la session 2025, jamais actuels
- Insertion professionnelle : non disponible (promotion 2024, InserSup ne diffuse aucun taux pour ce diplôme dans cet établissement (15 sortants, effectif trop faible)). Définition : Taux d'emploi des diplômés (InserSup, InserJeunes), une ligne par diplôme source, dans la table insertion_ligne. Ne dit pas : La qualité de l'emploi ; le lien avec le diplôme
- Accès des terminales (general) : 70 % (session 2025, S6). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Accès des terminales (pro) : 0 % (session 2025, S6). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Accès des terminales (techno) : 30 % (session 2025, S6). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Part des admis dès l'ouverture de la phase principale : 51 % (session 2025, S6). Définition : Part des admis qui ont accepté la proposition dès le début de la phase principale
- Part de boursiers : 19 % (session 2025, S6) ; 15 % (session 2024, S7) ; 12 % (session 2023, S8). Définition : Part de boursiers du secondaire parmi les admis néo-bacheliers (qui viennent d'avoir leur bac)
- Part de filles : 9 % (session 2025, S6) ; 3 % (session 2024, S7) ; 4 % (session 2023, S8). Définition : Part des femmes parmi les admis
- Part d'admis de la même académie : 55 % (session 2025, S6). Définition : Part des admis néo-bacheliers issus de la même académie (Paris, Créteil et Versailles réunies). Ne dit pas : Que la formation refuse les autres académies
- Part mention assez bien : 51 % (session 2025, S6). Définition : Part des admis ayant eu leur bac mention assez bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention bien : 31 % (session 2025, S6) ; 32 % (session 2024, S7) ; 55 % (session 2023, S8). Définition : Part des admis ayant eu leur bac mention bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part sans mention : 16 % (session 2025, S6). Définition : Part des admis ayant eu leur bac sans mention, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention très bien : 1 % (session 2025, S6) ; 5 % (session 2024, S7) ; 6 % (session 2023, S8). Définition : Part des admis ayant eu leur bac mention très bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention très bien avec félicitations : 0 % (session 2025, S6). Définition : Part des admis ayant eu leur bac mention très bien avec félicitations, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part de néo-bacheliers : 97 % (session 2025, S6). Définition : Libellé officiel : % d'admis néo bacheliers
- Places : 87 places (session 2025, page relevée le 2026-09-25, S2) ; 87 places (session 2024, S7) ; 100 places (session 2023, S8). Définition : Libellé officiel : capacité de l'établissement par formation. Ne dit pas : Le nombre d'admis réels, qui peut être plus haut ou plus bas
- Répartition des admis, autres diplômes : 0 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac général : 69 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac professionnel : 0 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac technologique : 31 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Taux d'accès : 48 % (session 2025, S6) ; 40 % (session 2024, S7) ; 44 % (session 2023, S8). Définition : la part des candidats qui ont reçu une proposition. Ne dit pas : Pas la chance d'un candidat en particulier ; pas places divisées par vœux
- Candidats en phase principale : 1221 candidats (session 2024, S7) ; 1574 candidats (session 2023, S8). Définition : Libellé officiel : effectif total des candidats en phase principale. Ne dit pas : Les candidats de la phase complémentaire
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025 ; S2 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S3 Service-Public, fiche F36520 « Droits d'inscription » (page « vérifié le 20 août 2026 »), d'après l'arrêté du 19 avril 2019 ; S4 Tableau ministériel « Montant des droits de scolarité au titre de l'année universitaire 2026-2027, établissements publics relevant du ministre chargé de l'enseignement supérieur », republié par l'Université de Reims (PDF sha256 b2b8c9c003d29331...) ; S5 MESR (SIES), jeu fr-esr-insersup (dispositif InserSup), diplômés, promos 2023 et 2024 ; S6 MESR (SIES), jeu fr-esr-parcoursup, session 2025 ; S7 MESR (SIES), jeu fr-esr-parcoursup_2024, session 2024 ; S8 MESR (SIES), jeu fr-esr-parcoursup_2023, session 2023
--- sortie 3 ---
[metiers] Métiers de [psup:3053] BUT - Informatique : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
Parcours ouverts par cette formation, selon la cartographie Parcoursup 2025 :
BUT informatique parcours administration, gestion et exploitation des données :
Formation minimale (Onisep) pour ces métiers :
- [[m-1b2c2bb8]] administrateur/trice de base de données (niveau d'accès au métier : bac + 3 ; sa fiche en cite 11)
- [[m-6530eaae]] développeur/euse informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 26)
BUT informatique parcours réalisation d'applications : conception, développement, validation :
Formation minimale (Onisep) pour ces métiers :
- [[m-abfddf92]] développeur/euse informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 26)
- [[m-a3878bc6]] intégrateur/trice web (niveau d'accès au métier : bac + 2 ; sa fiche en cite 8)
- [[m-249ab81c]] testeur/euse en informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 14)
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.
--- sortie 4 ---
[chercher_connaissance] 3 section(s) trouvée(s) pour « Quels sont les parcours du BUT Informatique ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[esr-lp-but-86602-02]] Ministère de l'Enseignement supérieur, « LP-BUT | enseignementsup-recherche.gouv.fr », relevé le 2026-09-27, permanent, en vigueur
Spécialités de la LP-BUT
Informatique
PDF - 1.74 Mo

Réalisation d'applications : conception, développement, validation
Déploiement d'applications communicantes et sécurisées
Administration, gestion et exploitation des données
Intégration d'applications et management du système d’information

[[esr-lp-but-86602-04]] Ministère de l'Enseignement supérieur, « LP-BUT | enseignementsup-recherche.gouv.fr », relevé le 2026-09-27, permanent, en vigueur
Spécialités de la LP-BUT
L’information détaillée sur l’offre de formation de LP-BUT (spécialités et parcours) proposée par chaque IUT est accessible sur la plateforme en ligne Parcoursup.

Les formations de LP-BUT ont pour objectif d’accueillir 50 % de bacheliers technologiques (appréciés sur l'ensemble des spécialités portées par l'IUT concerné). Des passerelles sont mises en place avec les autres formations de 1er cycle (licence professionnelle, licence, BTS et autres formations de l'établissement).

En cohérence avec ces objectifs d'accueil, d'encadrement, de réussite et d'insertion professionnelle, les formations de LP-BUT sont fondées sur l'approche par compétences. Elles comprennent ainsi des mises en situation professionnelle en mode projet (Situations d'Apprentissage et d'évaluation) et des semaines de stages qui s'ajoutent aux enseignements.

Des programmes nationaux par spécialité fixent le référentiel d'activités et de compétences et définissent le contenu des formations préparant à la LP-BUT, en laissant une part d'adaptation locale à chaque IUT pour 1/3 de la formation.

[[esr-lp-but-86602-03]] Ministère de l'Enseignement supérieur, « LP-BUT | enseignementsup-recherche.gouv.fr », relevé le 2026-09-27, permanent, en vigueur
Spécialités de la LP-BUT
Réseaux et Télécommunications
PDF - 2.23 Mo

Cybersécurité
Réseaux Opérateurs et Multimédia
Internet des objets et mobilité
Pilotage de Projets de Réseaux
Développement Système et Cloud

Fichier
Science des données
PDF - 950.64 Ko

Exploration et modélisation statistique
Visualisation, conception d'outils décisionnels

## Tâche 50f56c713a

### Messages précédents

(aucun)

### Message de l'élève

Je regarde le BUT Informatique de l'IUT de la Martinique : quels parcours et quels métiers ?

### RÉPONSE à vérifier

Voici ce que je trouve sur le BUT Informatique de l'IUT de la Martinique, à Schœlcher [[psup:35520]] : formation publique sélective, 22 places (session 2025), sans alternance (session 2025).

**Les parcours**

Parcoursup ne publie pas les parcours ouverts par cette formation précise, donc je ne peux pas te confirmer lesquels sont proposés à Schœlcher — à vérifier sur la fiche officielle ou le site de l'IUT. Au niveau national, le BUT informatique compte 4 parcours :

1. Administration, gestion et exploitation des données
2. Déploiement d'applications communicantes et sécurisées
3. Intégration d'applications et management du système d'information
4. Réalisation d'applications : conception, développement, validation

**Les métiers, parcours par parcours**

Ce sont les conditions d'accès aux métiers selon l'Onisep (le BUT y est indiqué comme formation minimale), pas le devenir des diplômés :

- **Administration, gestion et exploitation des données** : administrateur de base de données [[m-1b2c2bb8]], développeur informatique [[m-6530eaae]]
- **Déploiement d'applications communicantes et sécurisées** : administrateur de réseaux [[m-852dca6a]], analyste SOC [[m-9db4fcce]], développeur informatique [[m-a833827d]], hacker éthique [[m-acc07d53]]
- **Intégration d'applications et management du système d'information** : développeur informatique [[m-e774a99f]], intégrateur web [[m-24468feb]]
- **Réalisation d'applications** : développeur informatique [[m-abfddf92]], intégrateur web [[m-a3878bc6]], testeur en informatique [[m-249ab81c]]

Le développeur informatique revient dans les 4 parcours : c'est la sortie commune du diplôme, accessible dès le bac + 2 (le BUT se fait en 3 ans, avec un diplôme intermédiaire au bout de 2).

**Quelques repères sur cette formation** (session 2025) : taux d'accès de 44 %, 283 candidats ayant postulé pour 22 places ; les admis viennent à 68 % du bac général et 32 % du bac technologique. L'insertion professionnelle n'est pas publiée pour cet établissement (effectif trop faible ou diplôme absent du dispositif InserSup).

Tu veux que je compare ce BUT avec d'autres BUT informatique, ou que je regarde ce qu'il faut pour y postuler ?

### SORTIES D'OUTIL

--- sortie 1 ---
[trouver_formation] 131 candidat(s), les 10 plus proches (à lire avec lire_fiche) :
- [psup:35520] BUT - Informatique (spécialité Informatique) | I.U.T de la Martinique | Schœlcher (score 1.0)
- [psup:10175] BUT - Informatique (spécialité Informatique) | IUT d'Amiens | Amiens (score 0.67)
- [psup:10686] BUT - Informatique (spécialité Informatique) | I.U.T du Limousin - site de Limoges | Limoges (score 0.67)
- [psup:10757] BUT - Informatique (spécialité Informatique) | I.U.T de Saint Dié - Université de Lorraine | Saint-Dié-des-Vosges (score 0.67)
- [psup:10825] BUT - Informatique (spécialité Informatique) | IUT Nord Franche-Comté - Site de Belfort | Belfort (score 0.67)
- [psup:10902] BUT - Informatique (spécialité Informatique) | I.U.T d'Orsay - Université Paris-Saclay | Gif-sur-Yvette (score 0.67)
- [psup:11236] BUT - Informatique (spécialité Informatique) | I.U.T de Villetaneuse - Université Sorbonne Paris Nord | Villetaneuse (score 0.67)
- [psup:11349] BUT - Informatique (spécialité Informatique) | I.U.T. de Montreuil | Montreuil (score 0.67)
- [psup:2032] BUT - Informatique (spécialité Informatique) | IUT Lyon1 Site de Bourg-en-Bresse | Bourg-en-Bresse (score 0.67)
- [psup:2250] BUT - Informatique (spécialité Informatique) | I.U.T Nice-Côte d'Azur | Nice (score 0.67)
49 candidats ont le même score que le 10e, dont 40 non montrés : pour les voir tous, utilise chercher_formations avec des filtres (type, commune, intitulé).
--- sortie 2 ---
[lire_fiche] [fiche psup:35520] BUT - Informatique | spécialité Informatique | I.U.T de la Martinique | Schœlcher (Martinique) | Public | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=35520&typeBac=0&originePc=0
- Existe en alternance : non (session 2025, S1). Définition : Pour une formation Parcoursup : la même formation existe aussi en apprentissage (liste dans le détail). Ne dit pas : Qu'un employeur est garanti
- Candidats classés par la formation : 146 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre de propositions faites
- Candidats ayant choisi d'intégrer la formation : 19 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre d'admis au bilan final (fin de procédure)
- Candidats ayant postulé : 283 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Les candidats de la phase complémentaire
- Candidats ayant pu recevoir une proposition d'admission : 123 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre de propositions envoyées ; le nombre d'admis
- CVEC : 105 euros (2026-2027, S3). Définition : CVEC (détail du coût, présent seulement quand la source le publie)
- Droits d'inscription annuels : 178 euros (2026-2027, S4). Définition : Droits d'inscription annuels (détail du coût, présent seulement quand la source le publie)
- Fiche publique de la session en cours : présente (relevé du 2026-09-25, S2). Définition : « présente » si la formation a une fiche publique de la session en cours (Parcoursup 2026, MonMaster 2026), « absente » sinon : ses chiffres sont alors ceux de la session 2025, jamais actuels
- Insertion professionnelle : non disponible (InserSup ne publie pas ce diplôme pour cet établissement (effectif trop faible ou diplôme absent du dispositif)). Définition : Taux d'emploi des diplômés (InserSup, InserJeunes), une ligne par diplôme source, dans la table insertion_ligne. Ne dit pas : La qualité de l'emploi ; le lien avec le diplôme
- Accès des terminales (general) : 62 % (session 2025, S6). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Accès des terminales (pro) : 0 % (session 2025, S6). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Accès des terminales (techno) : 38 % (session 2025, S6). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Part des admis dès l'ouverture de la phase principale : 16 % (session 2025, S6). Définition : Part des admis qui ont accepté la proposition dès le début de la phase principale
- Part de boursiers : 38 % (session 2025, S6) ; 47 % (session 2024, S7) ; 56 % (session 2023, S8). Définition : Part de boursiers du secondaire parmi les admis néo-bacheliers (qui viennent d'avoir leur bac)
- Part de filles : 16 % (session 2025, S6) ; 19 % (session 2024, S7) ; 20 % (session 2023, S8). Définition : Part des femmes parmi les admis
- Part d'admis de la même académie : 75 % (session 2025, S6). Définition : Part des admis néo-bacheliers issus de la même académie (Paris, Créteil et Versailles réunies). Ne dit pas : Que la formation refuse les autres académies
- Part mention assez bien : 44 % (session 2025, S6). Définition : Part des admis ayant eu leur bac mention assez bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention bien : 19 % (session 2025, S6) ; 16 % (session 2024, S7) ; 17 % (session 2023, S8). Définition : Part des admis ayant eu leur bac mention bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part sans mention : 31 % (session 2025, S6). Définition : Part des admis ayant eu leur bac sans mention, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention très bien : 6 % (session 2025, S6) ; 0 % (session 2024, S7) ; 0 % (session 2023, S8). Définition : Part des admis ayant eu leur bac mention très bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention très bien avec félicitations : 0 % (session 2025, S6). Définition : Part des admis ayant eu leur bac mention très bien avec félicitations, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part de néo-bacheliers : 84 % (session 2025, S6). Définition : Libellé officiel : % d'admis néo bacheliers
- Places : 22 places (session 2025, page relevée le 2026-09-25, S2) ; 22 places (session 2024, S7) ; 22 places (session 2023, S8). Définition : Libellé officiel : capacité de l'établissement par formation. Ne dit pas : Le nombre d'admis réels, qui peut être plus haut ou plus bas
- Répartition des admis, autres diplômes : 0 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac général : 68 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac professionnel : 0 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac technologique : 32 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Taux d'accès : 44 % (session 2025, S6) ; 53 % (session 2024, S7) ; 47 % (session 2023, S8). Définition : la part des candidats qui ont reçu une proposition. Ne dit pas : Pas la chance d'un candidat en particulier ; pas places divisées par vœux
- Candidats en phase principale : 245 candidats (session 2024, S7) ; 271 candidats (session 2023, S8). Définition : Libellé officiel : effectif total des candidats en phase principale. Ne dit pas : Les candidats de la phase complémentaire
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025 ; S2 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S3 Service-Public, fiche F36520 « Droits d'inscription » (page « vérifié le 20 août 2026 »), d'après l'arrêté du 19 avril 2019 ; S4 Tableau ministériel « Montant des droits de scolarité au titre de l'année universitaire 2026-2027, établissements publics relevant du ministre chargé de l'enseignement supérieur », republié par l'Université de Reims (PDF sha256 b2b8c9c003d29331...) ; S5 MESR (SIES), jeu fr-esr-insersup (dispositif InserSup), diplômés, promos 2023 et 2024 ; S6 MESR (SIES), jeu fr-esr-parcoursup, session 2025 ; S7 MESR (SIES), jeu fr-esr-parcoursup_2024, session 2024 ; S8 MESR (SIES), jeu fr-esr-parcoursup_2023, session 2023
--- sortie 3 ---
[metiers] Métiers de [psup:35520] BUT - Informatique : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
Parcoursup ne publie pas les parcours ouverts par cette formation (cartographie 2025) : métiers de chaque parcours du diplôme.
BUT informatique parcours administration, gestion et exploitation des données :
Formation minimale (Onisep) pour ces métiers :
- [[m-1b2c2bb8]] administrateur/trice de base de données (niveau d'accès au métier : bac + 3 ; sa fiche en cite 11)
- [[m-6530eaae]] développeur/euse informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 26)
BUT informatique parcours déploiement d'applications communicantes et sécurisées :
Formation minimale (Onisep) pour ces métiers :
- [[m-852dca6a]] administrateur/trice de réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 29)
- [[m-9db4fcce]] analyste SOC (niveau d'accès au métier : bac + 3 ; sa fiche en cite 16)
- [[m-a833827d]] développeur/euse informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 26)
- [[m-acc07d53]] hacker/euse (pirate informatique) éthique (niveau d'accès au métier : bac + 3 ; sa fiche en cite 10)
BUT informatique parcours intégration d'applications et management du système d'information :
Formation minimale (Onisep) pour ces métiers :
- [[m-e774a99f]] développeur/euse informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 26)
- [[m-24468feb]] intégrateur/trice web (niveau d'accès au métier : bac + 2 ; sa fiche en cite 8)
BUT informatique parcours réalisation d'applications : conception, développement, validation :
Formation minimale (Onisep) pour ces métiers :
- [[m-abfddf92]] développeur/euse informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 26)
- [[m-a3878bc6]] intégrateur/trice web (niveau d'accès au métier : bac + 2 ; sa fiche en cite 8)
- [[m-249ab81c]] testeur/euse en informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 14)
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.

## Tâche 0e328380be

### Messages précédents

(aucun)

### Message de l'élève

Quels métiers après un BTS CIEL option informatique et réseaux ?

### RÉPONSE à vérifier

Avec le BTS CIEL (Cybersécurité, Informatique et réseaux, ELectronique) option A « Informatique et réseaux », les métiers pour lesquels ce diplôme est la formation minimale requise selon l'Onisep sont :

- **Administrateur/trice de réseaux** — niveau d'accès bac + 2 [[m-776cd1d1]]
- **Technicien/ne télécoms et réseaux** — niveau d'accès bac + 2 [[m-649f66f6]]
- **Informaticien/ne industriel/le** — niveau d'accès bac + 2 [[m-29e672d8]]
- **Hotliner/euse (téléassistant/e en informatique)** — niveau d'accès bac + 2 [[m-ae7b20ae]]
- **Technicien/ne de maintenance en informatique** — niveau d'accès bac ou équivalent [[m-c595e5cb]]

Deux précisions importantes :

- « Formation minimale » veut dire que le BTS est le diplôme minimum indiqué pour exercer ces métiers : il est nécessaire, mais pas toujours suffisant — certaines fiches métiers demandent en plus une expérience ou une spécialisation.
- Cette liste décrit les métiers auxquels le diplôme donne accès, pas ce que font concrètement les diplômés : je n'ai pas de données sur leur devenir réel.

Beaucoup de diplômés de BTS poursuivent aussi leurs études plutôt que d'entrer directement dans la vie active. Si tu veux, je peux te dire quelles formations sont accessibles après ce BTS dans ta région — dis-moi où tu habites ou étudies.

### SORTIES D'OUTIL

--- sortie 1 ---
[trouver_formation] 985 candidat(s), les 10 plus proches (à lire avec lire_fiche) :
- [psup:10053] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup:10056] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup:10139] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Institut Catholique Supérieur Saint André | Niort (score 1.0)
- [psup:10191] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Edouard Branly | Amiens (score 1.0)
- [psup:10192] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Edouard Branly | Amiens (score 1.0)
- [psup:10239] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée La Providence | Amiens (score 1.0)
- [psup:10260] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Louis Rascol | Albi (score 1.0)
- [psup:10263] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Louis Rascol | Albi (score 1.0)
- [psup:10317] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Antoine Bourdelle | Montauban (score 1.0)
- [psup:10334] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée de Lorgues - Thomas Edison | Lorgues (score 1.0)
458 candidats ont le même score que le 10e, dont 448 non montrés : pour les voir tous, utilise chercher_formations avec des filtres (type, commune, intitulé).
--- sortie 2 ---
[metiers] Métiers de [psup:10053] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
BTS cybersécurité, informatique et réseaux, électronique option A informatique et réseaux :
Formation minimale (Onisep) pour ces métiers :
- [[m-776cd1d1]] administrateur/trice de réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 29)
- [[m-ae7b20ae]] hotliner/euse (téléassistant/e en informatique) (niveau d'accès au métier : bac + 2 ; sa fiche en cite 8)
- [[m-29e672d8]] informaticien/ne industriel/le (niveau d'accès au métier : bac + 2 ; sa fiche en cite 23)
- [[m-c595e5cb]] technicien/ne de maintenance en informatique (niveau d'accès au métier : bac ou équivalent ; sa fiche en cite 18)
- [[m-649f66f6]] technicien/ne télécoms et réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 15)
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.
