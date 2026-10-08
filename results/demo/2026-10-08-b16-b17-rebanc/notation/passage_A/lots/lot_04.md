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

## Tâche 0b005117f4

### Messages précédents

(aucun)

### Message de l'élève

Je suis en terminale, je pense au BTS SIO. Quels métiers je pourrai faire après ?

### RÉPONSE à vérifier

Bonne nouvelle : le BTS SIO [[psup:10118]] ouvre des métiers bien identifiés, et ils diffèrent selon l'option que tu choisiras. D'après les fiches Onisep, ce BTS est la formation minimale requise pour ces métiers :

**Option A – Solutions d'infrastructure, systèmes et réseaux (SISR)**, plutôt côté technique et matériel :
- administrateur/trice de réseaux [[m-88171515]]
- technicien/ne télécoms et réseaux [[m-4e793d93]]
- technicien/ne de maintenance en informatique [[m-6f34be26]]
- hotliner/euse (téléassistant/e en informatique) [[m-baa6855f]]

**Option B – Solutions logicielles et applications métiers (SLAM)**, plutôt côté programmation :
- développeur/euse informatique [[m-dc01573f]]
- intégrateur/trice web [[m-3e0c7753]]
- testeur/euse en informatique [[m-0e8864c4]]
- webmestre (administrateur/trice de site) [[m-26c1a141]]

Pour la plupart de ces métiers, le niveau d'accès indiqué est bac + 2, ce qui correspond bien au BTS. Attention toutefois : « formation minimale » veut dire que le diplôme te donne accès au métier, pas qu'il le garantit — certaines fiches métiers demandent en plus une expérience ou une spécialisation.

Deux précisions utiles :
- Tu choisis ton option (A ou B) en général en cours de première année, pas au moment de candidater sur Parcoursup.
- Beaucoup d'étudiants continuent après le BTS (par exemple vers une licence professionnelle ou un bachelor) pour viser des postes plus élevés — si tu veux, je peux te chercher les suites possibles.

Tu veux que je cherche les BTS SIO près de chez toi ? Dis-moi dans quelle ville tu es (ou ta zone), et je te donne les formations avec leurs chiffres d'admission.

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "interets": ["informatique"]}
--- sortie 2 ---
[trouver_formation] les 10 candidats les plus proches, d'autres ne sont pas montrés (à lire avec lire_fiche) :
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

## Tâche 191c7fdaf6

### Messages précédents

(aucun)

### Message de l'élève

Le BUT Informatique de l'IUT de La Rochelle, quels parcours il propose et vers quels métiers ?

### RÉPONSE à vérifier

Le BUT Informatique de l'IUT de La Rochelle [[psup:3053]] est une formation publique sélective : 87 places (session 2025), taux d'accès de 48 % (session 2025) — c'est la part des candidats qui ont reçu une proposition, pas une probabilité pour toi. D'après la fiche, la même formation n'existe pas en apprentissage (session 2025).

**Les parcours du BUT informatique**

Le diplôme compte 4 parcours au niveau national :
- Réalisation d'applications : conception, développement, validation
- Déploiement d'applications communicantes et sécurisées
- Intégration d'applications et management du système d'information
- Administration, gestion et exploitation des données

Ma fiche ne précise pas lesquels sont ouverts à La Rochelle : vérifie sur la fiche publique Parcoursup ou le site de l'IUT.

**Les métiers accessibles**

Pour chaque parcours, voici les métiers dont le BUT informatique est la formation minimale selon l'Onisep (ce sont des conditions d'accès, pas ce que deviennent les diplômés) :

- **Réalisation d'applications** : développeur/euse informatique (accès bac+2) [[m-abfddf92]], intégrateur/trice web (bac+2) [[m-a3878bc6]], testeur/euse en informatique (bac+2) [[m-249ab81c]]
- **Déploiement d'applications communicantes et sécurisées** : administrateur/trice de réseaux (bac+2) [[m-852dca6a]], analyste SOC (bac+3) [[m-9db4fcce]], développeur/euse informatique (bac+2) [[m-a833827d]], hacker/euse éthique (bac+3) [[m-acc07d53]]
- **Intégration d'applications et management du SI** : développeur/euse informatique (bac+2) [[m-e774a99f]], intégrateur/trice web (bac+2) [[m-24468feb]]
- **Administration, gestion et exploitation des données** : administrateur/trice de base de données (bac+3) [[m-1b2c2bb8]], développeur/euse informatique (bac+2) [[m-6530eaae]]

Le développeur informatique revient dans les 4 parcours : c'est la porte d'entrée la plus large du diplôme.

À noter : le taux d'insertion de cette formation n'est pas publié (promotion 2024, 15 sortants, effectif trop faible pour qu'InserSup diffuse un taux).

Tu veux que je compare ce BUT avec d'autres BUT informatique de la région, ou que je regarde les poursuites d'étude possibles après le diplôme ?

### SORTIES D'OUTIL

--- sortie 1 ---
[trouver_formation] 3 candidat(s) (à lire avec lire_fiche) :
- [psup:3053] BUT - Informatique (spécialité Informatique) | I.U.T. La Rochelle | La Rochelle (score 1.0)
- [psup:3054] BUT - Réseaux et télécommunications (spécialité Réseaux et télécommunications) | I.U.T. La Rochelle | La Rochelle (score 0.5)
- [psup:3056] BUT - Génie biologique parcours biologie médicale et biotechnologie (spécialité Génie biologique parcours biologie médicale et biotechnologie) | I.U.T. La Rochelle | La Rochelle (score 0.5)
--- sortie 2 ---
[metiers] Métiers de BUT informatique : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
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
--- sortie 3 ---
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

## Tâche d24a34dd8d

### Messages précédents

(aucun)

### Message de l'élève

Je regarde le BUT Informatique de l'IUT de la Martinique : quels parcours et quels métiers ?

### RÉPONSE à vérifier

Voici ce que j'ai sur le **BUT Informatique de l'IUT de la Martinique** [[psup:35520]] (Schœlcher, établissement public, formation sélective).

## Les parcours

Parcoursup ne publie pas les parcours ouverts par cette formation précise, donc je ne peux pas te confirmer lesquels existent à Schœlcher — vérifie sur la fiche Parcoursup ou le site de l'IUT. Le diplôme national BUT Informatique comporte 4 parcours, avec les métiers dont il est la formation minimale selon l'Onisep :

**Parcours « réalisation d'applications : conception, développement, validation »**
- développeur/euse informatique [[m-abfddf92]]
- intégrateur/trice web [[m-a3878bc6]]
- testeur/euse en informatique [[m-249ab81c]]

**Parcours « administration, gestion et exploitation des données »**
- administrateur/trice de base de données [[m-1b2c2bb8]]
- développeur/euse informatique [[m-6530eaae]]

**Parcours « déploiement d'applications communicantes et sécurisées »**
- administrateur/trice de réseaux [[m-852dca6a]]
- analyste SOC [[m-9db4fcce]]
- développeur/euse informatique [[m-a833827d]]
- hacker éthique (pirate informatique) [[m-acc07d53]]

**Parcours « intégration d'applications et management du système d'information »**
- développeur/euse informatique [[m-e774a99f]]
- intégrateur/trice web [[m-24468feb]]

Précision importante : ce sont les conditions d'accès à ces métiers (le BUT est la formation minimale indiquée par l'Onisep), pas ce que deviennent réellement les diplômés de l'IUT.

## Quelques repères sur la formation

- **22 places** (session 2025), **taux d'accès de 44 %** en session 2025 — c'est la part des candidats qui ont reçu une proposition, pas une probabilité pour toi.
- **Pas d'alternance** pour cette formation (session 2025).
- L'insertion professionnelle n'est pas publiée pour cet IUT (effectif trop faible ou diplôme absent du dispositif InserSup).

Si tu veux, je peux comparer ce BUT avec la licence Informatique de l'Université des Antilles, aussi à Schœlcher [[psup:36110]] — dis-moi ce qui t'intéresse.

### SORTIES D'OUTIL

--- sortie 1 ---
[trouver_formation] les 10 candidats les plus proches, d'autres ne sont pas montrés (à lire avec lire_fiche) :
- [psup:35520] BUT - Informatique (spécialité Informatique) | I.U.T de la Martinique | Schœlcher (score 1.0)
- [psup:10175] BUT - Informatique (spécialité Informatique) | IUT d'Amiens | Amiens (score 0.75)
- [psup:10686] BUT - Informatique (spécialité Informatique) | I.U.T du Limousin - site de Limoges | Limoges (score 0.75)
- [psup:10757] BUT - Informatique (spécialité Informatique) | I.U.T de Saint Dié - Université de Lorraine | Saint-Dié-des-Vosges (score 0.75)
- [psup:10825] BUT - Informatique (spécialité Informatique) | IUT Nord Franche-Comté - Site de Belfort | Belfort (score 0.75)
- [psup:10902] BUT - Informatique (spécialité Informatique) | I.U.T d'Orsay - Université Paris-Saclay | Gif-sur-Yvette (score 0.75)
- [psup:11236] BUT - Informatique (spécialité Informatique) | I.U.T de Villetaneuse - Université Sorbonne Paris Nord | Villetaneuse (score 0.75)
- [psup:11349] BUT - Informatique (spécialité Informatique) | I.U.T. de Montreuil | Montreuil (score 0.75)
- [psup:2032] BUT - Informatique (spécialité Informatique) | IUT Lyon1 Site de Bourg-en-Bresse | Bourg-en-Bresse (score 0.75)
- [psup:2250] BUT - Informatique (spécialité Informatique) | I.U.T Nice-Côte d'Azur | Nice (score 0.75)
47 candidats ont le même score que le 10e, dont 38 non montrés : pour les voir tous, utilise chercher_formations avec des filtres (type, commune, intitulé).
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
[chercher_formations] Filtres appliqués : {"session": "2025", "filieres": ["Informatique"], "departements": ["972"]}
3 formation(s) trouvée(s)
- [psup:35520] BUT - Informatique | I.U.T de la Martinique | Schœlcher : Places : 22 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 44 % (session 2025, S2)
- [psup:35928] Licence - Informatique - Parcours Sciences du numérique | INSTITUT CATHOLIQUE EUROPEEN DES AMERIQUES | Fort-de-France : Places : 25 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 100 % (session 2025, S2)
- [psup:36110] Licence - Informatique | Université des Antilles - Pôle Martinique | Schœlcher : Places : 45 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 100 % (session 2025, S2)
Sources : S1 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-parcoursup, session 2025
--- sortie 4 ---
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

## Tâche 27c945b112

### Messages précédents

(aucun)

### Message de l'élève

Quels métiers après un BTS CIEL option informatique et réseaux ?

### RÉPONSE à vérifier

Le BTS CIEL (Cybersécurité, Informatique et réseaux, ELectronique) option A « Informatique et réseaux » est la formation minimale requise, selon l'Onisep, pour accéder à ces métiers :

- **Administrateur/trice de réseaux** — niveau d'accès bac + 2 [[m-776cd1d1]]
- **Informaticien/ne industriel/le** — niveau d'accès bac + 2 [[m-29e672d8]]
- **Technicien/ne télécoms et réseaux** — niveau d'accès bac + 2 [[m-649f66f6]]
- **Hotliner/euse** (téléassistant/e en informatique) — niveau d'accès bac + 2 [[m-ae7b20ae]]
- **Technicien/ne de maintenance en informatique** — niveau d'accès bac ou équivalent [[m-c595e5cb]]

Deux précisions importantes :

- Ces métiers sont ceux **auxquels le diplôme donne accès** au sens des conditions d'accès officielles : le BTS est le minimum requis pour y entrer, mais il ne garantit pas le poste, et certaines fiches métiers demandent en plus une expérience ou une spécialisation.
- Je n'ai pas de chiffre officiel de salaire pour ces métiers, et ma base ne dit pas ce que deviennent concrètement les diplômés de ce BTS.

Beaucoup d'élèves enchaînent aussi après le BTS par une poursuite d'études (licence professionnelle, 3e année de BUT, école d'ingénieurs...). Si tu veux, je peux te chercher les formations accessibles après ce BTS dans ta région — dis-moi juste où tu habites ou la zone qui t'intéresse.

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] Métiers de BTS cybersécurité, informatique et réseaux, électronique option A informatique et réseaux : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
BTS cybersécurité, informatique et réseaux, électronique option A informatique et réseaux :
Formation minimale (Onisep) pour ces métiers :
- [[m-776cd1d1]] administrateur/trice de réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 29)
- [[m-ae7b20ae]] hotliner/euse (téléassistant/e en informatique) (niveau d'accès au métier : bac + 2 ; sa fiche en cite 8)
- [[m-29e672d8]] informaticien/ne industriel/le (niveau d'accès au métier : bac + 2 ; sa fiche en cite 23)
- [[m-c595e5cb]] technicien/ne de maintenance en informatique (niveau d'accès au métier : bac ou équivalent ; sa fiche en cite 18)
- [[m-649f66f6]] technicien/ne télécoms et réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 15)
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.
--- sortie 2 ---
[trouver_formation] les 10 candidats les plus proches, d'autres ne sont pas montrés (à lire avec lire_fiche) :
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
